# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
source=Path('work/nats-prepared-40/nats-server-2.15.0');old=Path('work/nats-ghost-replay-222');out=Path('work/nats-ghost-health-223');out.mkdir()
helpers=(old/'jetstream_helpers_test.go').read_text()
helpers+=r'''
// awaitGhostMetaHealth observes actual Raft traffic while a restarted member
// discovers its leader and catches up. The old one-second polling budget was
// shorter than even the minimum election delay used by this test suite.
func awaitGhostMetaHealth(ctx context.Context, srv *Server) error {
    if err := ctx.Err(); err != nil { return err }
    js := srv.getJetStream()
    if js == nil { return errors.New("JetStream is unavailable") }
    node, ok := js.getMetaGroup().(*raft)
    if !ok { return errors.New("meta Raft group is unavailable") }
    progress := make(chan struct{}, 1)
    observe := func(_ *subscription, _ *client, _ *Account, _, _ string, _ []byte) {
        select { case progress <- struct{}{}: default: }
    }
    node.Lock()
    appends, err := node.subscribe(node.asubj, observe)
    if err != nil { node.Unlock(); return err }
    replies, err := node.subscribe(node.areply, observe)
    if err != nil { node.unsubscribe(appends); node.Unlock(); return err }
    node.Unlock()
    defer func() {
        node.Lock()
        node.unsubscribe(appends)
        node.unsubscribe(replies)
        node.Unlock()
    }()
    for {
        health := srv.healthz(&HealthzOptions{JSMetaOnly: true})
        if health.Error == _EMPTY_ { return nil }
        select {
        case <-progress:
            // The observer may run before the Raft queue. A subsequent real
            // heartbeat confirms processing of the previous notification.
        case <-node.QuitC():
            return errors.New("meta Raft stopped before healthy")
        case <-ctx.Done():
            return fmt.Errorf("%s: %w", health.Error, ctx.Err())
        }
    }
}
'''
(out/'jetstream_helpers_test.go').write_text(helpers)
s=(old/'norace_1_test.go').read_text();begin=s.index('func TestNoRaceJetStreamClusterGhostConsumers');a=s.index('\t\tcheckFor(t, time.Second, 200*time.Millisecond, func() error {',begin);b=s.index('\n\t\tc.waitOnStreamLeader',a)
s=s[:a]+'''        // Allow an election and one retry; completion is driven by real
        // AppendEntries traffic, not a sleep or repeated timer check.
        ready, cancelReady := context.WithTimeout(context.Background(), 2*maxElectionTimeout+time.Second)
        err := awaitGhostMetaHealth(ready, restarted)
        cancelReady()
        require_NoError(t, err)
'''.rstrip()+s[b:]
(out/'norace_1_test.go').write_text(s)
tests=r'''
func TestRPMGhostMetaRestartReadiness(t *testing.T) {
    c := createJetStreamClusterExplicit(t, "GHOST-READY", 3)
    defer c.shutdown()
    for iteration := 0; iteration < 3; iteration++ {
        leader := c.leader()
        leader.Shutdown()
        restarted := c.restartServer(leader)
        ctx, cancel := context.WithTimeout(context.Background(), 2*maxElectionTimeout+time.Second)
        err := awaitGhostMetaHealth(ctx, restarted)
        cancel()
        require_NoError(t, err)
        require_Equal(t, restarted.healthz(&HealthzOptions{JSMetaOnly: true}).Error, _EMPTY_)
        // Pre-cancelled operations must not register observers or block.
        require_True(t, errors.Is(awaitGhostMetaHealth(ctx, restarted), context.Canceled))
    }
    standalone := RunBasicJetStreamServer(t)
    defer standalone.Shutdown()
    require_Error(t, awaitGhostMetaHealth(context.Background(), standalone))
}
'''
(out/'jetstream_cluster_4_test.go').write_text((old/'jetstream_cluster_4_test.go').read_text()+tests)
subprocess.run(['gofmt','-w',*[str(p) for p in out.glob('*.go')]],check=True)
cases=[]
for target in ['fedora','leap','el10']:
 cases.append(dict(name=f'{target}-nats-ghost-health-223-race',target=target,sublist=str(source/'server/sublist.go'),overlays={str(out/f):'server/'+f for f in ['jetstream_helpers_test.go','jetstream_cluster_4_test.go']},race=True,count=10,pattern='^TestRPMGhost'))
 cases.append(dict(name=f'{target}-nats-ghost-health-223-integration',target=target,sublist=str(source/'server/sublist.go'),overlays={str(out/f):'server/'+f for f in ['jetstream_helpers_test.go','norace_1_test.go']},race=False,count=3,pattern='^TestNoRaceJetStreamClusterGhostConsumers$'))
(out/'config.json').write_text(json.dumps(dict(source=str(source),workers=3,cases=cases),indent=2)+'\n')
