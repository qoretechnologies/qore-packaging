# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json,os,re,shutil,subprocess,tarfile
bundle=Path('work/nats-server-candidate-38').resolve();out=Path('work/nats-prepared-38');out.mkdir();manifest=json.loads((bundle/'source-manifest.json').read_text())
for name,digest in manifest['sources'].items():assert hashlib.sha256((bundle/name).read_bytes()).hexdigest()==digest,name
with tarfile.open(bundle/'nats-server-2.15.0.tar.gz') as archive:archive.extractall(out,filter='data')
source=out/'nats-server-2.15.0';patches=re.findall(r'^Patch[0-9]+:\s+(\S+)',(bundle/'nats-server.spec').read_text(),re.M);assert len(patches)==94
with Path('results/nats-candidate38-patches.log').open('x') as log:
 for patch in patches:subprocess.run(['patch','--fuzz=0','-p1','-i',str(bundle/patch)],cwd=source,stdout=log,stderr=subprocess.STDOUT,check=True)
prior=Path('work/nats-prepared-37/nats-server-2.15.0');old={p.relative_to(prior):hashlib.sha256(p.read_bytes()).hexdigest() for p in prior.rglob('*.go') if 'vendor' not in p.relative_to(prior).parts};new={p.relative_to(source):hashlib.sha256(p.read_bytes()).hexdigest() for p in source.rglob('*.go') if 'vendor' not in p.relative_to(source).parts};assert new.keys()==old.keys();changed=[str(p) for p in new if old[p]!=new[p]];assert set(changed)=={'server/jetstream_api.go','server/jetstream_cluster_1_test.go','server/jetstream_cluster_2_test.go'},changed
overlays={'jetstream_api.go':'nats-deleted-info-214','jetstream_cluster_1_test.go':'nats-deleted-info-214','jetstream_cluster_2_test.go':'nats-workqueue-completion-213'}
for name in changed:assert (source/name).read_bytes()==(Path('work')/overlays[Path(name).name]/Path(name).name).read_bytes()
assert manifest['sources']['nats-server-2.15.0-vendor.tar.xz']==json.loads(Path('work/nats-server-candidate-37/source-manifest.json').read_text())['sources']['nats-server-2.15.0-vendor.tar.xz']
shutil.copytree(prior/'vendor',source/'vendor',copy_function=os.link)
Path('results/nats-candidate38-patch-verification.json').write_text(json.dumps({'patches':len(patches),'fuzz':0,'changed_go_files':changed,'exact_tested_overlay_match':True,'unchanged_vendor_sha256':manifest['sources']['nats-server-2.15.0-vendor.tar.xz']},indent=2)+'\n')
print('94 patches applied; tested source matched exactly')
