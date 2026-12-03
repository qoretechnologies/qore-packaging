// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
// A follower transition is not a response. A later election must still be able
// to answer the pending assignment. Select the new leader explicitly so no
// scheduling delay or probabilistic election is used to reproduce the defect.
func TestRPMStreamFollowerPreservesPendingReply(t *testing.T) {
	for _, fail := range []bool{false, true} {
		t.Run(fmt.Sprintf("error=%v", fail), func(t *testing.T) {
			c := createJetStreamClusterExplicit(t, "REPLY", 3)
			defer c.shutdown()
			nc, js := jsClientConnect(t, c.randomServer())
			defer nc.Close()
			_, err := js.AddStream(&nats.StreamConfig{Name: "REPLY", Subjects: []string{"reply.data"}, Replicas: 3})
			require_NoError(t, err)
			target := c.randomNonStreamLeader(globalAccountName, "REPLY")
			require_NotNil(t, target)
			stream, err := target.GlobalAccount().lookupStream("REPLY")
			require_NoError(t, err)
			targetJS := target.getJetStream()
			original := stream.streamAssignment()
			targetJS.mu.RLock()
			pending := original.clone()
			targetJS.mu.RUnlock()
			pending.clearResponded()
			if fail {
				pending.err = errors.New("injected pending-assignment failure")
			}
			pending.Reply = nats.NewInbox()
			pending.Subject = fmt.Sprintf(JSApiStreamUpdateT, "REPLY")

			// API responses use the system account before service-import forwarding.
			// Complete the local system-account subscription before installing the assignment.
			observer, _ := jsClientConnect(t, target, nats.UserInfo("admin", "s3cr3t!"))
			defer observer.Close()
			replies, err := observer.SubscribeSync(pending.Reply)
			require_NoError(t, err)
			require_NoError(t, observer.Flush())
			stream.setStreamAssignment(pending)
			// A previously sent response remains claimed through follower callbacks.
			pending.markResponded()
			for i := 0; i < 10; i++ {
				targetJS.processStreamLeaderChange(stream, false, stream.raftNode().Term())
				require_True(t, pending.hasResponded())
			}
			pending.clearResponded()
			for i := 0; i < 10; i++ {
				targetJS.processStreamLeaderChange(stream, false, stream.raftNode().Term())
				require_False(t, pending.hasResponded())
			}

			request := JSApiLeaderStepdownRequest{Placement: &Placement{Preferred: target.Name()}}
			data, err := json.Marshal(request)
			require_NoError(t, err)
			_, err = nc.Request(fmt.Sprintf(JSApiStreamLeaderStepDownT, "REPLY"), data, time.Second)
			require_NoError(t, err)
			reply, err := replies.NextMsg(5 * time.Second)
			if err != nil {
				t.Logf("claimed=%v leader=%v same-assignment=%v", pending.hasResponded(), target.JetStreamIsStreamLeader(globalAccountName, "REPLY"), stream.streamAssignment() == pending)
			}
			require_NoError(t, err)
			var response JSApiStreamCreateResponse
			require_NoError(t, json.Unmarshal(reply.Data, &response))
			if fail {
				require_True(t, response.Error != nil && strings.Contains(response.Error.Description, "injected pending-assignment failure"))
			} else {
				require_True(t, response.Error == nil)
				require_True(t, response.StreamInfo != nil && response.Config.Name == "REPLY")
			}
			require_True(t, pending.hasResponded())
			require_True(t, target.JetStreamIsStreamLeader(globalAccountName, "REPLY"))
			// Synchronous duplicate callbacks must not emit another API response.
			before := atomic.LoadInt64(&targetJS.apiTotal)
			for i := 0; i < 10; i++ {
				targetJS.processStreamLeaderChange(stream, true, stream.raftNode().Term())
			}
			require_Equal(t, atomic.LoadInt64(&targetJS.apiTotal), before)
		})
	}
}
