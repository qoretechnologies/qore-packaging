# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-25/nats-server-2.15.0');out=Path('work/nats-negative-149');out.mkdir()
s=Path('work/nats-audit-148/jetstream_cluster_1_test.go').read_text();a=s.index('func TestJetStreamClusterCreateResponseAdvisoriesHaveSubject(');b=s.index('\nfunc ',a+1);p=s[a:b];needle='if subject == lookupSubject {\n\t\t\t\t\tlookupDone <- struct{}{}';assert needle in p
p=p.replace(needle,'if subject == lookupSubject && srv != c.servers[0] {\n\t\t\t\t\tlookupDone <- struct{}{}');s=s[:a]+p+s[b:];f=out/'jetstream_cluster_1_test.go';f.write_text(s);subprocess.run(['gofmt','-w',str(f)],check=True)
c={'source':str(base),'cases':[{'target':'fedora','name':'fedora-nats-negative-149','count':1,'race':True,'pattern':'^TestJetStreamClusterCreateResponseAdvisoriesHaveSubject$','sublist':str(base/'server/sublist.go'),'overlays':{str(f):'server/'+f.name}}]};p=out/'config.json';p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-negative-149-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
