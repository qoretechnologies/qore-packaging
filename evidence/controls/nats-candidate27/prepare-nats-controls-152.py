# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-26/nats-server-2.15.0');out=Path('work/nats-controls-152');out.mkdir()
s=(base/'server/jetstream_batching_test.go').read_text();a=s.index('func TestJetStreamAtomicBatchPublishCleanup(');b=s.index('\nfunc ',a+1);part=s[a:b]
needle='\t\t// Publish a partial batch that needs to be cleaned up.';assert needle in part
part=part.replace(needle,r'''
        // Isolate the real startup ordering: ingress can parse a publish
        // before the remote stream's data subscription has arrived.
        ingress := c.randomNonStreamLeader(globalAccountName, "TEST")
        require_NotNil(t, ingress)
        nc.Close()
        nc, js = jsClientConnect(t, ingress)
        defer nc.Close()
        awaitStreamRouteInterest(t, c, nc, "TEST")
        list := ingress.GlobalAccount().sl
        subscriptions := append([]*subscription(nil), list.Match("foo").psubs...)
        require_True(t, len(subscriptions) > 0)
        for _, sub := range subscriptions { require_NoError(t, list.Remove(sub)) }
        restored := false
        restore := func() {
            if !restored {
                for _, sub := range subscriptions { require_NoError(t, list.Insert(sub)) }
                restored = true
            }
        }
        defer restore()
''' +needle)
needle='\t\trequire_NoError(t, nc.PublishMsg(m))';assert part.count(needle)==1
part=part.replace(needle,needle+'\n\t\trequire_NoError(t, nc.FlushTimeout(time.Second))\n\t\trestore()\n\t\tt.Log("first unacknowledged publish parsed before route interest; interest restored before committed batch")')
s=s[:a]+part+s[b:];p=out/'jetstream_batching_test.go';p.write_text(s);subprocess.run(['gofmt','-w',str(p)],check=True)
c={'source':str(base),'workers':3,'cases':[]}
for t in ('fedora','leap','el10'):
 c['cases'].append({'target':t,'name':f'{t}-nats-batch-negative-152','count':1,'race':True,'pattern':'^TestJetStreamAtomicBatchPublishCleanup$/^Commit$','sublist':str(base/'server/sublist.go'),'overlays':{str(p):'server/'+p.name}})
c['cases'].append({'target':'el10','name':'el10-nats-create-norace-152','count':1000,'race':False,'pattern':'^TestJetStreamAtomicBatchPublishCommitEob$/^Memory$/^Limits$/^R1$','sublist':str(base/'server/sublist.go'),'overlays':{'work/nats-create-151/jetstream_batching_test.go':'server/jetstream_batching_test.go'}})
p=out/'config.json';p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-controls-152-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
