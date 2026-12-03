# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import collections
import gzip
import hashlib
import json
import re
import subprocess
import xml.etree.ElementTree as ET

root = Path.cwd()
out = root / 'evidence/controls/node-native-rev5-final-20261008'
out.mkdir(exist_ok=True)
project = 'home:davidnichols:qore:testing'
package = 'nodejs24-libnode'
srcmd5 = '4deae1c099435cb9b5dfa52d0f8f45a2'
def get(path, name):
    data = subprocess.check_output(['osc', 'api', path])
    (out / name).write_bytes(data)
    return ET.fromstring(data)
listing = get(f'/source/{project}/{package}?rev=5', 'source-listing.xml')
assert listing.get('srcmd5') == srcmd5 and listing.get('rev') == '5'
manifest_dir = root / 'work/nodejs24-libnode-bundled-headers-20261008'
manifest = json.loads((manifest_dir / 'source-manifest.json').read_text())
expected = {name: hashlib.md5((manifest_dir / name).read_bytes()).hexdigest()
            for name in [*manifest['sources'], 'source-manifest.json']}
assert {e.get('name'): e.get('md5') for e in listing.findall('entry')} == expected
result = get(f'/build/{project}/_result?package={package}', 'results.xml')
reviews = json.loads((root / 'evidence/controls/node-candidate10-final-20261007/warning-review.json').read_text())['diagnostics']
exact = {r['diagnostic']: r for r in reviews}
failures = ['parallel/test-http2-invalid-last-stream-id', 'parallel/test-http2-premature-close',
            'parallel/test-net-socket-connect-without-cb', 'parallel/test-process-euid-egid',
            'parallel/test-tcp-wrap-listen', 'report/test-report-exclude-network']
architectures = {}
for arch, file in [('x86_64', 'x86_64-snapshot2.log'), ('aarch64', 'aarch64-final.log')]:
    rows = [r for r in result.findall('result') if r.get('repository') == 'openSUSE_Leap_16.0' and r.get('arch') == arch]
    assert len(rows) == 1 and rows[0].find('status').get('code') == 'failed'
    raw = (root / 'results/node-native-rev5-live-20261008' / file).read_bytes()
    assert f"arch '{arch}' srcmd5 '{srcmd5}'" in raw.decode()
    log = re.sub(r'^\[\s*\d+s\] ?', '', raw.decode(), flags=re.M)
    assert 'Bad exit status' in log and 'failed "build nodejs24-libnode.spec"' in log
    failed = re.findall(r'^not ok \d+ (\S+)', log, re.M)
    assert failed == failures, failed
    tests = re.findall(r'^(?:not )?ok (\d+) (.+)$', log, re.M)
    plans = re.findall(r'^1\.\.(\d+)$', log, re.M)
    assert len(plans) == 1
    planned = int(plans[0])
    assert planned == (5249 if arch == 'x86_64' else 5245)
    assert len(tests) == planned and [int(n) for n, _ in tests] == list(range(1, planned + 1))
    assert '[  PASSED  ] 192 tests.' in log
    diagnostics = collections.Counter(line for line in log.splitlines() if ': warning:' in line)
    comparison = [{'diagnostic': message, 'occurrences': count,
                   'same_diagnostic_as_qualified_x86': message in exact, 'reference': exact.get(message)}
                  for message, count in sorted(diagnostics.items())]
    (out / (arch + '.log.gz')).write_bytes(gzip.compress(raw, mtime=0))
    (out / (arch + '-warnings.json')).write_text(json.dumps(comparison, indent=2) + '\n')
    architectures[arch] = {'status': 'failed', 'native_tests_passed': 192,
                           'javascript_reported_results_including_skips': len(tests), 'failed_tests': failed,
                           'warning_occurrences': sum(diagnostics.values()), 'unique_warning_lines': len(diagnostics),
                           'exact_x86_review_matches': sum(r['same_diagnostic_as_qualified_x86'] for r in comparison),
                           'additional_warning_lines': [r['diagnostic'] for r in comparison if not r['same_diagnostic_as_qualified_x86']]}
    print(arch, 'six expected fixture failures;', len(diagnostics), 'unique compiler diagnostic lines')
(out / 'record.py').write_bytes(Path(__file__).read_bytes())
record = {'schema': 1, 'date': '2026-10-08', 'copyright': 'Copyright 2026 Qore Technologies, s.r.o.',
    'status': 'Both native revision-5 builds completed; six identical fixture failures are fixed locally. Updated native builds remain required.',
    'project': project, 'package': package, 'revision': 5, 'srcmd5': srcmd5,
    'source_commit': manifest['commit'], 'source_files_verified': len(expected), 'architectures': architectures,
    'fix_commits': {'fixture_prerequisites': 'f8f91371fb8b8b4f3fe77fee6a86e3eb5328d09f',
                   'two_arm_declaration_defects': 'f499f5358c3941a2c8abc40a181e5214bbb12782'},
    'limits': ['A diagnostic matching a qualified x86 line is a comparison result, not proof of every ARM code path.',
               'Remaining additional ARM diagnostics require source review and appropriate controls before publication.',
               'All failures are retained; no success is inferred for the corrected native packages until their new builds pass.'],
    'files_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}}
(root / 'evidence/node-native-rev5-final-20261008.json').write_text(json.dumps(record, indent=2) + '\n')
