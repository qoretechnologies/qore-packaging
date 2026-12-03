# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib
import io
import json
import shutil
import sys
import tarfile

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / 'tools'))
import packaging

checkout = ROOT / 'work/checkouts/module-xml-native-source-20261008'
previous = ROOT / 'work/xml-final-source-1'
manifest = json.loads((previous / 'source-manifest.json').read_text())
assert manifest['commit'] == 'd32601505b85b07823f98cc006fe438baa6dd3bc'
changed = ['CMakeLists.txt', 'Makefile.am', 'src/Makefile.am', 'src/MakeXmlOpts.cpp',
           'docs/release-notes.doxygen.tmpl', 'test/cmake/test_native_source_debug.py',
           'qore-xml-module.spec', 'rpm/README.rst', 'rpm/test-metadata.py']
deleted = {'src/MakeXmlOpts.qpp'}
prefix = manifest['name'] + '-' + manifest['version']
archive_name = prefix + '.tar.xz'
assert hashlib.sha256((previous / archive_name).read_bytes()).hexdigest() == manifest['sources'][archive_name]
output = ROOT / 'work/xml-native-source-candidate-20261008'
output.mkdir(exist_ok=False)
with tarfile.open(previous / archive_name) as source:
    with tarfile.open(output / archive_name, 'w:xz', format=tarfile.PAX_FORMAT) as target:
        for member in source.getmembers():
            relative = str(Path(member.name).relative_to(prefix))
            if relative in deleted or relative in changed:
                continue
            target.addfile(member, source.extractfile(member) if member.isfile() else None)
        for relative in sorted(changed):
            path = checkout / relative
            data = path.read_bytes()
            member = tarfile.TarInfo(prefix + '/' + relative)
            member.size = len(data)
            member.mtime = manifest['source_date_epoch']
            member.uid = member.gid = 0
            member.uname = member.gname = 'root'
            member.mode = 0o755 if path.stat().st_mode & 0o111 else 0o644
            target.addfile(member, io.BytesIO(data))
for name, expected in manifest['sources'].items():
    if name == archive_name:
        continue
    path = previous / name
    assert hashlib.sha256(path.read_bytes()).hexdigest() == expected
    shutil.copyfile(path, output / name)
recipe = (checkout / 'qore-xml-module.spec').read_text()
(output / manifest['spec']).write_text(recipe)
changes = packaging.obs_changelog(recipe)
if changes:
    (output / 'qore-xml-module.changes').write_text(changes)
manifest.update(candidate=True, qualification_only=True,
                source_overlay={name: hashlib.sha256((checkout / name).read_bytes()).hexdigest() for name in changed},
                source_removed=sorted(deleted))
manifest['sources'] = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(output.iterdir()) if p.is_file()}
packaging.validate_recipe_sources(recipe, manifest)
with tarfile.open(output / archive_name) as source:
    files = {m.name for m in source.getmembers()}
    assert prefix + '/src/MakeXmlOpts.qpp' not in files
    for name in changed:
        assert source.extractfile(prefix + '/' + name).read() == (checkout / name).read_bytes()
(output / 'source-manifest.json').write_text(json.dumps(manifest, indent=2) + '\n')
print(json.dumps({'source': str(output.relative_to(ROOT)), 'changed': len(changed), 'removed': sorted(deleted)}))
