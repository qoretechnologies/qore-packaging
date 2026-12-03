# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-26/nats-server-2.15.0');out=Path('work/nats-stall-155');out.mkdir()
s=(base/'server/client_test.go').read_text().replace('\t"testing"','\t"testing"\n\t"testing/synctest"',1)
s+=r'''
// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
// Exercise the actual wait path on virtual time: network and scheduler latency
// are not part of the producer's chosen per-client or per-read-loop budget.
func TestClientProducerStallBudgets(t *testing.T) {
    for _, test := range []struct {
        name string
        pending int64
        used, release, want time.Duration
        closed bool
        stalls int64
    }{
        {name: "minimum", pending: 99, want: stallClientMinDuration, stalls: 1},
        {name: "maximum-boundary", pending: 100, want: stallClientMaxDuration, stalls: 1},
        {name: "above-maximum", pending: 101, want: stallClientMaxDuration, stalls: 1},
        {name: "remaining-budget", pending: 100, used: stallTotalAllowed-time.Millisecond, want: time.Millisecond, stalls: 1},
        {name: "exhausted-budget", pending: 100, used: stallTotalAllowed, stalls: 1},
        {name: "overshot-budget", pending: 100, used: stallTotalAllowed+time.Nanosecond},
        {name: "released", pending: 100, closed: true, stalls: 1},
        {name: "released-before-deadline", pending: 100, release: time.Nanosecond, want: time.Nanosecond, stalls: 1},
    } {
        t.Run(test.name, func(t *testing.T) {
            synctest.Test(t, func(t *testing.T) {
                server := &Server{}
                producer := &client{srv: server}
                producer.in.tst = test.used
                consumer := &client{srv: server}
                consumer.out.mp = 100
                consumer.out.pb = test.pending
                consumer.out.stc = make(chan struct{})
                if test.closed { close(consumer.out.stc) }
                if test.release > 0 {
                    go func() {
                        <-time.After(test.release)
                        close(consumer.out.stc)
                    }()
                }
                consumer.mu.Lock()
                start := time.Now()
                consumer.stalledWait(producer)
                elapsed := time.Since(start)
                consumer.mu.Unlock()
                require_Equal(t, elapsed, test.want)
                require_Equal(t, producer.in.tst, test.used+test.want)
                require_Equal(t, atomic.LoadInt64(&consumer.stalls), test.stalls)
                require_Equal(t, atomic.LoadInt64(&server.stalls), test.stalls)
            })
        })
    }
    t.Run("read-loop-total", func(t *testing.T) {
        synctest.Test(t, func(t *testing.T) {
            server := &Server{}
            producer := &client{srv: server}
            consumer := &client{srv: server}
            consumer.out.mp = 100
            consumer.out.pb = 99
            consumer.out.stc = make(chan struct{})
            start := time.Now()
            for i := 0; i < 10; i++ {
                consumer.mu.Lock()
                consumer.stalledWait(producer)
                consumer.mu.Unlock()
                require_True(t, producer.in.tst <= stallTotalAllowed)
            }
            require_Equal(t, time.Since(start), stallTotalAllowed)
            require_Equal(t, producer.in.tst, stallTotalAllowed)
        })
    })
}
'''
(out/'client_test.go').write_text(s)
s=(base/'server/norace_2_test.go').read_text();a=s.index('func TestNoRaceProducerStallLimits(');b=s.index('\nfunc ',a+1);part=s[a:b]
part=part.replace('\tstart := time.Now()\n','').replace('\telapsed := time.Since(start)\n','').replace('\tstart = time.Now()\n','').replace('\telapsed = time.Since(start)\n','')
part=part.replace('\t// This should have not cleared on its own but should have between min and max pause.\n\trequire_True(t, elapsed >= stallClientMinDuration)\n\trequire_LessThan(t, elapsed, stallClientMaxDuration+5*time.Millisecond)\n','\t// The request deadline checks eventual delivery. Exact stall durations and\n\t// total budgets are checked by TestClientProducerStallBudgets, independent\n\t// of network round trips and scheduling latency.\n')
part=part.replace('\t// Now test total maximum by loading up a bunch of requests and measuring the last one.','\t// Exercise multiple requests through the real read loop and inspect counters.')
part=part.replace('\t\terr = ncProd.PublishRequest("foo", "bar", []byte("HELLO"))','\t\terr = ncProd.Publish("foo", []byte("HELLO"))') if False else part
part=part.replace('\n\trequire_True(t, elapsed >= stallTotalAllowed)\n\t// Should always be close to totalAllowed (e.g. 10ms), but if you run a lot of them in one go can bump up\n\t// just past it, hence the Max setting below to avoid a flapper.\n\trequire_LessThan(t, elapsed, stallTotalAllowed+20*time.Millisecond)\n','\n')
assert 'elapsed' not in part and 'start :=' not in part
s=s[:a]+part+s[b:];(out/'norace_2_test.go').write_text(s)
subprocess.run(['gofmt','-w',*[str(p) for p in out.glob('*.go')]],check=True)
c={'source':str(base),'workers':3,'cases':[]}
for target in ['fedora','leap','el10']:
 for race in [False,True]:
  c['cases'].append({'target':target,'name':f'{target}-nats-stall-155-'+('race' if race else 'normal'),'count':100,'race':race,'pattern':'^Test(ClientProducerStallBudgets|NoRaceProducerStallLimits)$','sublist':str(base/'server/sublist.go'),'overlays':{str(p):'server/'+p.name for p in out.glob('*.go')}})
p=out/'config.json';p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-stall-155-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
