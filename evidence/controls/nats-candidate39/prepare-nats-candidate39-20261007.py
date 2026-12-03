# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import difflib,json
for target in ('fedora','leap','el10'):
 for name in ('fixed','integration'):
  assert json.loads(Path(f'results/{target}-nats-compression-accounting-215-{name}-formatted/status.json').read_text())['exit_code']==0
base=Path('work/nats-prepared-38/nats-server-2.15.0/server/routes_test.go')
new=Path('work/nats-compression-accounting-215/routes_test.go')
patch=Path('dependencies/nats-server-compression-test-accounting.patch')
patch.write_text('# Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.\n# Serialize test byte-count snapshots with delivery and its accounting update.\n'+''.join(difflib.unified_diff(base.read_text().splitlines(True),new.read_text().splitlines(True),fromfile='a/server/routes_test.go',tofile='b/server/routes_test.go')))
p=Path('dependencies/nats-server.spec');s=p.read_text();line='Patch93: nats-server-consumer-info-lifetime.patch\n';assert s.count(line)==1 and patch.name not in s;s=s.replace(line,line+'Patch94: '+patch.name+'\n');p.write_text(s)
p=Path('dependencies/sources.json');d=json.loads(p.read_text());d['nats-server']['extra_sources'].append(patch.name);p.write_text(json.dumps(d,indent=2)+'\n')
p=Path('dependencies/nats-server.rst');s=p.read_text().replace('with 94 patches','with 95 patches');a=s.index('The complete candidate 38 matrix is still required.');b=s.index('\nConsumer shutdown',a)
s=s[:a]+'''Candidate 38 passed on Fedora and Leap (10,110 cases each), but AlmaLinux
exposed a race in the compression test's byte counter. A peer can receive the
payload before ``Conn.Write`` returns and updates the counter. The test helper
now holds the same mutex across the write and accounting update, so snapshots
cannot observe that intermediate state. A channel-controlled regression fails
on the original helper and passes on all three distributions, including partial
writes, failed writes and empty payloads. No runtime server code is changed by
this fix.

Candidate 39 requires the complete RPM matrix. The consumer-recreation change
fixes a reproduced stale-response defect; the original request timeout has not
yet been tied to that interleaving. Earlier atomic-batch setup and sparse-consumer
performance failures remain separate release gates. Broker installation,
C-client builds and Qore module qualification require a successful complete
matrix. OBS publication remains disabled.
''' +s[b:];p.write_text(s)
print('Prepared patch 94 and candidate 39 metadata.')
