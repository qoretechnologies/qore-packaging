# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import collections
import gzip
import hashlib
import json
import re
import shutil

root = Path.cwd()
out = root / 'evidence/controls/nats-candidate55-full-20261008'
out.mkdir(exist_ok=True)
manifest = json.loads((root / 'work/nats-server-candidate-55/source-manifest.json').read_text())
for name, digest in manifest['sources'].items():
    assert hashlib.sha256((root / 'work/nats-server-candidate-55' / name).read_bytes()).hexdigest() == digest
assert json.loads((root / 'results/nats-candidate55-build-status-20261008.json').read_text()) == dict.fromkeys(['fedora', 'leap', 'el10'], 0)
results = {}
skips = None
for target in ['fedora', 'leap', 'el10']:
    directory = root / f'results/{target}-nats-server-candidate-55'
    build = json.loads((directory / 'build.json').read_text())
    assert build['exit_code'] == 0 and build['source'] == manifest
    text = (directory / 'build.log').read_text()
    events = [json.loads(line) for line in text.splitlines() if line.startswith('{"Time"')]
    totals = collections.Counter(event['Action'] for event in events if event.get('Test') and event['Action'] in ['pass', 'fail', 'skip'])
    assert totals == {'pass': 10171, 'skip': 72}, totals
    top = [(e['Package'], e['Test'], e['Action']) for e in events if e.get('Test') and '/' not in e['Test'] and e['Action'] in ['pass', 'fail', 'skip']]
    assert len({(p, n) for p, n, _ in top}) == len(top)
    selected = sum(int(line.rsplit(' ', 1)[1]) for line in text.splitlines() if line.startswith('NATS test group:'))
    assert len(top) == selected, (len(top), selected)
    current_skips = sorted((e['Package'], e['Test']) for e in events if e.get('Test') and e['Action'] == 'skip')
    if skips is None:
        skips = current_skips
    assert current_skips == skips
    old_events = [json.loads(line) for line in (root / f'results/{target}-nats-server-candidate-53/build.log').read_text().splitlines() if line.startswith('{"Time"')]
    assert current_skips == sorted((e['Package'], e['Test']) for e in old_events if e.get('Test') and e['Action'] == 'skip')
    diagnostics = []
    for event in events:
        output = event.get('Output', '')
        if re.search(r'WARNING:|\bError:|\berror:|panic:|--- FAIL:', output):
            name = event.get('Test', '')
            if name == 'TestJetStreamClusterDoubleAckRedelivery':
                assert re.search(r'jetstream_cluster_4_test.go:1135: Error: [ABC]:\d+ nats: timeout\n$', output), output
                family = 'deliberate leader-change/restart acknowledgement timeout'
            else:
                assert name in [prefix + '/' + suffix for prefix in ['TestAuthorizationTimeoutConfigParsing', 'TestLeafnodeAuthorizationTimeoutConfigParsing'] for suffix in ['bare_values_could_be_parsed_as_integers', 'human_readable_minutes_quoted']], (name, output)
                assert 'WARNING:' in output and 'invalid use of field "timeout"' in output
                family = 'deliberately oversized authorization timeout'
            diagnostics.append({'test': name, 'family': family, 'output': output})
    non_events = '\n'.join(line for line in text.splitlines() if not line.startswith('{"Time"'))
    assert not re.search(r'warning:|error:|: W:|: E:|panic:|--- FAIL:', non_events, re.I)
    for name, digest in build['artifacts'].items():
        assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == digest, name
    results[target] = {'build_exit_code': 0, 'top_level_tests': len(top), 'top_level_and_subtest_counts': dict(totals),
                       'observed_diagnostics': diagnostics, 'artifacts': build['artifacts']}
    (out / (target + '-build.json')).write_text(json.dumps(build, indent=2) + '\n')
    (out / (target + '-build.log.gz')).write_bytes(gzip.compress(text.encode(), mtime=0))
    (out / (target + '-terminal-tests.json')).write_text(json.dumps(top, indent=2) + '\n')
    (out / (target + '-diagnostics.json')).write_text(json.dumps(diagnostics, indent=2) + '\n')
(out / 'upstream-skips.json').write_text(json.dumps(skips, indent=2) + '\n')
(out / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
source = root / 'work/nats-prepared-55/nats-server-2.15.0/server'
for name in ['jetstream_cluster_4_test.go', 'opts_test.go']:
    (out / (name + '.gz')).write_bytes(gzip.compress((source / name).read_bytes(), mtime=0))
shutil.copy2(Path(__file__), out / 'record.py')
record = {'schema': 1, 'date': '2026-10-08', 'copyright': 'Copyright 2026 Qore Technologies, s.r.o.',
          'status': 'All three full candidate55 RPM builds passed. Exact expected diagnostics and historical unresolved timeout disposition remain pending before dependency commit.',
          'results': results, 'upstream_skips': {'count': 72, 'unchanged_from_candidate53': True},
          'diagnostic_review': {
              'acknowledgement_timeout': 'The unchanged upstream test deliberately steps down stream leaders and restarts all servers under load. It logs failed 500 ms acknowledgement requests with t.Logf, retries as designed upstream, and fails any redelivery after a successful acknowledgement. The exact diagnostic occurs in all three successful full runs.',
              'authorization_timeout': 'The unchanged parser tests intentionally pass bare 1m (one million seconds) and quoted 10m5s30ms. parseConfigTolerantly logs returned configuration warnings, then the tests assert both parsed and running timeout values. All four exact warning sites pass on all three targets.',
              'proposal': 'Retain only these two exact diagnostic families without filtering, changing tests or increasing timeouts; approval pending.'},
          'historical_unresolved': [
              {'test': 'TestJetStreamAtomicBatchPublishCommitEob/Memory/Limits/R1', 'scope': 'Prior initial stream-creation timeout lacks a trace and remains unrooted. Extensive isolated and race controls plus current complete runs pass. Bounded API/assignment instrumentation is now present.', 'evidence': ['evidence/nats-candidate29-qualification-20261006.json', 'evidence/nats-create-diagnostics-20261008.json']},
              {'test': 'TestNoRaceJetStreamClusterMemoryStreamLastSequenceResetAfterRestart', 'scope': 'Candidate46 Leap failed during initial creation of 250 streams. The old failure has no API/assignment trace; current full runs and all instrumented controls pass. It is not claimed fixed.', 'evidence': ['evidence/nats-candidate46-final-20261008.json', 'evidence/nats-create-diagnostics-20261008.json']}],
          'proposal': 'Permit the exact two historical unreproduced failure records to remain documented while proceeding with the now-passing candidate and native/installed qualification. Preserve failure-context instrumentation and unchanged assertions/deadlines. Approval pending; this does not claim their root causes are established.',
          'remaining': ['Approval or resolution of the exact expected diagnostics and historical failures.', 'Commit/re-prepare canonical sources; native OBS, installed server/client/module and lifecycle/signing/publication qualification.'],
          'files_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir()) if p.is_file()}}
(root / 'evidence/nats-candidate55-full-20261008.json').write_text(json.dumps(record, indent=2) + '\n')
print('PASS: three complete builds; all selected tests terminal; 30,513 passing results, 216 unchanged skips; RPM hashes verified')
