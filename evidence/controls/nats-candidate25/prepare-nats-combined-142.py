# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,sys,subprocess
base=Path('work/nats-prepared-24/nats-server-2.15.0');out=Path('work/nats-combined-142');out.mkdir()
files={
 'server/jetstream_consumer_test.go':'work/nats-consumer-signals-131/jetstream_consumer_test.go',
 'server/rpm_route_interest_test.go':'work/nats-interest-128/rpm_route_interest_test.go',
 'server/jetstream_cluster_4_test.go':'work/nats-interest-128/jetstream_cluster_4_test.go',
 'server/jetstream_cluster_3_test.go':'work/nats-route-132/jetstream_cluster_3_test.go',
 'server/msgtrace_test.go':'work/nats-gateway-141/msgtrace_test.go',
 'server/mqtt_test.go':'work/nats-retained-133/mqtt_test.go',
 'test/ocsp_peer_test.go':'work/nats-ocsp-134/ocsp_peer_test.go',
 'server/jetstream_cluster_1_test.go':'work/nats-audit-diagnostic-129/jetstream_cluster_1_test.go',
 'server/norace_1_test.go':str(base/'server/norace_1_test.go'),
}
for dst,src in files.items():
 p=out/dst;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(Path(src).read_bytes())
# Merge the tested failure-only migration capture into the qualified retained fixture.
p=out/'server/mqtt_test.go';s=p.read_text();a=s.index('func TestMQTTTransferSessionStreamsToMuxed(');b=s.index('\nfunc ',a+1);ref=Path('work/nats-migration-diagnostic-136/mqtt_test.go').read_text();x=ref.index('func TestMQTTTransferSessionStreamsToMuxed(');y=ref.index('\nfunc ',x+1);p.write_text(s[:a]+ref[x:y]+s[b:])
# On audit-count failure, record both client API calls and every server response.
p=out/'server/jetstream_cluster_1_test.go';s=p.read_text();a=s.index('func TestJetStreamClusterCreateResponseAdvisoriesHaveSubject(');b=s.index('\nfunc ',a+1);part=s[a:b];needle='\tnc, js := jsClientConnect(t, s)';assert part.count(needle)==1
part=part.replace(needle,'''    var apiCalls []string
    trace := nats.ClientTrace{
        RequestSent: func(subject string, data []byte) { apiCalls = append(apiCalls, fmt.Sprintf("request %s %s", subject, data)) },
        ResponseReceived: func(subject string, data []byte, _ nats.Header) { apiCalls = append(apiCalls, fmt.Sprintf("response %s %s", subject, data)) },
    }
    nc, js := jsClientConnectEx(t, s, []nats.JSOpt{trace})
    defer func() { if t.Failed() { for _, call := range apiCalls { t.Log(call) } } }()
''');s=s[:a]+part+s[b:];p.write_text(s)
# Resource observations do not alter the measured sparse-delivery operation or its bound.
p=out/'server/norace_1_test.go';s=p.read_text();a=s.index('func TestNoRaceJetStreamSparseConsumers(');b=s.index('\nfunc ',a+1);part=s[a:b];part=part.replace('\t\t\tresult := testing.Benchmark(', '\t\t\tvar resourcesBefore, resourcesAfter runtime.MemStats\n\t\t\truntime.ReadMemStats(&resourcesBefore)\n\t\t\tresult := testing.Benchmark(',1);needle='\t\t\telapsed := time.Duration(result.NsPerOp())';part=part.replace(needle,'''            runtime.ReadMemStats(&resourcesAfter)
            t.Logf("sparse resources: heap=%d->%d bytes, GC cycles=%d, pause=%s", resourcesBefore.HeapAlloc, resourcesAfter.HeapAlloc, resourcesAfter.NumGC-resourcesBefore.NumGC, time.Duration(resourcesAfter.PauseTotalNs-resourcesBefore.PauseTotalNs))
''' +needle);p.write_text(s[:a]+part+s[b:])
subprocess.run(['gofmt','-w',*[str(out/p) for p in files]],check=True)
pattern='^Test(JetStreamConsumer(SignalCompletion|InfoNumPending|PullNoWaitBatchLargerThanPending)|JetStreamCluster(ConsumerPauseResumeViaEndpoint|KeyValueDesyncAfterHardKill|ConsumerMaxDeliveryNumAckPendingBug|CreateResponseAdvisoriesHaveSubject)|MsgTrace(WithRoutes|ResponsesServiceImport)|MQTT(RetainedNoMsgBodyCorruption|RetainedObserverCompletion|RetainedPingIsNotConsumerCompletion|TransferSessionStreamsToMuxed))$'
c={'source':str(base),'cases':[]}
for package,pat,count in [('server',pattern,3),('test','^TestOCSP(PeerPreserveRevokedCacheItem|RejectionObserverScope|PostHandshakeRejection)$',10)]:
 for t in ('fedora','leap','el10'):
  c['cases'].append({'target':t,'name':f'{t}-nats-combined-142-{package}','count':count,'race':True,'pattern':pat,'package':'./'+package,'writable_copy':package=='test','sublist':str(base/'server/sublist.go'),'overlays':{str(out/f):f for f in files}})
p=Path('work/nats-combined-142.json');p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-combined-142-driver.log').open('x') as log:
 a=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())];print('combined PID',os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=a,setsid=True))
