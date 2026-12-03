# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import gzip
import hashlib
import json
import re
import shutil
import subprocess

root = Path.cwd()
run = root / 'results/node-obs-full-check-20261008'
out = root / 'evidence/controls/node-obs-full-check-20261008'
out.mkdir(exist_ok=True)
assert not any(out.iterdir())
status = json.loads((run / 'status.json').read_text())
log = (run / 'check.log').read_text()
assert status['exit_code'] == 0
assert status['built_library_sha256_before'] == status['built_library_sha256_after']
recipe = subprocess.check_output(['git', 'show', 'f8f9137:dependencies/nodejs24-libnode.spec'])
assert hashlib.sha256(recipe).hexdigest() == status['recipe_sha256']
rows = re.findall(r'^ok (\d+) (.*)$', log, re.M)
assert [int(number) for number, _ in rows] == list(range(1, 5250))
assert not re.search(r'^not ok ', log, re.M) and log.rstrip().endswith('All tests passed.')
assert '[  PASSED  ] 192 tests.' in log
assert len(re.findall(r'^PASS: test/mjsunit/wasm/deopt/', log, re.M)) == 31
deprecations = json.loads((root / 'evidence/node-bundled-headers-20261008.json').read_text())['validation']['reviewed_deprecations']
assert sorted(line for line in log.splitlines() if ': warning:' in line) == sorted(deprecations)
vm_notice = 'ExperimentalWarning: VM Modules is an experimental feature and might change at any time'
assert log.count(vm_notice) == 1
for p in run.iterdir():
    if p.suffix == '.log':
        (out / (p.name + '.gz')).write_bytes(gzip.compress(p.read_bytes(), mtime=0))
    elif p.is_file():
        shutil.copy2(p, out / p.name)
(out / 'nodejs24-libnode.spec').write_bytes(recipe)
for name in ['check-node-obs-full-20261008.py', 'record-node-obs-full-check-20261008.py']:
    shutil.copy2(root / 'work' / name, out / name)
record = {'schema': 1, 'date': '2026-10-08', 'copyright': 'Copyright 2026 Qore Technologies, s.r.o.',
    'status': 'Complete fixture-corrected local Node check passes; exact VM API notice approval and native package qualification remain open.',
    'recipe_commit': 'f8f91371fb8b8b4f3fe77fee6a86e3eb5328d09f',
    'native_tests': 192, 'wasm_deoptimization_scripts': 31,
    'javascript_reported_results': len(rows),
    'upstream_skips': [name for _, name in rows if '# skip' in name.lower()],
    'upstream_todos': [name for _, name in rows if '# todo' in name.lower()],
    'failed_results': 0, 'shared_library_unchanged': status['built_library_sha256_after'],
    'already_approved_diagnostics': {'evidence': 'evidence/node-api-deprecations-20261003.json', 'messages': deprecations},
    'pending_diagnostic': 'evidence/node-vm-notice-20261008.json',
    'limits': ['Reuses the canonical x86_64 build tree; native OBS results and installed packages still require qualification.',
               'The ARM source fixes in f499f53 are separately qualified and were not included in this preceding x86_64 check recipe.',
               'The upstream runner reports skipped and TODO cases as ok; their exact names are preserved and are not claimed as executed passing tests.',
               'The complete log exposes a VM Modules notice omitted from earlier diagnostic summaries. It remains visible and awaits a narrow user exception.'],
    'files_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}}
(root / 'evidence/node-obs-full-check-20261008.json').write_text(json.dumps(record, indent=2) + '\n')

control = root / 'results/node-vm-notice-20261008'
dest = root / 'evidence/controls/node-vm-notice-20261008'
dest.mkdir()
states = json.loads((control / 'status.json').read_text())
assert [s['results']['checks'] for s in states] == [6, 50001]
assert all(s['exit_code'] == 0 and s['warning_occurrences'] == 1 for s in states)
for p in control.iterdir():
    shutil.copy2(p, dest / p.name)
for name in ['node-vm-notice-control-20261008.js', 'check-node-vm-notice-20261008.py']:
    shutil.copy2(root / 'work' / name, dest / name)
source = root / 'results/leap-nodejs24-canonical-final-20261007/rpmbuild/BUILD/nodejs24-libnode-24.18.1-build/node-v24.18.1'
paths = ['test/cctest/test_environment.cc', 'lib/internal/vm/module.js']
snippets = {}
for path in paths:
    text = (source / path).read_text().splitlines()
    hits = [n for n, line in enumerate(text) if 'experimental_vm_modules = true' in line or "emitExperimentalWarning('VM Modules')" in line]
    snippets[path] = {'sha256': hashlib.sha256((source / path).read_bytes()).hexdigest(),
                      'excerpts': [{'line': n + 1, 'text': '\n'.join(text[max(0, n-4):n+5])} for n in hits]}
(dest / 'source-review.json').write_text(json.dumps(snippets, indent=2) + '\n')
notice = {'schema': 1, 'date': '2026-10-08', 'copyright': 'Copyright 2026 Qore Technologies, s.r.o.',
    'status': 'Standalone qualified control; user exception requested before accepting the retained notice.',
    'diagnostic': vm_notice,
    'root_cause': 'The upstream native EnvironmentTest explicitly enables experimental VM modules. Constructing a VM Module deliberately invokes the experimental API notice in lib/internal/vm/module.js.',
    'coverage': {'normal_module_lifetimes': [2, 20000], 'assertions': [6, 50001], 'warning_count_each': 1,
                 'checks': 'Reject invalid syntax, link imports, validate link/evaluation states and verify exported values. The same notice occurs independently of Qore and does not grow with module count.'},
    'proposal': 'Retain only the exact VM Modules experimental API notice as an expected Node qualification diagnostic. Keep the API, flags, logging and tests unchanged; no suppression.',
    'approval': {'status': 'pending', 'source': 'User-supplied AGENTS.md requires tests to pass without warnings or errors.'},
    'limits': ['This is a JavaScript functional/diagnostic control; no new C++ code or memory-allocation exception is proposed.',
               'The earlier stripTypeScriptTypes notice approval names a different API and is not treated as authorization for this scope.',
               'Native ARM and full final build-diagnostic qualification remain required.'],
    'files_sha256': {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(dest.iterdir())}}
(root / 'evidence/node-vm-notice-20261008.json').write_text(json.dumps(notice, indent=2) + '\n')
print('Recorded complete local check and exact standalone VM-notice proposal; native gates remain open.')
