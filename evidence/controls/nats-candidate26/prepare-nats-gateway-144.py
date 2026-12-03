# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-25/nats-server-2.15.0');out=Path('work/nats-gateway-144');out.mkdir()
s=(base/'server/gateway_test.go').read_text();a=s.index('func TestGatewayAuth(');b=s.index('\nfunc ',a+1)
s=s[:a]+'''func TestGatewayAuth(t *testing.T) {
    for _, test := range []struct {
        name, username, password string
        accepted bool
    }{
        {"accepted", "me", "pwd", true},
        {"wrong_password", "me", "wrong", false},
        {"wrong_username", "wrong", "pwd", false},
    } {
        t.Run(test.name, func(t *testing.T) {
            // Each authentication case owns fresh listeners. RunServer writes
            // allocated ports back to Options; stopped ports are not reserved.
            o2 := testDefaultOptionsForGateway("B")
            o2.Gateway.Username = test.username
            o2.Gateway.Password = test.password
            s2 := runGatewayServer(o2)
            defer s2.Shutdown()
            o1 := testGatewayOptionsFromToWithURLs(t, "A", "B", []string{fmt.Sprintf("nats://me:pwd@127.0.0.1:%d", s2.GatewayAddr().Port)})
            s1 := runGatewayServer(o1)
            defer s1.Shutdown()
            if test.accepted {
                waitForOutboundGateways(t, s1, 1, time.Second)
                waitForInboundGateways(t, s2, 1, time.Second)
            } else {
                waitForGatewayFailedConnect(t, s1, "B", true, 2*time.Second)
            }
        })
    }
}
''' +s[b:]
a=s.index('func TestGatewayDontSendSubInterest(');b=s.index('\nfunc ',a+1);part=s[a:b];needle='\ts1.Shutdown()\n\ts1 = runGatewayServer(o1)';assert needle in part
part=part.replace(needle,'''    s1.Shutdown()
    // Gateway identity must survive this restart, but no route or client
    // reconnect uses their old ephemeral ports. Allocate new listeners.
    o1.Port = RANDOM_PORT
    o1.Cluster.Port = RANDOM_PORT
    s1 = runGatewayServer(o1)''');s=s[:a]+part+s[b:];(out/'gateway_test.go').write_text(s)
p=base/'server/jetstream_cluster_1_test.go';s=p.read_text();a=s.index('func testJetStreamClusterConsumerAckOutOfBounds(');b=s.index('\nfunc ',a+1);part=s[a:b];needle='\tmsgs, err := sub.Fetch(1)';assert part.count(needle)==1
part=part.replace(needle,'''    leader := c.consumerLeader(globalAccountName, "TEST", "C")
    require_NotNil(t, leader)
    awaitConsumerRouteInterest(t, c, nc, leader)

''' +needle,1);part=part.replace('\tmsgs[0].AckSync()','\trequire_NoError(t, msgs[0].AckSync())',1);s=s[:a]+part+s[b:];(out/'jetstream_cluster_1_test.go').write_text(s)
subprocess.run(['gofmt','-w',str(out/'gateway_test.go'),str(out/'jetstream_cluster_1_test.go')],check=True)
c={'source':str(base),'cases':[]}
for target in ('fedora','leap','el10'):
 c['cases'].append({'target':target,'name':f'{target}-nats-gateway-144','count':100,'race':True,'pattern':'^Test(Gateway(Auth|DontSendSubInterest)|JetStreamClusterConsumerAck(V2)?OutOfBounds)$','sublist':str(base/'server/sublist.go'),'overlays':{str(p):'server/'+p.name for p in out.glob('*.go')}})
p=Path('work/nats-gateway-144.json');p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-gateway-144-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
