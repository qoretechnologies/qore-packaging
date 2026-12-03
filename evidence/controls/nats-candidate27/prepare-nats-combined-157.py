# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,os,subprocess,sys
base=Path('work/nats-prepared-26/nats-server-2.15.0');out=Path('work/nats-combined-157');out.mkdir()
for directory,files in [('work/nats-state-batch-153',['jetstream_cluster_1_test.go','jetstream_batching_test.go']),('work/nats-stall-155',['client_test.go','norace_2_test.go'])]:
 for name in files:(out/name).write_bytes((Path(directory)/name).read_bytes())
p=out/'jetstream_batching_test.go';s=p.read_text();d=Path('work/nats-create-151/jetstream_batching_test.go').read_text();name='func TestJetStreamAtomicBatchPublishCommitEob(';a=s.index(name);b=s.index('\nfunc ',a+1);x=d.index(name);y=d.index('\nfunc ',x+1);s=s[:a]+d[x:y]+s[b:];s+='\n'+d[d.index('// Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.\ntype rpmCreationLogger'):];p.write_text(s)
subprocess.run(['gofmt','-w',*[str(p) for p in out.glob('*.go')]],check=True)
c={'source':str(base),'workers':3,'cases':[]}
for target in ['fedora','leap','el10']:
 c['cases'].append({'target':target,'name':target+'-nats-combined-157','count':30,'race':False,'pattern':'^Test(JetStreamClusterConsumerState|JetStreamAtomicBatchPublishCleanup|JetStreamAtomicBatchPublishCommitEob|ClientProducerStallBudgets|NoRaceProducerStallLimits)$','sublist':str(base/'server/sublist.go'),'overlays':{str(p):'server/'+p.name for p in out.glob('*.go')}})
p=out/'config.json';p.write_text(json.dumps(c,indent=2)+'\n')
with Path('results/nats-combined-157-driver.log').open('x') as log:
 actions=[(os.POSIX_SPAWN_OPEN,0,os.devnull,os.O_RDONLY,0),(os.POSIX_SPAWN_DUP2,log.fileno(),1),(os.POSIX_SPAWN_DUP2,log.fileno(),2),(os.POSIX_SPAWN_CLOSE,log.fileno())]
 print(os.posix_spawn(sys.executable,[sys.executable,'-B','work/run-nats-focused-38.py',str(p)],os.environ.copy(),file_actions=actions,setsid=True))
