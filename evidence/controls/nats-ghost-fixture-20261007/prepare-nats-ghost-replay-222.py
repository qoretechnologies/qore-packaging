# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
source=Path('work/nats-prepared-40/nats-server-2.15.0');out=Path('work/nats-ghost-replay-222');out.mkdir()
helpers=(source/'server/jetstream_helpers_test.go').read_text()
addition=r'''
// ghostConsumerReplay owns the concurrent replay operations in the restart
// fixture. Start calls finish before Stop; Stop can be called more than once.
// Cleanup cancels in-flight requests and joins every worker even after Fatal.
type ghostConsumerReplay struct {
    ctx context.Context
    cancel context.CancelFunc
    workers sync.WaitGroup
}

func newGhostConsumerReplay(t testing.TB) *ghostConsumerReplay {
    ctx, cancel := context.WithCancel(context.Background())
    replay := &ghostConsumerReplay{ctx: ctx, cancel: cancel}
    t.Cleanup(replay.stop)
    return replay
}

func (replay *ghostConsumerReplay) start(id int, fetch func(context.Context, int)) {
    replay.workers.Add(1)
    go func() {
        defer replay.workers.Done()
        for replay.ctx.Err() == nil {
            fetch(replay.ctx, id)
        }
    }()
}

func (replay *ghostConsumerReplay) stop() {
    replay.cancel()
    replay.workers.Wait()
}
'''
for imp in ['context','sync']:
 if '\n\t"'+imp+'"' not in helpers:helpers=helpers.replace('import (','import (\n\t"'+imp+'"',1)
(out/'jetstream_helpers_test.go').write_text(helpers+addition)
(out/'baseline-jetstream_helpers_test.go').write_text(helpers+addition.replace('    t.Cleanup(replay.stop)\n',''))
s=(source/'server/norace_1_test.go').read_text();begin=s.index('func TestNoRaceJetStreamClusterGhostConsumers');end=s.index('\n}\n',begin)+3;body=s[begin:end]
body=body.replace('\tfetch := func(id int) {','\treplay := newGhostConsumerReplay(t)\n\tdefer replay.stop() // Join before the client and servers are closed.\n\treplayJS, err := nc.JetStream(nats.Context(replay.ctx))\n\trequire_NoError(t, err)\n\n\tfetch := func(ctx context.Context, id int) {').replace('js.PullSubscribe(subject,','replayJS.PullSubscribe(subject,').replace('subscription.Fetch(int(info.NumPending))','subscription.Fetch(int(info.NumPending), nats.Context(ctx))')
a=body.index('\treplay := func(ctx context.Context, id int)');b=body.index('\ttime.Sleep(5 * time.Second)',a)
body=body[:a]+'\tfor id := 0; id < 10; id++ {\n\t\treplay.start(id, fetch)\n\t}\n\n'+body[b:]
for i in range(5,10):body=body.replace(f'go replay(ctx, {i})',f'replay.start({i}, fetch)')
body=body.replace('\tcancel()','\treplay.stop()')
(out/'norace_1_test.go').write_text(s[:begin]+body+s[end:])
tests=r'''
// The subtest boundary models both ordinary fixture return and an early Fatal:
// testing runs registered cleanup in either case. Every worker is known to be
// inside its cancellable operation before that boundary is crossed.
func TestRPMGhostReplayCleanup(t *testing.T) {
    for _, workers := range []int{0, 1, 10, 25} {
        t.Run(fmt.Sprint(workers), func(t *testing.T) {
            var replay *ghostConsumerReplay
            var active atomic.Int64
            entered := make(chan int, workers)
            t.Run("owner", func(t *testing.T) {
                replay = newGhostConsumerReplay(t)
                for id := 0; id < workers; id++ {
                    replay.start(id, func(ctx context.Context, id int) {
                        active.Add(1)
                        entered <- id
                        <-ctx.Done()
                        active.Add(-1)
                    })
                }
                seen := make(map[int]bool)
                for id := 0; id < workers; id++ {
                    worker := <-entered
                    require_False(t, seen[worker])
                    seen[worker] = true
                }
            })
            // Emergency cleanup also keeps the deliberately broken baseline
            // control from leaking workers into any later test.
            defer replay.stop()
            require_Equal(t, active.Load(), int64(0))
            require_Equal(t, replay.ctx.Err(), context.Canceled)
            replay.stop() // Explicit completion followed by cleanup is safe.
        })
    }
}

func TestRPMGhostReplayJoinAndCancellation(t *testing.T) {
    replay := newGhostConsumerReplay(t)
    defer replay.stop()
    entered, release, exited := make(chan struct{}), make(chan struct{}), make(chan struct{})
    replay.start(7, func(ctx context.Context, id int) {
        if id != 7 { panic("wrong replay ID") }
        close(entered)
        <-ctx.Done()
        <-release // Model request cleanup that finishes after cancellation.
        close(exited)
    })
    <-entered
    stopped := make(chan struct{})
    go func() { replay.stop(); close(stopped) }()
    <-replay.ctx.Done()
    select {
    case <-stopped:
        t.Fatal("Stop returned before worker cleanup finished")
    default:
    }
    close(release)
    <-stopped
    select {
    case <-exited:
    default:
        t.Fatal("worker was not joined")
    }
    // Starting after cancellation cannot execute another operation.
    replay.start(8, func(context.Context, int) { panic("replay after cancellation") })
    replay.stop()
}
'''
(out/'jetstream_cluster_4_test.go').write_text((source/'server/jetstream_cluster_4_test.go').read_text()+tests)
subprocess.run(['gofmt','-w',*[str(p) for p in out.glob('*.go')]],check=True)
cases=[]
for target in ['fedora','leap','el10']:
 for mode in ['baseline','fixed']:
  overlays={str(out/'jetstream_cluster_4_test.go'):'server/jetstream_cluster_4_test.go',str(out/(('baseline-' if mode=='baseline' else '')+'jetstream_helpers_test.go')):'server/jetstream_helpers_test.go'}
  cases.append(dict(name=f'{target}-nats-ghost-replay-222-{mode}',target=target,sublist=str(source/'server/sublist.go'),overlays=overlays,race=True,count=1 if mode=='baseline' else 100,pattern='^TestRPMGhostReplay'))
(out/'config.json').write_text(json.dumps(dict(source=str(source),workers=3,cases=cases),indent=2)+'\n')
