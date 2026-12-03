# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
base=Path('work/nats-prepared-32/nats-server-2.15.0');out=Path('work/nats-trace-cleanup-171');out.mkdir()
s=(base/'server/msgtrace_test.go').read_text()
s+='''
// A remote hop can finish before the origin has enumerated all local imports.
// Reproduce the ordering directly rather than relying on network timing.
func TestMsgTraceResponseCleanupWaitsForDispatch(t *testing.T) {
 origin, exporter := NewAccount("origin"), NewAccount("exporter")
 si := &serviceImport{acc:origin,from:"_R_.early",to:"trace"}
 exporter.exports.responses=map[string]*serviceImport{si.from:si}
 mt := &msgTrace{kind:CLIENT,srv:&Server{},acc:origin,dest:si.from,event:&MsgTraceEvent{},si:[]*msgTraceServiceImport{{si,exporter}}}
 c:=&client{}
 mt.setHopHeader(c,[]byte("request\\r\\n"))
 mt.handleRespServiceImport(&MsgTraceEvent{Request:MsgTraceRequest{Header:map[string][]string{MsgTraceHop:{"1"}}}})
 require_Equal(t,len(exporter.exports.responses),1)
 require_True(t,mt.rsi!=nil)
 require_Equal(t,mt.rsi.received,1)
 c.pa.hdr=0
 mt.setHopHeader(c,[]byte("request\\r\\n"))
 require_Equal(t,mt.rsi.hops,2)
 mt.sendEvent()
 require_Equal(t,len(exporter.exports.responses),1)
 mt.handleRespServiceImport(&MsgTraceEvent{Request:MsgTraceRequest{Header:map[string][]string{MsgTraceHop:{"2"}}}})
 require_Equal(t,len(exporter.exports.responses),0)
 require_True(t,mt.rsi==nil && len(mt.si)==0)
}
'''
(out/'msgtrace_test.go').write_text(s);subprocess.run(['gofmt','-w',str(out/'msgtrace_test.go')],check=True)
c={'source':str(base),'workers':1,'cases':[{'target':'fedora','name':'fedora-nats-trace-cleanup-baseline-171','race':True,'count':1,'writable_copy':True,'pattern':'^TestMsgTraceResponseCleanupWaitsForDispatch$','sublist':str(base/'server/sublist.go'),'overlays':{str(out/'msgtrace_test.go'):'server/msgtrace_test.go'}}]}
(out/'baseline.json').write_text(json.dumps(c,indent=2)+'\n')
