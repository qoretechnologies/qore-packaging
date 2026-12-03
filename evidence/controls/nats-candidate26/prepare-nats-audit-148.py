# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-25/nats-server-2.15.0');out=Path('work/nats-audit-148');out.mkdir()
s=Path('work/nats-gateway-144/jetstream_cluster_1_test.go').read_text()
a=s.index('func TestJetStreamClusterCreateResponseAdvisoriesHaveSubject(');b=s.index('\nfunc ',a+1);part=s[a:b]
part=part.replace('\tvar apiCalls []string',r'''
    // The initial missing-consumer lookup fans out to all peers. Join every
    // handler before SubscribeSync creates that consumer, otherwise a late
    // peer can legitimately generate a second audit response after creation.
    lookupSubject := fmt.Sprintf(JSApiConsumerInfoT, "TEST", "DLC")
    lookupDone := make(chan struct{}, len(c.servers))
    for _, srv := range c.servers {
        jsrv := srv.getJetStream()
        matched := jsrv.apiSubs.Match(lookupSubject).psubs
        require_Equal(t, len(matched), 1)
        original := matched[0]
        replacement := &subscription{subject: append([]byte(nil), original.subject...),
            icb: func(sub *subscription, cl *client, acc *Account, subject, reply string, msg []byte) {
                original.icb(sub, cl, acc, subject, reply, msg)
                if subject == lookupSubject { lookupDone <- struct{}{} }
            }}
        require_NoError(t, jsrv.apiSubs.Remove(original))
        require_NoError(t, jsrv.apiSubs.Insert(replacement))
    }
    var apiCalls []string''')
needle='\t\t\tapiCalls = append(apiCalls, fmt.Sprintf("response %s %s", subject, data))'
assert needle in part
part=part.replace(needle,needle+r'''
            if subject == lookupSubject {
                deadline := time.NewTimer(5 * time.Second)
                defer deadline.Stop()
                for range c.servers {
                    select {
                    case <-lookupDone:
                    case <-deadline.C:
                        t.Fatal("initial consumer lookup did not finish on every peer")
                    }
                }
            }''')
needle='\tdefer sub.Unsubscribe()\n';assert needle in part
part=part.replace(needle,needle+r'''
    require_NoError(t, nc.FlushTimeout(time.Second))
    for _, srv := range c.servers {
        awaitExactSubjectInterest(t, srv.GlobalAccount().sl, "$JS.EVENT.ADVISORY.API")
    }
''',1)
s=s[:a]+part+s[b:]
control=Path('work/nats-audit-fanout-147/jetstream_cluster_1_test.go').read_text()
s+='\n'+control[control.index('// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.\n// An API response'):]
p=out/'jetstream_cluster_1_test.go';p.write_text(s)
(out/'gateway_test.go').write_bytes(Path('work/nats-gateway-144/gateway_test.go').read_bytes())
subprocess.run(['gofmt','-w',str(p)],check=True)
config={'source':str(base),'cases':[{'target':t,'name':f'{t}-nats-audit-148','count':100,'race':True,'pattern':'^TestJetStream(ClusterCreateResponseAdvisoriesHaveSubject|APIAuditDelayedConsumerLookup)$','sublist':str(base/'server/sublist.go'),'overlays':{str(p):'server/'+p.name}} for t in ('fedora','leap','el10')]}
p=out/'config.json';p.write_text(json.dumps(config,indent=2)+'\n')
with Path('results/nats-audit-148-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
