# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json
base=Path('work/nats-prepared-35/nats-server-2.15.0');out=Path('work/nats-consumer-removal-194');out.mkdir()
s=(base/'server/jetstream_api.go').read_text();a=s.index('func (s *Server) jsConsumerInfoRequest(');b=s.index('\nfunc ',a+1);body=s[a:b]
needle='\tif s.JetStreamIsClustered() {';assert body.count(needle)==1;body=body.replace(needle,'\tclustered := s.JetStreamIsClustered()\n\tif clustered {')
needle='\tmset, err := acc.lookupStream(streamName)\n\tif err != nil {';assert body.count(needle)==1
body=body.replace(needle,needle+'''
        if clustered {
            // The local stream can disappear after the consumer-leader check
            // during peer removal. Its absence is not authoritative cluster
            // state: let the current consumer or meta leader answer instead.
            return
        }''')
(out/'jetstream_api.go').write_text(s[:a]+body+s[b:])
test=r'''
// A local stream can be removed after a consumer-leader snapshot. Keep the
// metadata assignment intact to exercise that interval without timing sleeps.
func TestJetStreamConsumerInfoMissingLocalStream(t *testing.T) {
 c:=createJetStreamClusterExplicit(t,"R3S",3);defer c.shutdown()
 nc,js:=jsClientConnect(t,c.randomServer());defer nc.Close()
 _,err:=js.AddStream(&nats.StreamConfig{Name:"TEST",Subjects:[]string{"foo"},Replicas:3});require_NoError(t,err)
 ci,err:=js.AddConsumer("TEST",&nats.ConsumerConfig{Durable:"C",AckPolicy:nats.AckExplicitPolicy,Replicas:1});require_NoError(t,err)
 target:=c.serverByName(ci.Cluster.Leader);require_NotNil(t,target)
 acc,err:=target.lookupAccount(globalAccountName);require_NoError(t,err)
 acc.mu.RLock();jsa:=acc.js;acc.mu.RUnlock();require_NotNil(t,jsa)
 mset,err:=acc.lookupStream("TEST");require_NoError(t,err)
 jsa.mu.Lock();delete(jsa.streams,"TEST");jsa.mu.Unlock()
 restored:=false
 restore:=func(){if !restored {jsa.mu.Lock();jsa.streams["TEST"]=mset;jsa.mu.Unlock();restored=true}}
 defer restore()
 apiCounts:=func()(uint64,uint64){jsa.usageMu.RLock();defer jsa.usageMu.RUnlock();return jsa.usageApi,jsa.usageErr}
 beforeTotal,beforeErrors:=apiCounts()
 direct:=&client{acc:acc,srv:target}
 subject:=fmt.Sprintf(JSApiConsumerInfoT,"TEST","C")
 target.jsConsumerInfoRequest(nil,direct,nil,subject,_EMPTY_,nil)
 total,errors:=apiCounts();require_Equal(t,total,beforeTotal);require_Equal(t,errors,beforeErrors)
 restore()
 // Restoring local ownership permits the normal information response.
 target.jsConsumerInfoRequest(nil,direct,nil,subject,_EMPTY_,nil)
 total,errors=apiCounts();require_Equal(t,total,beforeTotal+1);require_Equal(t,errors,beforeErrors)
 live,err:=js.ConsumerInfo("TEST","C");require_NoError(t,err);require_Equal(t,live.Name,"C")
 // The meta leader still reports authoritative missing-consumer/stream errors.
 _,err=js.ConsumerInfo("TEST","MISSING");require_Error(t,err,nats.ErrConsumerNotFound)
 _,err=js.ConsumerInfo("MISSING","C");require_Error(t,err,nats.ErrStreamNotFound)
}

func TestJetStreamConsumerInfoMissingStreamStandalone(t *testing.T) {
 s:=RunBasicJetStreamServer(t);defer s.Shutdown()
 nc,js:=jsClientConnect(t,s);defer nc.Close()
 _,err:=js.ConsumerInfo("MISSING","C");require_Error(t,err,nats.ErrStreamNotFound)
 _,err=js.AddStream(&nats.StreamConfig{Name:"TEST",Subjects:[]string{"foo"}});require_NoError(t,err)
 _,err=js.ConsumerInfo("TEST","MISSING");require_Error(t,err,nats.ErrConsumerNotFound)
}
'''
(out/'jetstream_cluster_1_test.go').write_text((base/'server/jetstream_cluster_1_test.go').read_text()+test)
j={'source':str(base),'workers':3,'cases':[]}
for t in ('fedora','leap','el10'):
 j['cases'].append({'target':t,'name':t+'-nats-consumer-removal-194','count':20,'race':True,'gomaxprocs':2,'writable_copy':True,'pattern':'^TestJetStream(ConsumerInfoMissing(LocalStream|StreamStandalone)|ClusterStreamPeerRemove(EphemeralDeleted|ConsumerRemap))$','sublist':str(base/'server/sublist.go'),'overlays':{str(out/n):'server/'+n for n in ('jetstream_api.go','jetstream_cluster_1_test.go')}})
(out/'config.json').write_text(json.dumps(j,indent=2)+'\n')
