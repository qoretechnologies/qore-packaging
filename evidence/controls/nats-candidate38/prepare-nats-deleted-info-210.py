# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json

base = Path('work/nats-prepared-37/nats-server-2.15.0')
out = Path('work/nats-deleted-info-210')
out.mkdir()
source = (base / 'server/jetstream_api.go').read_text()
a = source.index('func (s *Server) jsConsumerInfoRequest(')
b = source.index('\nfunc ', a + 1)
body = source[a:b]
needle = '''					// Since we access consumerAssignment, need js lock.
					js.mu.RLock()
					resp.ConsumerInfo = &ConsumerInfo{'''
assert body.count(needle) == 1
fixed = body.replace(needle, '''					// A removal or replacement can invalidate the snapshot while
                    // the group lock was released. Never return startup info
                    // for an assignment that no longer belongs to this name.
					js.mu.RLock()
                    if js.consumerAssignmentOrInflight(acc.Name, streamName, consumerName) != ca {
                        js.mu.RUnlock()
                        return
                    }
					resp.ConsumerInfo = &ConsumerInfo{''')
(out / 'jetstream_api.go').write_text(source[:a] + fixed + source[b:])
hook_at = '''		if !isLeader {
			isLeaderLess = groupLeaderless && time.Since(groupCreated) > lostQuorumInterval
		}
		js.mu.RUnlock()'''
for name, part in [('original', body), ('fixed', fixed)]:
    assert part.count(hook_at) == 1
    instrumented = part.replace(hook_at, hook_at + '''
        // Diagnostic-only rendezvous; absent from the package patch.
        if hook, ok := rpmConsumerInfoSnapshotHooks.LoadAndDelete(s); ok {
            hook.(func())()
        }''')
    (out / (name + '-jetstream_api.go')).write_text(source[:a] + instrumented + source[b:] +
        '\n// Diagnostic-only synchronization.\nvar rpmConsumerInfoSnapshotHooks sync.Map\n')
test = r'''
// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.
func TestJetStreamConsumerInfoSnapshotAfterDeletion(t *testing.T) {
    c:=createJetStreamClusterExplicit(t,"R3S",3);defer c.shutdown()
    nc,js:=jsClientConnect(t,c.randomServer());defer nc.Close()
    _,err:=js.AddStream(&nats.StreamConfig{Name:"TEST",Subjects:[]string{"foo"},Replicas:3});require_NoError(t,err)
    _,err=js.AddConsumer("TEST",&nats.ConsumerConfig{Durable:"C",AckPolicy:nats.AckExplicitPolicy,Replicas:3});require_NoError(t,err)
    leader:=c.consumerLeader(globalAccountName,"TEST","C");require_NotNil(t,leader)
    metaLeader:=c.leader();require_NotNil(t,metaLeader)
    var target *Server
    for _,srv:=range c.servers { if srv!=leader && srv!=metaLeader {target=srv;break} }
    require_NotNil(t,target)
    meta:=metaLeader.getJetStream().getMetaGroup().(*raft)
    meta.RLock();committed:=meta.commit;meta.RUnlock()
    local:=target.getJetStream()
    awaitRaftProgress(t,local.getMetaGroup().(*raft),committed,0,false)
    local.mu.RLock();ca:=local.consumerAssignment(globalAccountName,"TEST","C");local.mu.RUnlock()
    require_NotNil(t,ca)
    acc:=target.GlobalAccount()
    mset,err:=acc.lookupStream("TEST");require_NoError(t,err)
    require_NotNil(t,mset.lookupConsumer("C"))
    acc.mu.RLock();jsa:=acc.js;acc.mu.RUnlock()
    counts:=func()(uint64,uint64) { jsa.usageMu.RLock();defer jsa.usageMu.RUnlock();return jsa.usageApi,jsa.usageErr }
    beforeTotal,beforeErrors:=counts()
    arrived,release,done:=make(chan struct{}),make(chan struct{}),make(chan struct{})
    var releaseOnce sync.Once
    resume:=func(){releaseOnce.Do(func(){close(release)})}
    defer resume()
    rpmConsumerInfoSnapshotHooks.Store(target,func(){close(arrived);<-release})
    defer rpmConsumerInfoSnapshotHooks.Delete(target)
    go func(){
        target.jsConsumerInfoRequest(nil,&client{acc:acc,srv:target},nil,
            fmt.Sprintf(JSApiConsumerInfoT,"TEST","C"),_EMPTY_,nil)
        close(done)
    }()
    deadline:=time.NewTimer(3*time.Second);defer deadline.Stop()
    select {case <-arrived:case <-deadline.C:t.Fatal("info request did not capture assignment")}
    // Execute the real metadata-removal path between the handler's snapshot
    // and its startup-info fallback. This also clears the old group's node.
    local.mu.RLock();removal:=ca.clone();local.mu.RUnlock();removal.Reply=_EMPTY_
    local.processConsumerRemoval(removal)
    local.mu.RLock();current:=local.consumerAssignment(globalAccountName,"TEST","C");local.mu.RUnlock()
    require_True(t,current==nil)
    require_True(t,mset.lookupConsumer("C")==nil)
    resume()
    select {case <-done:case <-deadline.C:t.Fatal("info request did not finish")}
    total,errors:=counts()
    require_Equal(t,total,beforeTotal)
    require_Equal(t,errors,beforeErrors)
    // The remaining authoritative leader still supplies live state.
    info,err:=js.ConsumerInfo("TEST","C");require_NoError(t,err);require_Equal(t,info.Name,"C")
    require_NoError(t,js.DeleteConsumer("TEST","C"))
}
'''
(out / 'jetstream_cluster_1_test.go').write_text((base / 'server/jetstream_cluster_1_test.go').read_text() + test)
c = {'source':str(base),'workers':3,'cases':[]}
for target in ('fedora','leap','el10'):
    for mode,count in [('original',1),('fixed',20)]:
        c['cases'].append({'target':target,'name':f'{target}-nats-deleted-info-210-{mode}',
            'count':count,'race':True,'gomaxprocs':2,'writable_copy':True,
            'pattern':'^TestJetStreamConsumerInfoSnapshotAfterDeletion$',
            'sublist':str(base/'server/sublist.go'),
            'overlays':{str(out/(mode+'-jetstream_api.go')):'server/jetstream_api.go',
                str(out/'jetstream_cluster_1_test.go'):'server/jetstream_cluster_1_test.go'}})
(out/'config.json').write_text(json.dumps(c,indent=2)+'\n')
