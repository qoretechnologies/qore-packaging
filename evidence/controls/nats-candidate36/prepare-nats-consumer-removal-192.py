# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json
root=Path('work/nats-prepared-35/nats-server-2.15.0');out=Path('work/nats-consumer-removal-192');out.mkdir()
s=(root/'server/jetstream_api.go').read_text();a=s.index('func (s *Server) jsConsumerInfoRequest(');b=s.index('\nfunc ',a+1);body=s[a:b]
needle='\tmset, err := acc.lookupStream(streamName)';assert body.count(needle)==1
body=body.replace(needle,'\tif hook := qoreConsumerLookupHook.Load(); hook != nil { (*hook)(s, streamName, consumerName) }\n'+needle)
needle='\tconsumerName := consumerNameFromSubject(subject)';body=body.replace(needle,needle+'\n\tdefer func() { if hook := qoreConsumerDoneHook.Load(); hook != nil { (*hook)(s, streamName, consumerName) } }()')
s=s[:a]+'''// Diagnostic-only rendezvous points; these are not a proposed production patch.
var qoreConsumerLookupHook atomic.Pointer[func(*Server, string, string)]
var qoreConsumerDoneHook atomic.Pointer[func(*Server, string, string)]
var qoreConsumerErrorHook atomic.Pointer[func(*Server, string, string)]
var qoreStreamRemovedHook atomic.Pointer[func(*stream)]

'''+body+s[b:]
needle='func (s *Server) sendAPIErrResponse(ci *ClientInfo, acc *Account, subject, reply, request, response string) {'
s=s.replace(needle,needle+'\n\tif hook := qoreConsumerErrorHook.Load(); hook != nil { (*hook)(s, subject, response) }')
(out/'jetstream_api.go').write_text(s)
s=(root/'server/stream.go').read_text();a=s.index('func (mset *stream) stop(deleteFlag, advisory bool) error {');pos=s.index('\tjsa.mu.Unlock()',a)+len('\tjsa.mu.Unlock()');s=s[:pos]+'\n\tif hook := qoreStreamRemovedHook.Load(); hook != nil { (*hook)(mset) }\n'+s[pos:];(out/'stream.go').write_text(s)
test=r'''// Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: Apache-2.0
package server
import (
 "encoding/json"
 "fmt"
 "sync"
 "sync/atomic"
 "testing"
 "time"
 "github.com/nats-io/nats.go"
)
func TestJetStreamConsumerInfoRemovalWindowControl(t *testing.T) {
 c := createJetStreamClusterExplicit(t, "R5S", 5)
 defer c.shutdown()
 nc, js := jsClientConnect(t, c.randomServer());defer nc.Close()
 _,err:=js.AddStream(&nats.StreamConfig{Name:"TEST",Subjects:[]string{"foo"},Replicas:3});require_NoError(t,err)
 sub,err:=js.SubscribeSync("foo");require_NoError(t,err);defer sub.Unsubscribe()
 ci,err:=sub.ConsumerInfo();require_NoError(t,err)
 target:=c.serverByName(ci.Cluster.Leader);require_NotNil(t,target)
 acc,err:=target.lookupAccount(globalAccountName);require_NoError(t,err)
 stream,err:=acc.lookupStream("TEST");require_NoError(t,err)
 entered,removed,finished,resume:=make(chan struct{}),make(chan struct{}),make(chan struct{}),make(chan struct{})
 var enterOnce,removeOnce,finishOnce,resumeOnce sync.Once
 release:=func(){resumeOnce.Do(func(){close(resume)})};defer release()
 var staleErrors atomic.Int32
 lookup:=func(s *Server,streamName,consumerName string) {
  if s==target && streamName=="TEST" && consumerName==ci.Name {
   enterOnce.Do(func(){close(entered)});<-resume
  }
 }
 done:=func(s *Server,streamName,consumerName string) {
  if s==target && streamName=="TEST" && consumerName==ci.Name { finishOnce.Do(func(){close(finished)}) }
 }
 remove:=func(s *stream){if s==stream {removeOnce.Do(func(){close(removed)})}}
 response:=func(s *Server,subject,body string) {
  if s==target && subject==fmt.Sprintf(JSApiConsumerInfoT,"TEST",ci.Name) {
   var r JSApiConsumerInfoResponse
   if json.Unmarshal([]byte(body),&r)==nil && r.Error!=nil && r.Error.ErrCode==uint16(JSStreamNotFoundErr) { staleErrors.Add(1) }
  }
 }
 qoreConsumerLookupHook.Store(&lookup);qoreConsumerDoneHook.Store(&done);qoreConsumerErrorHook.Store(&response);qoreStreamRemovedHook.Store(&remove)
 defer func(){qoreConsumerLookupHook.Store(nil);qoreConsumerDoneHook.Store(nil);qoreConsumerErrorHook.Store(nil);qoreStreamRemovedHook.Store(nil)}()
 event:=func(ch <-chan struct{},name string){t.Helper();timer:=time.NewTimer(5*time.Second);defer timer.Stop();select {case <-ch:case <-timer.C:t.Fatal("no event:",name)}}
 queried:=make(chan error,1)
 go func(){_,e:=js.ConsumerInfo("TEST",ci.Name,nats.MaxWait(5*time.Second));queried<-e}()
 event(entered,"consumer leader captured")
 request,err:=json.Marshal(JSApiStreamRemovePeerRequest{Peer:target.Name()});require_NoError(t,err)
 msg,err:=nc.Request(fmt.Sprintf(JSApiStreamRemovePeerT,"TEST"),request,time.Second);require_NoError(t,err)
 var reply JSApiStreamRemovePeerResponse;require_NoError(t,json.Unmarshal(msg.Data,&reply));require_True(t,reply.Success)
 event(removed,"local stream removed")
 _,err=acc.lookupStream("TEST");require_Error(t,err,NewJSStreamNotFoundError())
 release();event(finished,"old consumer info completed")
 require_Equal(t,staleErrors.Load(),int32(1))
 t.Log("CONTROL: old consumer leader returns stream-not-found after live peer removal")
 select {case <-queried:case <-time.After(5*time.Second):t.Fatal("query did not terminate")}
}
'''.replace('stream,err:=acc.lookupStream','mset,err:=acc.lookupStream').replace('if s==stream {','if s==mset {')
(out/'consumer_removal_control_test.go').write_text(test)
config={'source':str(root),'workers':1,'cases':[{'target':'leap','name':'leap-nats-consumer-removal-192','count':1,'race':True,'gomaxprocs':2,'writable_copy':True,'pattern':'^TestJetStreamConsumerInfoRemovalWindowControl$','sublist':str(root/'server/sublist.go'),'overlays':{str(out/n):'server/'+n for n in ('jetstream_api.go','stream.go','consumer_removal_control_test.go')}}]}
(out/'config.json').write_text(json.dumps(config,indent=2)+'\n')
