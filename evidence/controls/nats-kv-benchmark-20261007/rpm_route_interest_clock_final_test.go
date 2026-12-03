// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
package server

import (
	"bytes"
	"fmt"
	"golang.org/x/sys/unix"
	"runtime"
	"sort"
	"testing"
	"time"

	"github.com/nats-io/nats.go"
)

// awaitStreamRouteInterest synchronizes the randomly selected publisher with
// stream interest on its account route. Creation replies use a separate API
// route and can arrive before the stream's subscription announcement. A fresh
// marker subscribed on the stream leader is ordered after that announcement
// on the same account route, including wildcard stream subscriptions.
func awaitStreamRouteInterest(t testing.TB, c *cluster, publisher *nats.Conn, stream string) {
	t.Helper()
	var ingress *Server
	for _, srv := range c.servers {
		if srv.ID() == publisher.ConnectedServerId() {
			ingress = srv
			break
		}
	}
	require_NotNil(t, ingress)
	leader := c.streamLeader(globalAccountName, stream)
	require_NotNil(t, leader)
	if ingress == leader {
		return
	}
	marker := nats.NewInbox()
	interest := make(chan bool, 2)
	list := ingress.GlobalAccount().sl
	require_NoError(t, list.RegisterNotification(marker, interest))
	defer list.ClearNotification(marker, interest)

	nc, _ := jsClientConnect(t, leader)
	defer nc.Close()
	sub, err := nc.SubscribeSync(marker)
	require_NoError(t, err)
	defer sub.Unsubscribe()
	require_NoError(t, nc.FlushTimeout(time.Second))
	deadline := time.NewTimer(3 * time.Second)
	defer deadline.Stop()
	for {
		select {
		case ready := <-interest:
			if ready {
				return
			}
		case <-deadline.C:
			t.Fatalf("stream %q interest did not reach server %q", stream, ingress.Name())
		}
	}
}

// awaitConsumerRouteInterest orders subscriptions from an initialized consumer leader.
func awaitConsumerRouteInterest(t testing.TB, c *cluster, publisher *nats.Conn, leader *Server) {
	t.Helper()
	var ingress *Server
	for _, srv := range c.servers {
		if srv.ID() == publisher.ConnectedServerId() {
			ingress = srv
			break
		}
	}
	require_NotNil(t, ingress)
	require_NotNil(t, leader)
	if ingress == leader {
		return
	}
	marker := nats.NewInbox()
	interest := make(chan bool, 2)
	list := ingress.GlobalAccount().sl
	require_NoError(t, list.RegisterNotification(marker, interest))
	defer list.ClearNotification(marker, interest)

	nc, _ := jsClientConnect(t, leader)
	defer nc.Close()
	sub, err := nc.SubscribeSync(marker)
	require_NoError(t, err)
	defer sub.Unsubscribe()
	require_NoError(t, nc.FlushTimeout(time.Second))
	deadline := time.NewTimer(3 * time.Second)
	defer deadline.Stop()
	for {
		select {
		case ready := <-interest:
			if ready {
				return
			}
		case <-deadline.C:
			t.Fatalf("consumer leader %q interest did not reach server %q", leader.Name(), ingress.Name())
		}
	}
}

// Join the actual local/remote subscription used by the next operation.
func awaitExactSubjectInterest(t testing.TB, list *Sublist, subject string) {
	t.Helper()
	events := make(chan bool, 2)
	require_NoError(t, list.RegisterNotification(subject, events))
	defer list.ClearNotification(subject, events)
	deadline := time.NewTimer(time.Second)
	defer deadline.Stop()
	for {
		select {
		case ready := <-events:
			if ready {
				return
			}
		case <-deadline.C:
			t.Fatalf("subscription interest did not arrive for %q", subject)
		}
	}
}

func TestFileStoreLargeKVLookupCostControl(t *testing.T) {
	fs, err := newFileStore(
		FileStoreConfig{StoreDir: t.TempDir(), BlockSize: 4096, CacheExpire: 30 * time.Second},
		StreamConfig{Name: "zzz", Subjects: []string{"KV.STREAM_NAME.*"}, Storage: FileStorage, MaxMsgsPer: 1},
	)
	require_NoError(t, err)
	defer fs.Stop()
	val := bytes.Repeat([]byte("Z"), 1024)
	for i := 1; i <= 100000; i++ {
		_, _, err = fs.StoreMsg(fmt.Sprintf("KV.STREAM_NAME.%d", i), nil, val, 0)
		require_NoError(t, err)
	}
	fs.mu.RLock()
	first, last := fs.blks[0], fs.lmb
	fs.mu.RUnlock()
	for _, entry := range []struct {
		name  string
		block *msgBlock
	}{{"first", first}, {"last", last}} {
		entry.block.mu.Lock()
		t.Logf("original %s: cache=%t elastic=%t subjects=%t pending=%d", entry.name,
			entry.block.cache != nil, entry.block.ecache.Value() != nil, entry.block.fss != nil, entry.block.pendingWriteSizeLocked())
		entry.block.mu.Unlock()
	}
	threadCPU := func() time.Duration {
		var usage unix.Timespec
		require_NoError(t, unix.ClockGettime(unix.CLOCK_THREAD_CPUTIME_ID, &usage))
		return time.Duration(usage.Nano())
	}
	runtime.LockOSThread()
	defer runtime.UnlockOSThread()
	for _, cold := range []bool{false, true} {
		for _, entry := range []struct {
			subject string
			block   *msgBlock
		}{{"KV.STREAM_NAME.100000", last}, {"KV.STREAM_NAME.1", first}} {
			wallSamples, cpuSamples := make([]time.Duration, 0, 10000), make([]time.Duration, 0, 10000)
			overBudget := 0
			for i := 0; i < 10000; i++ {
				if cold {
					entry.block.mu.Lock()
					_, err := entry.block.flushPendingMsgsLocked()
					if err == nil {
						entry.block.clearCache()
					}
					cold := entry.block.cache == nil && entry.block.ecache.Value() == nil
					entry.block.mu.Unlock()
					require_NoError(t, err)
					require_True(t, cold)
				}
				cpu := threadCPU()
				start := time.Now()
				sm, err := fs.LoadLastMsg(entry.subject, nil)
				elapsed := time.Since(start)
				used := threadCPU() - cpu
				require_NoError(t, err)
				require_True(t, bytes.Equal(sm.msg, val))
				wallSamples = append(wallSamples, elapsed)
				cpuSamples = append(cpuSamples, used)
				if elapsed > 200*time.Microsecond {
					if overBudget < 10 {
						t.Logf("outlier cold=%t subject=%s sample=%d wall=%v thread_cpu=%v", cold, entry.subject, i, elapsed, used)
					}
					overBudget++
				}
			}
			sort.Slice(wallSamples, func(i, j int) bool { return wallSamples[i] < wallSamples[j] })
			sort.Slice(cpuSamples, func(i, j int) bool { return cpuSamples[i] < cpuSamples[j] })
			t.Logf("cold=%t subject=%s wall median=%v p99=%v max=%v CPU median=%v p99=%v max=%v over200us=%d/10000",
				cold, entry.subject, wallSamples[5000], wallSamples[9900], wallSamples[9999], cpuSamples[5000], cpuSamples[9900], cpuSamples[9999], overBudget)
		}
	}
}
