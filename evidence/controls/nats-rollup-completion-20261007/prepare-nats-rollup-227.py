# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
base=Path('work/nats-prepared-42/nats-server-2.15.0');out=Path('work/nats-rollup-227');out.mkdir()
s=(base/'server/jetstream_cluster_3_test.go').read_text();a=s.index('func TestJetStreamClusterRollupWithDiscardNewPerSubject');b=s.index('\n}\n',a)+3;body=s[a:b]
body=body.replace('var s *Server','var s *Server\n        var c *cluster',1).replace('c := createJetStreamClusterExplicit(t, "R3S", 3)','c = createJetStreamClusterExplicit(t, "R3S", 3)',1)
needle='\t\t// Populate two subjects at their per-subject limit.';assert body.count(needle)==1
body=body.replace(needle,'''        if c != nil { awaitStreamRouteInterest(t, c, nc, "TEST") }
        // An ephemeral R1 consumer may be placed on any stream replica. A
        // PubAck describes the leader's applied write, not every follower's
        // store. Complete the store update and its rollup before reading.
        awaitReplicas := func(sequence uint64) {
            if c == nil { return }
            for _, node := range c.servers {
                stream, lookupErr := node.GlobalAccount().lookupStream("TEST")
                require_NoError(t, lookupErr)
                awaitRollupStoredSequence(t, stream, sequence)
            }
        }
'''+needle)
needle='\t\t// Verify the rollup message is what we stored.';body=body.replace(needle,'        awaitReplicas(3)\n\n'+needle)
needle='\t\t// Only the rollup message should remain.';body=body.replace(needle,'        awaitReplicas(4)\n\n'+needle)
s=s[:a]+body+s[b:]
s+=r'''
// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
func awaitRollupStoredSequence(t *testing.T, stream *stream, sequence uint64) {
    t.Helper()
    observeStoredSequence(t, stream, sequence)()
    // The store callback precedes the rollup purge. processJetStreamMsg holds
    // stream.mu across both operations, so this joins the entire update.
    stream.mu.RLock()
    stream.mu.RUnlock()
}

func TestRPMRollupReplicaApplyBoundary(t *testing.T) {
    for _, storage := range []nats.StorageType{nats.MemoryStorage, nats.FileStorage} {
        t.Run(storage.String(), func(t *testing.T) {
            c := createJetStreamClusterExplicit(t, "BOUNDARY", 3)
            defer c.shutdown()
            nc, js := jsClientConnect(t, c.randomServer())
            defer nc.Close()
            _, err := js.AddStream(&nats.StreamConfig{Name: "TEST", Subjects: []string{"kv.>"}, Replicas: 3,
                Storage: storage, Discard: nats.DiscardNew, DiscardNewPerSubject: true,
                MaxMsgsPerSubject: 1, AllowRollup: true})
            require_NoError(t, err)
            awaitStreamRouteInterest(t, c, nc, "TEST")
            _, err = js.Publish("kv.A", []byte("old")); require_NoError(t, err)
            _, err = js.Publish("kv.B", []byte("other")); require_NoError(t, err)
            follower := c.randomNonStreamLeader(globalAccountName, "TEST")
            stream, err := follower.GlobalAccount().lookupStream("TEST")
            require_NoError(t, err)
            awaitRollupStoredSequence(t, stream, 2)
            node := stream.raftNode()
            require_NoError(t, node.PauseApply())
            defer node.ResumeApply()
            msg := nats.NewMsg("kv.A"); msg.Data = []byte("subject rollup"); msg.Header.Set(JSMsgRollup, JSMsgRollupSubject)
            ack, err := js.PublishMsg(msg); require_NoError(t, err); require_Equal(t, ack.Sequence, uint64(3))
            // No timing assumption: applying is explicitly paused. The leader's
            // acknowledgment cannot have made this replica's old value current.
            old, err := stream.store.LoadLastMsg("kv.A", new(StoreMsg)); require_NoError(t, err)
            require_Equal(t, string(old.msg), "old")
            current, err := js.GetLastMsg("TEST", "kv.A"); require_NoError(t, err)
            require_Equal(t, string(current.Data), "subject rollup")
            node.ResumeApply()
            awaitRollupStoredSequence(t, stream, 3)
            latest, err := stream.store.LoadLastMsg("kv.A", new(StoreMsg)); require_NoError(t, err)
            require_Equal(t, string(latest.msg), "subject rollup")
            var state StreamState; stream.store.FastState(&state)
            require_Equal(t, state.FirstSeq, uint64(2)); require_Equal(t, state.LastSeq, uint64(3)); require_Equal(t, state.Msgs, uint64(2))
            // Already-applied registration must complete without another write.
            awaitRollupStoredSequence(t, stream, 3)
            require_NoError(t, node.PauseApply())
            msg.Data = []byte("all rollup"); msg.Header.Set(JSMsgRollup, JSMsgRollupAll)
            ack, err = js.PublishMsg(msg); require_NoError(t, err); require_Equal(t, ack.Sequence, uint64(4))
            stream.store.FastState(&state); require_Equal(t, state.LastSeq, uint64(3)); require_Equal(t, state.Msgs, uint64(2))
            node.ResumeApply()
            awaitRollupStoredSequence(t, stream, 4)
            stream.store.FastState(&state)
            require_Equal(t, state.FirstSeq, uint64(4)); require_Equal(t, state.LastSeq, uint64(4)); require_Equal(t, state.Msgs, uint64(1))
            latest, err = stream.store.LoadLastMsg("kv.A", new(StoreMsg)); require_NoError(t, err)
            require_Equal(t, string(latest.msg), "all rollup")
        })
    }
}
'''
(out/'jetstream_cluster_3_test.go').write_text(s);subprocess.run(['gofmt','-w',str(out/'jetstream_cluster_3_test.go')],check=True)
cases=[dict(name=f'{t}-nats-rollup-227-fixed',target=t,sublist=str(base/'server/sublist.go'),overlays={str(out/'jetstream_cluster_3_test.go'):'server/jetstream_cluster_3_test.go'},race=True,count=30,pattern='^(TestJetStreamClusterRollupWithDiscardNewPerSubject|TestRPMRollupReplicaApplyBoundary)$') for t in ['fedora','leap','el10']]
(out/'config.json').write_text(json.dumps(dict(source=str(base),workers=3,cases=cases),indent=2)+'\n')
