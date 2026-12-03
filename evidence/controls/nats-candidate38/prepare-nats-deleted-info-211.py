# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json

base = Path('work/nats-prepared-37/nats-server-2.15.0')
old = Path('work/nats-deleted-info-210')
out = Path('work/nats-deleted-info-211')
out.mkdir()
s = (old / 'jetstream_api.go').read_text()
a = s.index('func (s *Server) jsConsumerInfoRequest(')
b = s.index('\nfunc ', a + 1)
body = s[a:b]
start = body.index('\t\t\t\t\t// A removal or replacement')
end = body.index('\n\t\t\t\t\ts.sendAPIResponse',start)
body = body[:start] + '''                    resp.ConsumerInfo = js.consumerAssignmentInfo(acc.Name, streamName, consumerName, ca)
                    if resp.ConsumerInfo == nil { return }
                    b := s.jsonResponse(resp)''' + body[end:]
helper = '''// consumerAssignmentInfo returns startup information only while the captured
// assignment still belongs to this name. A removal/replacement can complete
// while the caller releases the JS lock to examine the consumer's Raft group.
func (js *jetStream) consumerAssignmentInfo(account, stream, consumer string, ca *consumerAssignment) *ConsumerInfo {
    js.mu.RLock()
    defer js.mu.RUnlock()
    if ca == nil || js.consumerAssignmentOrInflight(account, stream, consumer) != ca {
        return nil
    }
    return &ConsumerInfo{
        Stream: ca.Stream,
        Name: ca.Name,
        Created: ca.Created,
        Config: setDynamicConsumerMetadata(ca.Config),
        TimeStamp: time.Now().UTC(),
    }
}

'''
final = s[:a] + body + s[b:] + '\n' + helper
(out / 'jetstream_api.go').write_text(final)
hook_at = '''		if !isLeader {
			isLeaderLess = groupLeaderless && time.Since(groupCreated) > lostQuorumInterval
		}
		js.mu.RUnlock()'''
assert final.count(hook_at)==1
instrumented=final.replace(hook_at,hook_at+'''
        if hook, ok := rpmConsumerInfoSnapshotHooks.LoadAndDelete(s); ok { hook.(func())() }''')
(out / 'instrumented-jetstream_api.go').write_text(instrumented+'\nvar rpmConsumerInfoSnapshotHooks sync.Map\n')
test = r'''
// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
func TestJetStreamConsumerAssignmentInfoLifetime(t *testing.T) {
    c:=createJetStreamClusterExplicit(t,"R3S",3);defer c.shutdown()
    nc,clientJS:=jsClientConnect(t,c.randomServer());defer nc.Close()
    _,err:=clientJS.AddStream(&nats.StreamConfig{Name:"TEST",Subjects:[]string{"foo"},Replicas:3});require_NoError(t,err)
    _,err=clientJS.AddConsumer("TEST",&nats.ConsumerConfig{Durable:"C",AckPolicy:nats.AckExplicitPolicy,Replicas:3});require_NoError(t,err)
    consumerLeader:=c.consumerLeader(globalAccountName,"TEST","C");require_NotNil(t,consumerLeader)
    metaLeader:=c.leader();require_NotNil(t,metaLeader)
    var target *Server
    for _,srv:=range c.servers {if srv!=consumerLeader && srv!=metaLeader {target=srv;break}}
    require_NotNil(t,target)
    meta:=metaLeader.getJetStream().getMetaGroup().(*raft)
    meta.RLock();committed:=meta.commit;meta.RUnlock()
    js:=target.getJetStream()
    awaitRaftProgress(t,js.getMetaGroup().(*raft),committed,0,false)
    js.mu.RLock();ca:=js.consumerAssignment(globalAccountName,"TEST","C");js.mu.RUnlock()
    require_NotNil(t,ca)
    info:=js.consumerAssignmentInfo(globalAccountName,"TEST","C",ca)
    require_NotNil(t,info)
    require_Equal(t,info.Name,"C");require_Equal(t,info.Stream,"TEST")
    require_True(t,info.Created.Equal(ca.Created));require_Equal(t,info.Config.Durable,"C")
    require_True(t,js.consumerAssignmentInfo(globalAccountName,"TEST","C",nil)==nil)
    require_True(t,js.consumerAssignmentInfo(globalAccountName,"MISSING","C",ca)==nil)
    require_True(t,js.consumerAssignmentInfo(globalAccountName,"TEST","MISSING",ca)==nil)
    // A replacement under the same name invalidates the prior snapshot too.
    js.mu.Lock();replacement:=ca.clone();replacement.Created=ca.Created.Add(time.Second)
    sa:=js.streamAssignment(globalAccountName,"TEST");sa.consumers["C"]=replacement;js.mu.Unlock()
    restore:=func(){js.mu.Lock();sa.consumers["C"]=ca;js.mu.Unlock()}
    func(){
        defer restore()
        require_True(t,js.consumerAssignmentInfo(globalAccountName,"TEST","C",ca)==nil)
        current:=js.consumerAssignmentInfo(globalAccountName,"TEST","C",replacement)
        require_NotNil(t,current);require_True(t,current.Created.Equal(replacement.Created))
    }()
    // Complete the actual deletion path; its detached object remains valid
    // Go memory, but must no longer be reported as an initializing consumer.
    js.mu.RLock();removal:=ca.clone();js.mu.RUnlock();removal.Reply=_EMPTY_
    js.processConsumerRemoval(removal)
    require_True(t,js.consumerAssignmentInfo(globalAccountName,"TEST","C",ca)==nil)
    live,err:=clientJS.ConsumerInfo("TEST","C");require_NoError(t,err);require_Equal(t,live.Name,"C")
    require_NoError(t,clientJS.DeleteConsumer("TEST","C"))
}
'''
(out / 'jetstream_cluster_1_test.go').write_text((base/'server/jetstream_cluster_1_test.go').read_text()+test)
(out / 'instrumented-jetstream_cluster_1_test.go').write_text((old/'jetstream_cluster_1_test.go').read_text()+test)
c={'source':str(base),'workers':3,'cases':[]}
for target in ('fedora','leap','el10'):
    for mode,count,files,pattern in [
        ('permanent',20,('jetstream_api.go','jetstream_cluster_1_test.go'),
         '^TestJetStream(ConsumerAssignmentInfoLifetime|ConsumerInfoMissing(LocalStream|StreamStandalone)|ClusterWorkQueueLosingMessagesOnConsumerDelete)$'),
        ('interleaving',20,('instrumented-jetstream_api.go','instrumented-jetstream_cluster_1_test.go'),
         '^TestJetStreamConsumerInfoSnapshotAfterDeletion$')]:
        c['cases'].append({'target':target,'name':f'{target}-nats-deleted-info-211-{mode}',
            'count':count,'race':True,'gomaxprocs':2,'writable_copy':True,'pattern':pattern,
            'sublist':str(base/'server/sublist.go'),
            'overlays':{str(out/files[0]):'server/jetstream_api.go',str(out/files[1]):'server/jetstream_cluster_1_test.go'}})
(out/'config.json').write_text(json.dumps(c,indent=2)+'\n')
