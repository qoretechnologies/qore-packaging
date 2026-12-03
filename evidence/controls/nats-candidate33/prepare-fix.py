# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
base=Path('work/nats-prepared-32/nats-server-2.15.0');out=Path('work/nats-trace-cleanup-171')
s=(base/'server/msgtrace.go').read_text()
s=s.replace('\tsiMu  sync.RWMutex\n','\tsiMu  sync.RWMutex\n\tdispatchComplete bool // Protected by siMu; no further hops can be added.\n',1)
needle='\tt.srv.sendInternalAccountSysMsg(t.acc, t.dest, &t.event.Server, t.event, t.ct)'
assert s.count(needle)==1
s=s.replace(needle,'''    // Remote trace responses may arrive while local dispatch still creates
    // imports and hops. Only now is the expected response tree complete.
    t.siMu.Lock()
    t.dispatchComplete = true
    t.removeCompleteRespServiceImports()
    t.siMu.Unlock()
'''+needle)
needle='\tif t.allRespServiceImportReceived(t.rsi) {'
assert s.count(needle)==1
s=s.replace(needle,'''    t.removeCompleteRespServiceImports()
}

// Lock is held on entry. Recheck both when a response arrives and when local
// dispatch finishes, including the case where every response arrived early.
func (t *msgTrace) removeCompleteRespServiceImports() {
    if t.dispatchComplete && t.rsi != nil && t.allRespServiceImportReceived(t.rsi) {''')
(out/'msgtrace.go').write_text(s)
s=(out/'msgtrace_test.go').read_text()
s+='''
func TestMsgTraceResponseCleanupDispatchOrders(t *testing.T) {
 for _, early:=range []int{0,1,2} {
  for _, js:=range []bool{false,true} {
   t.Run(fmt.Sprintf("early=%d/js=%t",early,js),func(t *testing.T) {
    origin,exporter:=NewAccount("origin"),NewAccount("exporter")
    si:=&serviceImport{acc:origin,from:"_R_.orders",to:"trace"}
    exporter.exports.responses=map[string]*serviceImport{si.from:si}
    mt:=&msgTrace{kind:CLIENT,srv:&Server{},acc:origin,dest:si.from,event:&MsgTraceEvent{},si:[]*msgTraceServiceImport{{si,exporter}}}
    if js { mt.js=&MsgTraceJetStream{} }
    response:=func(hop string,hops int) {
     mt.handleRespServiceImport(&MsgTraceEvent{Hops:hops,Request:MsgTraceRequest{Header:map[string][]string{MsgTraceHop:{hop}}}})
    }
    for i:=1;i<=2;i++ {
     mt.setHopHeader(&client{},[]byte("request\\r\\n"))
     if i<=early { response(fmt.Sprint(i),0) }
     require_Equal(t,len(exporter.exports.responses),1)
    }
    // A malformed header must not count as another response.
    mt.handleRespServiceImport(&MsgTraceEvent{})
    if js {
     mt.sendEvent()
     require_Equal(t,len(exporter.exports.responses),1)
     require_Equal(t,mt.dispatchComplete,false)
    }
    mt.sendEvent()
    if early<2 { require_Equal(t,len(exporter.exports.responses),1) }
    for i:=early+1;i<=2;i++ { response(fmt.Sprint(i),0) }
    require_Equal(t,len(exporter.exports.responses),0)
    require_True(t,mt.rsi==nil && len(mt.si)==0)
    // Repeated late responses do not recreate or retain state.
    response("2",0)
    require_True(t,mt.rsi==nil && len(mt.si)==0)
   })
  }
 }
}

func TestMsgTraceResponseCleanupNestedDuplicate(t *testing.T) {
 origin,exporter:=NewAccount("origin"),NewAccount("exporter")
 si:=&serviceImport{acc:origin,from:"_R_.nested",to:"trace"}
 exporter.exports.responses=map[string]*serviceImport{si.from:si}
 mt:=&msgTrace{kind:CLIENT,srv:&Server{},acc:origin,dest:si.from,event:&MsgTraceEvent{},si:[]*msgTraceServiceImport{{si,exporter}}}
 mt.setHopHeader(&client{},[]byte("request\\r\\n"))
 response:=func(hop string,hops int) {
  mt.handleRespServiceImport(&MsgTraceEvent{Hops:hops,Request:MsgTraceRequest{Header:map[string][]string{MsgTraceHop:{hop}}}})
 }
 response("1.1",0)
 response("1.1",0)
 mt.sendEvent()
 require_Equal(t,len(exporter.exports.responses),1)
 response("1",2)
 response("1",2)
 require_Equal(t,len(exporter.exports.responses),1)
 response("1.2",0)
 require_Equal(t,len(exporter.exports.responses),0)
 require_True(t,mt.rsi==nil && len(mt.si)==0)
}

func TestMsgTraceResponseCleanupConcurrentFinish(t *testing.T) {
 for i:=0;i<100;i++ {
  origin,exporter:=NewAccount("origin"),NewAccount("exporter")
  si:=&serviceImport{acc:origin,from:"_R_.concurrent",to:"trace"}
  exporter.exports.responses=map[string]*serviceImport{si.from:si}
  mt:=&msgTrace{kind:CLIENT,srv:&Server{},acc:origin,dest:si.from,event:&MsgTraceEvent{},si:[]*msgTraceServiceImport{{si,exporter}}}
  mt.setHopHeader(&client{},[]byte("request\\r\\n"))
  start,done:=make(chan struct{}),make(chan struct{},2)
  go func() { <-start;mt.sendEvent();done<-struct{}{} }()
  go func() { <-start;mt.handleRespServiceImport(&MsgTraceEvent{Request:MsgTraceRequest{Header:map[string][]string{MsgTraceHop:{"1"}}}});done<-struct{}{} }()
  close(start);<-done;<-done
  require_Equal(t,len(exporter.exports.responses),0)
  require_True(t,mt.rsi==nil && len(mt.si)==0)
 }
}
'''
(out/'msgtrace_test.go').write_text(s);subprocess.run(['gofmt','-w',str(out/'msgtrace.go'),str(out/'msgtrace_test.go')],check=True)
config={'source':str(base),'workers':3,'cases':[]}
for target in ('fedora','leap','el10'):
 config['cases'].append({'target':target,'name':target+'-nats-trace-cleanup-fixed-171','race':True,'count':100,'writable_copy':True,'pattern':'^TestMsgTrace(ResponseCleanup.*|ServiceImportWithSuperCluster)$','sublist':str(base/'server/sublist.go'),'overlays':{str(out/f):'server/'+f for f in ('msgtrace.go','msgtrace_test.go')}})
(out/'fixed.json').write_text(json.dumps(config,indent=2)+'\n')
