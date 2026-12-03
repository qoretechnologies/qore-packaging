# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import difflib, hashlib, json, re, subprocess, sys, tarfile

base = Path('work/nats-prepared-24/nats-server-2.15.0')
combined = Path('work/nats-combined-142')
checks = {}
def verify(name, expected=0, marker=None):
    directory = Path('results') / name
    status = json.loads((directory / 'status.json').read_text())
    data = (directory / 'tests.log').read_text()
    assert status['exit_code'] == expected, name
    assert not re.search(r'DATA RACE|panic:|\[build failed\]', data), name
    if expected == 0:
        assert not re.search(r'(?im)warning|^FAIL|--- FAIL:|\[WRN\]|\[ERR\]', data), name
    if marker:
        assert marker in data, name
    checks[name] = {'exit_code': expected, 'expected_exit_code': expected,
                   'pass_results': len(re.findall(r'^\s*--- PASS:', data, re.M)),
                   'log_sha256': hashlib.sha256(data.encode()).hexdigest(),
                   'status_sha256': hashlib.sha256((directory / 'status.json').read_bytes()).hexdigest()}

for target in ['fedora', 'leap', 'el10']:
    for suffix in ['consumer-signals-131', 'interest-128', 'route-132', 'retained-133',
                   'retained-138', 'ocsp-134', 'gateway-141', 'combined-142-server', 'combined-142-test']:
        verify(f'{target}-nats-{suffix}')
verify('fedora-nats-negative-143-retained', 1, 'Error reading data: read tcp')
verify('fedora-nats-negative-143-queues', 1, 'want [my_queue my_queue_2 missing_queue], got map[my_queue:true my_queue_2:true]')
frozen = Path('work/nats-server-candidate-24')
old = json.loads((frozen / 'source-manifest.json').read_text())
for name, digest in old['sources'].items():
    assert hashlib.sha256((frozen / name).read_bytes()).hexdigest() == digest, name
    path = Path('dependencies') / name
    if path.exists():
        assert path.read_bytes() == (frozen / name).read_bytes(), name

groups = [
 ('consumer-signal-tests', 'Join stored sequence, independent consumer signals and request-route interest before immediate assertions.',
  ['server/jetstream_consumer_test.go', 'server/jetstream_cluster_3_test.go']),
 ('advisory-store-completion-tests', 'Join advisory subscriptions and replicated store application before comparing state.',
  ['server/jetstream_cluster_4_test.go', 'server/rpm_route_interest_test.go']),
 ('retained-observer-tests', 'Keep retained-message observation nonblocking, count duplicate payloads, and capture migration failures.',
  ['server/mqtt_test.go']),
 ('trace-gateway-completion-tests', 'Join both queue groups and both directions of gateway interest before tracing responses.',
  ['server/msgtrace_test.go']),
 ('ocsp-rejection-tests', 'Observe the exact server certificate rejection and cache state across TLS 1.3 completion ordering.',
  ['test/ocsp_peer_test.go']),
 ('failure-context-tests', 'Record API audit and benchmark resource context without changing assertions or timing bounds.',
  ['server/jetstream_cluster_1_test.go', 'server/norace_1_test.go']),
]
expected, names = {}, []
for name, description, files in groups:
    path = Path('dependencies') / ('nats-server-' + name + '.patch')
    assert not path.exists(), path
    patch = '# Copyright 2026 Qore Technologies, s.r.o.; Apache-2.0.\n# ' + description + '\n'
    for relative in files:
        content = (combined / relative).read_text()
        patch += ''.join(difflib.unified_diff((base / relative).read_text().splitlines(True),
                                             content.splitlines(True), fromfile='a/' + relative, tofile='b/' + relative))
        expected[relative] = hashlib.sha256(content.encode()).hexdigest()
    path.write_text(patch)
    names.append(path.name)
recipe_path = Path('dependencies/nats-server.spec')
recipe = recipe_path.read_text()
assert re.findall(r'^Patch(\d+):', recipe, re.M) == list(map(str, range(69)))
recipe = recipe.replace('BuildRequires: gcc\n', ''.join(f'Patch{i}: {name}\n' for i, name in enumerate(names, 69)) + 'BuildRequires: gcc\n', 1)
recipe = recipe.replace('%changelog\n', '%changelog\n* Tue Oct 06 2026 David Nichols <david@qore.org> - 2.15.0-1.qore\n- Join consumer, retained-message, gateway and TLS decision completion in tests.\n- Capture unresolved audit, migration and sparse-delivery failure context.\n\n', 1)
recipe_path.write_text(recipe)
registry_path = Path('dependencies/sources.json')
registry = json.loads(registry_path.read_text())
registry['nats-server']['extra_sources'].extend(names)
registry_path.write_text(json.dumps(registry, indent=2) + '\n')

out = Path('work/nats-server-candidate-25')
with Path('results/nats-candidate25-prepare.log').open('x') as log:
    subprocess.run([sys.executable, '-B', 'tools/prepare-dependency.py', '--candidate', '--name', 'nats-server',
                    '--cache', 'cache', '--output', str(out)], stdout=log, stderr=subprocess.STDOUT, check=True)
prepared = Path('work/nats-prepared-25')
prepared.mkdir()
with tarfile.open(out / 'nats-server-2.15.0.tar.gz') as archive:
    archive.extractall(prepared, filter='data')
tree = prepared / 'nats-server-2.15.0'
patches = re.findall(r'^Patch\d+:\s*(\S+)\s*$', recipe, re.M)
with Path('results/nats-candidate25-patches.log').open('x') as log:
    for name in patches:
        subprocess.run(['patch', '-p1', '--batch', '--fuzz=0', '-i', str((out / name).resolve())],
                       cwd=tree, stdout=log, stderr=subprocess.STDOUT, check=True)
with tarfile.open(out / 'nats-server-2.15.0-vendor.tar.xz') as archive:
    archive.extractall(tree, filter='data')
for path in tree.rglob('*.go'):
    if path.is_file():
        relative = str(path.relative_to(tree))
        wanted = expected.get(relative) or hashlib.sha256((base / relative).read_bytes()).hexdigest()
        assert hashlib.sha256(path.read_bytes()).hexdigest() == wanted, relative
for name in ['go.mod', 'go.sum']:
    assert (tree / name).read_bytes() == (base / name).read_bytes()
with Path('results/nats-candidate25-packaging-tests.log').open('x') as log:
    for directory, pattern in [('tests', 'test_dependencies.py'), ('dependencies', 'test_nats_server_tests.py')]:
        subprocess.run([sys.executable, '-B', '-W', 'error', '-m', 'unittest', 'discover', '-s', directory,
                        '-p', pattern, '-v'], stdout=log, stderr=subprocess.STDOUT, check=True)
record = {'schema': 1, 'copyright': 'Copyright 2026 Qore Technologies, s.r.o.', 'date': '2026-10-06',
          'status': 'Focused controls and combined race tests pass. Full diagnostic RPM matrix required; three candidate24 failure families remain unrooted. No upload or publication.',
          'patch_count': len(patches), 'new_patches': names, 'fuzz': 0,
          'source_manifest': json.loads((out / 'source-manifest.json').read_text()),
          'changed_files_sha256': expected, 'checks': checks,
          'source_comparison': 'Every prepared Go file matches combined142 or unchanged candidate24 byte for byte; go.mod/go.sum unchanged.',
          'remaining_unrooted': json.loads(Path('evidence/nats-candidate24-progress-20261006.json').read_text())['remaining_unrooted'],
          'negative_scope': '143 retained restores the blocking 16-event observer and fails at MQTT PING completion. 143 queues requires a nonexistent group and fails at the exact queue-set guard.'}
Path('evidence/nats-candidate25-qualification-20261006.json').write_text(json.dumps(record, indent=2) + '\n')
print('Prepared candidate25:', len(patches), 'patches;', len(checks), 'verified focused records', flush=True)
