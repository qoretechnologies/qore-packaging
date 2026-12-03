# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-26/nats-server-2.15.0');fixed=Path('work/nats-stall-155');out=Path('work/nats-stall-negative-156');out.mkdir()
c={'source':str(base),'workers':3,'cases':[]}
s=(base/'server/client.go').read_text();a=s.index('func (c *client) stalledWait(');b=s.index('\n// Used to treat',a);part=s[a:b]
mutations={'minimum':part.replace('ttl := stallClientMinDuration','ttl := stallClientMinDuration + time.Nanosecond'), 'budget':part.replace('ttl = stallTotalAllowed - producer.in.tst','ttl = stallClientMaxDuration'), 'release':part.replace('case <-stall:', 'case <-stall:\n        <-delay.C')}
patterns={'minimum':'minimum','budget':'remaining-budget','release':'released-before-deadline'}
for name,modified in mutations.items():
 p=out/(name+'-client.go');p.write_text(s[:a]+modified+s[b:]);subprocess.run(['gofmt','-w',str(p)],check=True)
 c['cases'].append({'target':'el10','name':'el10-nats-stall-negative-156-'+name,'count':1,'race':True,'pattern':'^TestClientProducerStallBudgets$/^'+patterns[name]+'$','sublist':str(base/'server/sublist.go'),'overlays':{str(fixed/'client_test.go'):'server/client_test.go',str(p):'server/client.go'}})
# Keep the original integration assertion and inject unrelated response latency.
# A callback is a legitimate part of the measured round trip, outside stalledWait.
s=(base/'server/norace_2_test.go').read_text();a=s.index('func TestNoRaceProducerStallLimits(');b=s.index('\nfunc ',a+1);part=s[a:b];needle='natsSub(t, ncSlow, "foo", func(m *nats.Msg) { m.Respond([]byte("42")) })';assert needle in part
part=part.replace(needle,'natsSub(t, ncSlow, "foo", func(m *nats.Msg) { <-time.After(20*time.Millisecond); m.Respond([]byte("42")) })');p=out/'latency-norace_2_test.go';p.write_text(s[:a]+part+s[b:]);subprocess.run(['gofmt','-w',str(p)],check=True)
for target in ['fedora','leap','el10']:
 c['cases'].append({'target':target,'name':target+'-nats-stall-negative-156-roundtrip','count':1,'race':False,'pattern':'^TestNoRaceProducerStallLimits$','sublist':str(base/'server/sublist.go'),'overlays':{str(p):'server/norace_2_test.go'}})
p=out/'config.json';p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-stall-negative-156-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
