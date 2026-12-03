# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-26/nats-server-2.15.0');out=Path('work/nats-state-batch-150');out.mkdir()
s=(base/'server/jetstream_cluster_1_test.go').read_text();a=s.index('func TestJetStreamClusterConsumerState(');b=s.index('\nfunc ',a+1);part=s[a:b]
part=part.replace('\t// Pull 5 messages and ack.', '''    // Consumer creation completes before its request subscription reaches
    // the non-replica ingress server used by this failover test.
    awaitConsumerRouteInterest(t, c, nc, c.consumerLeader(globalAccountName, "TEST", "dlc"))

    // Pull 5 messages and ack.''')
part=part.replace('\t\tm.AckSync()','\t\trequire_NoError(t, m.AckSync())')
part=part.replace('\t// Let state propagate for exact comparison below.\n\ttime.Sleep(200 * time.Millisecond)\n','\t// AckSync replies only after the acknowledgement is committed.\n')
part=part.replace('\t// Now make sure we can receive new messages.','\tawaitConsumerRouteInterest(t, c, nc, c.consumerLeader(globalAccountName, "TEST", "dlc"))\n\n\t// Now make sure we can receive new messages.')
part=part.replace('\tnci, _ = sub.ConsumerInfo()','\tnci, err = sub.ConsumerInfo()\n\trequire_NoError(t, err)');s=s[:a]+part+s[b:];(out/'jetstream_cluster_1_test.go').write_text(s)
s=(base/'server/jetstream_batching_test.go').read_text();a=s.index('func TestJetStreamAtomicBatchPublishCleanup(');b=s.index('\nfunc ',a+1);part=s[a:b]
part=part.replace('\t\t// Publish a partial batch that needs to be cleaned up.', '\t\tawaitStreamRouteInterest(t, c, nc, "TEST")\n\n\t\t// Publish a partial batch that needs to be cleaned up.')
needle='\t\trequire_NoError(t, nc.PublishMsg(m))';assert part.count(needle)==1
part=part.replace(needle,'''        // This partial batch and the independent committing batch can use
        // different route-pool connections. Join its flow-control ack first.
        flowAck, err := nc.RequestMsg(m, time.Second)
        require_NoError(t, err)
        require_Len(t, len(flowAck.Data), 0)''');s=s[:a]+part+s[b:];(out/'jetstream_batching_test.go').write_text(s)
subprocess.run(['gofmt','-w',*[str(p) for p in out.glob('*.go')]],check=True)
c={'source':str(base),'workers':3,'cases':[]}
for t in ('fedora','leap','el10'):
 c['cases'] += [ {'target':t,'name':f'{t}-nats-state-batch-fixed-150','count':100,'race':True,'pattern':'^Test(JetStreamClusterConsumerState|JetStreamAtomicBatchPublishCleanup)$','sublist':str(base/'server/sublist.go'),'overlays':{str(p):'server/'+p.name for p in out.glob('*.go')}}, {'target':t,'name':f'{t}-nats-state-batch-original-150','count':50,'race':True,'pattern':'^Test(JetStreamClusterConsumerState|JetStreamAtomicBatchPublishCleanup)$','sublist':str(base/'server/sublist.go')} ]
p=out/'config.json';p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-state-batch-150-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
