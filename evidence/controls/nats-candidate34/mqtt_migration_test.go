// Copyright 2026 Qore Technologies, s.r.o.
// Licensed under the Apache License, Version 2.0.
//go:build !skip_mqtt_tests

package server

import (
	"bytes"
	"encoding/json"
	"errors"
	"fmt"
	"strings"
	"sync"
	"testing"
	"time"

	"github.com/nats-io/nats.go"
)

func testMQTTMigrationRecord(t *testing.T, id, topic string) []byte {
	t.Helper()
	data, err := json.Marshal(mqttPersistedSession{ID: id, Subs: map[string]byte{topic: 1}})
	require_NoError(t, err)
	return data
}

func TestMQTTMigrationExistingMux(t *testing.T) {
	for _, tc := range []struct {
		name, old, current string
		wantErr            bool
	}{
		{"absent", "", "", false},
		{"legacy", "old", "", false},
		{"newer_current", "old", "new", false},
		{"current_only", "", "new", false},
		{"malformed_legacy", "malformed", "", true},
		{"foreign_legacy", "foreign", "", true},
		{"malformed_current", "old", "malformed", true},
		{"foreign_current", "old", "foreign", true},
	} {
		t.Run(tc.name, func(t *testing.T) {
			o := testMQTTDefaultOptions()
			s := testMQTTRunServer(t, o)
			defer testMQTTShutdownServer(s)
			mc, mr := testMQTTConnect(t, &mqttConnInfo{clientID: "ready"}, o.MQTT.Host, o.MQTT.Port)
			defer mc.Close()
			testMQTTCheckConnAck(t, mr, mqttConnAckRCConnectionAccepted, false)
			as := testMQTTGetAccountSessionManager(t, s, "ready")
			nc, js := jsClientConnect(t, s)
			defer nc.Close()
			id := "recover"
			hash := getHash(id)
			name := mqttSessionsStreamNamePrefix + hash
			currentSubject := mqttSessStreamSubjectPrefix + as.domainTk + hash
			record := func(mode string) []byte {
				if mode == "malformed" {
					return []byte("{broken")
				}
				if mode == "foreign" {
					return testMQTTMigrationRecord(t, "other", mode)
				}
				return testMQTTMigrationRecord(t, id, mode)
			}
			if tc.old != "" {
				_, err := js.AddStream(&nats.StreamConfig{Name: name, Subjects: []string{name}, MaxMsgs: 1})
				require_NoError(t, err)
				_, err = js.Publish(name, record(tc.old))
				require_NoError(t, err)
			}
			var original *nats.PubAck
			if tc.current != "" {
				var err error
				original, err = js.Publish(currentSubject, record(tc.current))
				require_NoError(t, err)
			}
			msg, err := as.loadOrMigrateSession(id, hash)
			if tc.wantErr {
				require_Error(t, err)
				require_True(t, msg == nil)
				old, err := js.GetLastMsg(name, name)
				require_NoError(t, err)
				require_True(t, bytes.Equal(old.Data, record(tc.old)))
			} else if tc.old == "" && tc.current == "" {
				require_True(t, IsNatsErr(err, JSNoMessageFoundErr))
				_, err = js.StreamInfo(name)
				require_True(t, errors.Is(err, nats.ErrStreamNotFound))
			} else {
				require_NoError(t, err)
				expected := tc.old
				if tc.current != "" {
					expected = tc.current
				}
				require_True(t, bytes.Equal(msg.Data, record(expected)))
				if original != nil {
					require_Equal(t, msg.Sequence, original.Sequence)
				}
				_, err = js.StreamInfo(name)
				require_True(t, errors.Is(err, nats.ErrStreamNotFound))
				again, err := as.loadOrMigrateSession(id, hash)
				require_NoError(t, err)
				require_True(t, bytes.Equal(again.Data, msg.Data))
				require_Equal(t, again.Sequence, msg.Sequence)
			}
			if original != nil {
				current, err := js.GetLastMsg(mqttSessStreamName, currentSubject)
				require_NoError(t, err)
				require_Equal(t, current.Sequence, original.Sequence)
				require_True(t, bytes.Equal(current.Data, record(tc.current)))
			}
		})
	}
}

func TestMQTTMigrationConcurrent(t *testing.T) {
	o := testMQTTDefaultOptions()
	s := testMQTTRunServer(t, o)
	defer testMQTTShutdownServer(s)
	mc, mr := testMQTTConnect(t, &mqttConnInfo{clientID: "ready"}, o.MQTT.Host, o.MQTT.Port)
	defer mc.Close()
	testMQTTCheckConnAck(t, mr, mqttConnAckRCConnectionAccepted, false)
	as := testMQTTGetAccountSessionManager(t, s, "ready")
	nc, js := jsClientConnect(t, s)
	defer nc.Close()
	id := "concurrent"
	hash := getHash(id)
	name := mqttSessionsStreamNamePrefix + hash
	_, err := js.AddStream(&nats.StreamConfig{Name: name, Subjects: []string{name}, MaxMsgs: 1})
	require_NoError(t, err)
	data := testMQTTMigrationRecord(t, id, "saved")
	_, err = js.Publish(name, data)
	require_NoError(t, err)
	info, err := js.StreamInfo(mqttSessStreamName)
	require_NoError(t, err)
	before := info.State.LastSeq
	start := make(chan struct{})
	results := make(chan error, 16)
	var wg sync.WaitGroup
	for i := 0; i < 16; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			<-start
			msg, err := as.loadOrMigrateSession(id, hash)
			if err == nil && (msg == nil || !bytes.Equal(msg.Data, data) || msg.Sequence != before+1) {
				err = fmt.Errorf("lost or replaced migrated record: %+v", msg)
			}
			results <- err
		}()
	}
	close(start)
	wg.Wait()
	close(results)
	for err := range results {
		require_NoError(t, err)
	}
	info, err = js.StreamInfo(mqttSessStreamName)
	require_NoError(t, err)
	require_Equal(t, info.State.LastSeq, before+1)
	_, err = js.StreamInfo(name)
	require_True(t, errors.Is(err, nats.ErrStreamNotFound))
}

func TestMQTTMigrationRestart(t *testing.T) {
	o := testMQTTDefaultOptions()
	s := testMQTTRunServer(t, o)
	defer func() { testMQTTShutdownServer(s) }()
	mc, mr := testMQTTConnect(t, &mqttConnInfo{clientID: "ready"}, o.MQTT.Host, o.MQTT.Port)
	testMQTTCheckConnAck(t, mr, mqttConnAckRCConnectionAccepted, false)
	mc.Close()
	nc, js := jsClientConnect(t, s)
	id := "restart"
	name := mqttSessionsStreamNamePrefix + getHash(id)
	_, err := js.AddStream(&nats.StreamConfig{Name: name, Subjects: []string{name}, MaxMsgs: 1})
	require_NoError(t, err)
	_, err = js.Publish(name, testMQTTMigrationRecord(t, id, "saved"))
	require_NoError(t, err)
	nc.Close()
	s.Shutdown() // Retain the completed mux creation and the untransferred legacy record.
	s = testMQTTRunServer(t, o)
	mc, mr = testMQTTConnect(t, &mqttConnInfo{clientID: id}, o.MQTT.Host, o.MQTT.Port)
	defer mc.Close()
	testMQTTCheckConnAck(t, mr, mqttConnAckRCConnectionAccepted, true)
	as := testMQTTGetAccountSessionManager(t, s, id)
	msg, err := as.jsa.loadSessionMsg(as.domainTk, getHash(id))
	require_NoError(t, err)
	var saved mqttPersistedSession
	require_NoError(t, json.Unmarshal(msg.Data, &saved))
	require_Equal(t, saved.Subs["saved"], byte(1))
}

// Exercise failure ordering with the real asynchronous request/response codec.
// Queue notifications drive every step; there are no timing-based retries.
func TestMQTTMigrationFailureOrdering(t *testing.T) {
	type step struct {
		kind  string
		reply any
	}
	fail := func(err *ApiError) ApiResponse { return ApiResponse{Error: err} }
	absent := fail(NewJSNoMessageFoundError())
	missing := fail(NewJSStreamNotFoundError())
	old := testMQTTMigrationRecord(t, "scripted", "old")
	newer := testMQTTMigrationRecord(t, "scripted", "new")
	record := func(data []byte, seq uint64) JSApiMsgGetResponse {
		return JSApiMsgGetResponse{Message: &StoredMsg{Data: data, Sequence: seq}}
	}
	oldRecord, current := record(old, 1), record(newer, 12)
	writeError := fail(NewJSStreamStoreFailedError(errors.New("injected storage failure")))
	deleteError := fail(NewJSStreamDeleteError(errors.New("injected deletion failure")))
	deleted := JSApiStreamDeleteResponse{Success: true}
	for _, tc := range []struct {
		name      string
		steps     []step
		errorText string
		want      []byte
	}{
		{"load_current_error", []step{{"current", writeError}}, "storage failure", nil},
		{"load_legacy_error", []step{{"current", absent}, {"legacy", writeError}}, "storage failure", nil},
		{"write_failure_retains_legacy", []step{{"current", absent}, {"legacy", oldRecord}, {"write", writeError}, {"current", absent}}, "storage failure", nil},
		{"write_reply_lost", []step{{"current", absent}, {"legacy", oldRecord}, {"write", writeError}, {"current", current}, {"delete", deleted}}, "", newer},
		{"concurrent_writer", []step{{"current", absent}, {"legacy", oldRecord}, {"write", fail(NewJSStreamWrongLastSequenceError(12))}, {"current", current}, {"delete", deleted}}, "", newer},
		{"concurrent_delete_between_reads", []step{{"current", absent}, {"legacy", missing}, {"current", current}}, "", newer},
		{"empty_legacy", []step{{"current", absent}, {"legacy", absent}, {"current", absent}}, "no message found", nil},
		{"delete_failure_retains_current", []step{{"current", current}, {"legacy", oldRecord}, {"delete", deleteError}}, "deletion failure", nil},
		{"delete_already_completed", []step{{"current", current}, {"legacy", oldRecord}, {"delete", missing}}, "", newer},
		{"delete_not_confirmed", []step{{"current", current}, {"legacy", oldRecord}, {"delete", JSApiStreamDeleteResponse{}}}, "deletion not confirmed", nil},
		{"delete_retry_no_write", []step{{"current", current}, {"legacy", oldRecord}, {"delete", deleted}}, "", newer},
		{"malformed_saved_record", []step{{"current", absent}, {"legacy", oldRecord}, {"write", writeError}, {"current", record([]byte("{bad"), 12)}}, "unmarshal", nil},
		{"saved_id_collision", []step{{"current", absent}, {"legacy", oldRecord}, {"write", writeError}, {"current", record(testMQTTMigrationRecord(t, "foreign", "x"), 12)}}, "stored session does not match client id", nil},
	} {
		t.Run(tc.name, func(t *testing.T) {
			s := &Server{}
			as := mqttNewPoisonASM(s)
			done := make(chan struct{})
			var got *StoredMsg
			var err error
			defer func() { close(as.jsa.quitCh); <-done }()
			go func() { defer close(done); got, err = as.loadOrMigrateSession("scripted", getHash("scripted")) }()
			for _, st := range tc.steps {
				select {
				case <-as.jsa.sendq.ch:
				case <-done:
					t.Fatalf("returned before %s: %v", st.kind, err)
				case <-time.After(5 * time.Second):
					t.Fatalf("no request for %s", st.kind)
				}
				requests := as.jsa.sendq.pop()
				require_Equal(t, len(requests), 1)
				req := requests[0]
				legacy := mqttSessionsStreamNamePrefix + getHash("scripted")
				switch st.kind {
				case "current", "legacy":
					name := mqttSessStreamName
					subject := mqttSessStreamSubjectPrefix + getHash("scripted")
					if st.kind == "legacy" {
						name, subject = legacy, legacy
					}
					require_Equal(t, req.subj, fmt.Sprintf(JSApiMsgGetT, name))
					var get JSApiMsgGetRequest
					require_NoError(t, json.Unmarshal(req.msg, &get))
					require_Equal(t, get.LastFor, subject)
				case "write":
					require_Equal(t, req.subj, mqttSessStreamSubjectPrefix+getHash("scripted"))
					require_True(t, req.hdr > 0)
					require_Equal(t, string(req.msg[:req.hdr]), hdrLine+JSExpectedLastSubjSeq+":0"+CR_LF+CR_LF)
					require_True(t, bytes.Equal(req.msg[req.hdr:], old))
				case "delete":
					require_Equal(t, req.subj, fmt.Sprintf(JSApiStreamDeleteT, legacy))
				default:
					t.Fatalf("unknown request %q", st.kind)
				}
				reply, marshalErr := json.Marshal(st.reply)
				require_NoError(t, marshalErr)
				as.processJSAPIReplies(nil, nil, nil, req.reply, "", reply)
				as.jsa.sendq.recycle(&requests)
			}
			select {
			case <-done:
			case <-as.jsa.sendq.ch:
				t.Fatal("unexpected request after scripted result")
			case <-time.After(5 * time.Second):
				t.Fatal("migration did not finish")
			}
			if tc.errorText != "" {
				require_Error(t, err)
				require_True(t, strings.Contains(strings.ToLower(err.Error()), tc.errorText))
				require_True(t, got == nil)
			} else {
				require_NoError(t, err)
				require_True(t, got != nil && bytes.Equal(got.Data, tc.want))
			}
			left := 0
			as.jsa.replies.Range(func(_, _ any) bool { left++; return true })
			require_Equal(t, left, 0)
		})
	}
}

func TestMQTTMigrationLeavesUnrelatedStreams(t *testing.T) {
	o := testMQTTDefaultOptions()
	s := testMQTTRunServer(t, o)
	defer testMQTTShutdownServer(s)
	mc, mr := testMQTTConnect(t, &mqttConnInfo{clientID: "ready"}, o.MQTT.Host, o.MQTT.Port)
	defer mc.Close()
	testMQTTCheckConnAck(t, mr, mqttConnAckRCConnectionAccepted, false)
	as := testMQTTGetAccountSessionManager(t, s, "ready")
	nc, js := jsClientConnect(t, s)
	defer nc.Close()
	prefix := mqttSessionsStreamNamePrefix
	foreign := map[string][]byte{
		prefix + "foreign":   testMQTTMigrationRecord(t, "different-id", "foreign"),
		prefix + getHash(""): testMQTTMigrationRecord(t, "", "empty-id"),
		prefix + "empty":     nil,
	}
	saved := testMQTTMigrationRecord(t, "saved", "legacy")
	valid := prefix + getHash("saved")
	all := map[string][]byte{valid: saved}
	for name, data := range foreign {
		all[name] = data
	}
	for name, data := range all {
		_, err := js.AddStream(&nats.StreamConfig{Name: name, Subjects: []string{name}, MaxMsgs: 1})
		require_NoError(t, err)
		if data != nil {
			_, err = js.Publish(name, data)
			require_NoError(t, err)
		}
	}
	log := &captureErrorLogger{errCh: make(chan string, 64)}
	s.SetLogger(log, false, false)
	as.transferUniqueSessStreamsToMuxed(s)
	select {
	case message := <-log.errCh:
		t.Fatalf("unexpected migration error: %s", message)
	default:
	}
	for name, data := range foreign {
		info, err := js.StreamInfo(name)
		require_NoError(t, err)
		if data == nil {
			require_Equal(t, info.State.Msgs, uint64(0))
			continue
		}
		msg, err := js.GetLastMsg(name, name)
		require_NoError(t, err)
		require_True(t, bytes.Equal(msg.Data, data))
	}
	_, err := js.StreamInfo(valid)
	require_True(t, errors.Is(err, nats.ErrStreamNotFound))
	msg, err := as.jsa.loadSessionMsg(as.domainTk, getHash("saved"))
	require_NoError(t, err)
	require_True(t, bytes.Equal(msg.Data, saved))
	for _, id := range []string{"different-id", ""} {
		_, err := as.jsa.loadSessionMsg(as.domainTk, getHash(id))
		require_True(t, IsNatsErr(err, JSNoMessageFoundErr))
	}
}
