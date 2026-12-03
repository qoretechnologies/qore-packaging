# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib
import json
import re
import subprocess

root = Path.cwd()
out = root / 'results/node-vm-notice-20261008'
out.mkdir()
source = root / 'results/leap-nodejs24-canonical-final-20261007/rpmbuild/BUILD/nodejs24-libnode-24.18.1-build/node-v24.18.1'
records = []
for count in (1, 10000):
    cmd = ['docker', 'run', '--rm', '--network', 'none', '--user', '1019:100',
           '-v', str(source) + ':/source:ro',
           '-v', str(root / 'work/node-vm-notice-control-20261008.js') + ':/control.js:ro',
           '-e', 'LD_LIBRARY_PATH=/source/out/Release',
           'sha256:471fb347e0308caa05f79e41ca4813767c6a7a687f03cc823a78b2a8e81a3414',
           '/source/out/Release/node', '--experimental-vm-modules', '/control.js', str(count)]
    result = subprocess.run(cmd, text=True, capture_output=True)
    (out / f'{count}.stdout').write_text(result.stdout)
    (out / f'{count}.stderr').write_text(result.stderr)
    result.check_returncode()
    data = json.loads(result.stdout)
    assert data == {'module_lifetimes': 2 * count, 'checks': 5 * count + 1, 'result': 'pass'}
    assert re.fullmatch(r'\(node:\d+\) ExperimentalWarning: VM Modules is an experimental feature and might change at any time\n\(Use `node --trace-warnings \.\.\.` to show where the warning was created\)\n', result.stderr), result.stderr
    records.append({'count': count, 'exit_code': result.returncode, 'command': cmd, 'results': data,
                    'warning_occurrences': 1})
(out / 'status.json').write_text(json.dumps(records, indent=2) + '\n')
print('Both VM-module controls pass; one exact experimental notice each, independent of module count.')
