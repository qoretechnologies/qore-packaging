# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import difflib,json,shutil
root=Path.cwd();retired=['nats-server-stream-pending-reply.patch','nats-server-consumer-pending-reply.patch'];stash=Path('work/nats-reply-ownership-225/withdrawn');stash.mkdir()
# Restore original distributed reply/advisory ownership. The prior synthetic
# controls installed an already-answered assignment with a private new inbox,
# bypassing the real assignment lifecycle and cannot justify these changes.
for name in retired:shutil.move(str(Path('dependencies')/name),stash/name)
p=Path('dependencies/nats-server.spec');s=p.read_text()
for i,name in enumerate(retired,97):
 line=f'Patch{i}: {name}\n';assert s.count(line)==1;s=s.replace(line,'')
s=s.replace('Patch99: nats-server-ghost-replay-lifetime-tests.patch','Patch97: nats-server-ghost-replay-lifetime-tests.patch\nPatch98: nats-server-ocsp-delegate-rejection-tests.patch')
s=s.replace('- Preserve pending consumer replies across follower transitions.\n','').replace('- Preserve pending stream replies across follower transitions; test real elections.\n','')
s=s.replace('- Join ghost-replay fixture workers and observe real metadata restart readiness.','- Join ghost-replay fixture workers and observe real metadata restart readiness.\n- Verify delegated OCSP rejection independently of TLS alert/write ordering.')
p.write_text(s)
p=Path('dependencies/sources.json');d=json.loads(p.read_text());extra=d['nats-server']['extra_sources'];assert all(n in extra for n in retired);extra[:]=[n for n in extra if n not in retired];extra.append('nats-server-ocsp-delegate-rejection-tests.patch');p.write_text(json.dumps(d,indent=2)+'\n')
# Rebase the unchanged ghost-fixture test addition onto the source preceding
# the withdrawn synthetic reply tests. No test body or lifecycle fix changes.
prior=Path('work/nats-prepared-40/nats-server-2.15.0/server');fixed=Path('work/nats-ghost-health-223');patch='# Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.\n# Cancel and join replay workers, and observe real metadata readiness after restart.\n'
for name in ['jetstream_helpers_test.go','norace_1_test.go','jetstream_cluster_4_test.go']:
 before=(prior/name).read_text();after=(fixed/name).read_text()
 if name=='jetstream_cluster_4_test.go':
  assert after.startswith(before);delta=after[len(before):];begin=before.index('\n// A follower transition is not a response.');before=before[:begin];after=before+delta
 patch+=''.join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile='a/server/'+name,tofile='b/server/'+name))
Path('dependencies/nats-server-ghost-replay-lifetime-tests.patch').write_text(patch)
p=Path('dependencies/nats-server.rst');s=p.read_text().replace('with 100 patches','with 99 patches');a=s.index('Candidate 41 also preserves pending consumer responses');s=s[:a]+'''Candidate 41 exposed regressions in the proposed stream/consumer reply patches:
new leaders could repeat already-completed create actions, including sourcing
consumer resets and duplicate advisories. Controlled comparisons restore the
original callback ownership. The synthetic pending-reply tests had installed
private assignments outside the real replicated lifecycle and do not establish
a production defect. Both proposals are withdrawn from candidate 42.

Candidate 42 retains the qualified ghost-fixture teardown/readiness corrections
and observes the exact invalid-delegate and connection-rejection decisions in
the OCSP fixture. Forty race repetitions plus all 126 OCSP results pass per
distribution; disabling OCSP makes the negative control fail on all three.
A separate rollup test failure remains under investigation before full
qualification. Historical workqueue, atomic-batch and performance gates remain
open until their real request paths are established.
''';p.write_text(s)
print('Prepared 99-patch candidate42 recipe; full qualification not started.')
