// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
func TestRPMConsumerFollowerPreservesPendingReply(t *testing.T) {
	for _, fail := range []bool{false, true} {
		t.Run(fmt.Sprintf("error=%v", fail), func(t *testing.T) {
			c := createJetStreamClusterExplicit(t, "REPLY", 3)
			defer c.shutdown()
			nc, js := jsClientConnect(t, c.randomServer())
			defer nc.Close()
			_, err := js.AddStream(&nats.StreamConfig{Name: "REPLY", Subjects: []string{"reply.data"}, Replicas: 3})
			require_NoError(t, err)
			_, err = js.AddConsumer("REPLY", &nats.ConsumerConfig{Durable: "C", Replicas: 3, AckPolicy: nats.AckExplicitPolicy})
			require_NoError(t, err)
			target := c.randomNonConsumerLeader(globalAccountName, "REPLY", "C")
			require_NotNil(t, target)
			stream, err := target.GlobalAccount().lookupStream("REPLY")
			require_NoError(t, err)
			consumer := stream.lookupConsumer("C")
			require_NotNil(t, consumer)
			targetJS := target.getJetStream()
			original := consumer.consumerAssignment()
			targetJS.mu.RLock()
			pending := original.clone()
			targetJS.mu.RUnlock()
			pending.clearResponded()
			if fail {
				pending.err = errors.New("injected pending-assignment failure")
			}
			pending.Reply = nats.NewInbox()
			pending.Subject = fmt.Sprintf(JSApiDurableCreateT, "REPLY", "C")

			// API responses use the system account before service-import forwarding.
			// Complete the local system-account subscription before installing the assignment.
			observer, _ := jsClientConnect(t, target, nats.UserInfo("admin", "s3cr3t!"))
			defer observer.Close()
			replies, err := observer.SubscribeSync(pending.Reply)
			require_NoError(t, err)
			require_NoError(t, observer.Flush())
			consumer.setConsumerAssignment(pending)
			// A previously sent response remains claimed through follower callbacks.
			pending.markResponded()
			for i := 0; i < 10; i++ {
				require_NoError(t, targetJS.processConsumerLeaderChange(consumer, false, consumer.raftNode().Term()))
				require_True(t, pending.hasResponded())
			}
			pending.clearResponded()
			for i := 0; i < 10; i++ {
				require_NoError(t, targetJS.processConsumerLeaderChange(consumer, false, consumer.raftNode().Term()))
				require_False(t, pending.hasResponded())
			}

			request := JSApiLeaderStepdownRequest{Placement: &Placement{Preferred: target.Name()}}
			data, err := json.Marshal(request)
			require_NoError(t, err)
			_, err = nc.Request(fmt.Sprintf(JSApiConsumerLeaderStepDownT, "REPLY", "C"), data, time.Second)
			require_NoError(t, err)
			reply, err := replies.NextMsg(5 * time.Second)
			if err != nil {
				t.Logf("claimed=%v leader=%v same-assignment=%v", pending.hasResponded(), target.JetStreamIsConsumerLeader(globalAccountName, "REPLY", "C"), consumer.consumerAssignment() == pending)
			}
			require_NoError(t, err)
			var response JSApiConsumerCreateResponse
			require_NoError(t, json.Unmarshal(reply.Data, &response))
			if fail {
				require_True(t, response.Error != nil && strings.Contains(response.Error.Description, "injected pending-assignment failure"))
			} else {
				require_True(t, response.Error == nil)
				require_True(t, response.ConsumerInfo != nil && response.Name == "C" && response.Stream == "REPLY")
			}
			require_True(t, pending.hasResponded())
			require_True(t, target.JetStreamIsConsumerLeader(globalAccountName, "REPLY", "C"))
			// Synchronous duplicate callbacks must not emit another API response.
			before := atomic.LoadInt64(&targetJS.apiTotal)
			for i := 0; i < 10; i++ {
				require_NoError(t, targetJS.processConsumerLeaderChange(consumer, true, consumer.raftNode().Term()))
			}
			require_Equal(t, atomic.LoadInt64(&targetJS.apiTotal), before)
		})
	}
}
