# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import difflib,json
base=Path('work/nats-prepared-37/nats-server-2.15.0/server')
files={'jetstream_api.go':Path('work/nats-deleted-info-214/jetstream_api.go'),
       'jetstream_cluster_1_test.go':Path('work/nats-deleted-info-214/jetstream_cluster_1_test.go'),
       'jetstream_cluster_2_test.go':Path('work/nats-workqueue-completion-213/jetstream_cluster_2_test.go')}
patch=Path('dependencies/nats-server-consumer-info-lifetime.patch')
s='# Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.\n# Revalidate startup info assignments after releasing the cluster lock.\n'
for name,new in files.items():
 s+=''.join(difflib.unified_diff((base/name).read_text().splitlines(True),new.read_text().splitlines(True),fromfile='a/server/'+name,tofile='b/server/'+name))
patch.write_text(s)
p=Path('dependencies/nats-server.spec');s=p.read_text();line='Patch92: nats-server-reverse-subject-bounds.patch\n';assert s.count(line)==1 and patch.name not in s;s=s.replace(line,line+'Patch93: '+patch.name+'\n');p.write_text(s)
p=Path('dependencies/sources.json');d=json.loads(p.read_text());n=d['nats-server'];key=next(k for k,v in n.items() if isinstance(v,list) and 'nats-server-reverse-subject-bounds.patch' in v);n[key].append(patch.name);p.write_text(json.dumps(d,indent=2)+'\n')
p=Path('dependencies/nats-server.rst');s=p.read_text().replace('with 93 patches','with 94 patches');a=s.index('The workqueue consumer-recreation failure');b=s.index('\nConsumer shutdown',a)
s=s[:a]+'''A second consumer-info race affects startup fallback responses: an assignment
can be removed or replaced while the handler examines its Raft group. The
fallback now validates the captured assignment against current metadata and
serializes its response under the cluster read lock. A forced deletion
interleaving fails against the original code on all three distributions.
The permanent regression covers live, missing, replaced and deleted assignments;
the workqueue fixture checks every delete, fresh creation timestamps and actual
unacknowledged delivery before removing each consumer.

The complete candidate 38 matrix is still required. Its consumer-recreation
change fixes a reproduced stale-response defect; the original request timeout
has not yet been tied to that interleaving. Earlier atomic-batch setup and
sparse-consumer performance failures remain separate release gates. Broker
installation, C-client builds and Qore module qualification require a successful
complete matrix. OBS publication remains disabled.
''' +s[b:];p.write_text(s)
print('Prepared patch 93 and candidate 38 metadata; qualification pending.')
