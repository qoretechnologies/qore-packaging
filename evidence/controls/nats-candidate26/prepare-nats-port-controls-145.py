# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-25/nats-server-2.15.0');out=Path('work/nats-port-controls-145');out.mkdir()
for kind,path in [('original',base/'server/gateway_test.go'),('fixed',Path('work/nats-gateway-144/gateway_test.go'))]:
 s=path.read_text();a=s.index('func TestGatewayAuth(');b=s.index('\nfunc ',a+1);part=s[a:b]
 if kind=='original':
  needle='\ts2.Shutdown()\n\ts1.Shutdown()';assert needle in part
  part=part.replace(needle,needle+'''
    // Model an unrelated allocation of a listener port after shutdown.
    held, err := net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", o2.Gateway.Port))
    require_NoError(t, err)
    defer held.Close()
''',1)
 else:
  part=part.replace('func TestGatewayAuth(t *testing.T) {','''func TestGatewayAuth(t *testing.T) {
    var held net.Listener
    defer func() { if held != nil { held.Close() } }()
''',1)
  needle='\t\t\tdefer s2.Shutdown()';assert needle in part
  part=part.replace(needle,needle+'''
            if test.accepted {
                t.Cleanup(func() {
                    var err error
                    held, err = net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", o2.Gateway.Port))
                    require_NoError(t, err)
                })
            }
''',1)
 s=s[:a]+part+s[b:];a=s.index('func TestGatewayDontSendSubInterest(');b=s.index('\nfunc ',a+1);part=s[a:b];needle='\ts1.Shutdown()';assert part.count(needle)==1
 part=part.replace(needle,needle+'''
    held, err := net.Listen("tcp", fmt.Sprintf("127.0.0.1:%d", o1.Cluster.Port))
    require_NoError(t, err)
    defer held.Close()
''');s=s[:a]+part+s[b:];p=out/(kind+'-gateway_test.go');p.write_text(s);subprocess.run(['gofmt','-w',str(p)],check=True)
c={'source':str(base),'cases':[]}
for target in ('fedora','leap','el10'):
 for name,pattern in [('auth','^TestGatewayAuth$'),('route','^TestGatewayDontSendSubInterest$')]:
  c['cases'].append({'target':target,'name':f'{target}-nats-port-original-145-{name}','count':1,'race':True,'pattern':pattern,'sublist':str(base/'server/sublist.go'),'overlays':{str(out/'original-gateway_test.go'):'server/gateway_test.go'}})
 c['cases'].append({'target':target,'name':f'{target}-nats-port-fixed-145','count':20,'race':True,'pattern':'^TestGateway(Auth|DontSendSubInterest)$','sublist':str(base/'server/sublist.go'),'overlays':{str(out/'fixed-gateway_test.go'):'server/gateway_test.go'}})
 c['cases'].append({'target':target,'name':f'{target}-nats-ack-original-145','count':50,'race':True,'pattern':'^TestJetStreamClusterConsumerAck(V2)?OutOfBounds$','sublist':str(base/'server/sublist.go')})
p=out/'config.json';p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-port-controls-145-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
