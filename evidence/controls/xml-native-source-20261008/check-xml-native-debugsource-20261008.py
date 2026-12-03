# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json,subprocess,hashlib
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'results/xml-native-debugsource-20261008';OUT.mkdir(exist_ok=False)
script=OUT/'check.py'
script.write_text('''from pathlib import Path
import json,subprocess,hashlib,sys
out=Path('/results');directory=out/'payload';directory.mkdir()
for rpm in sys.argv[1:]:
 with subprocess.Popen(['rpm2cpio',rpm],stdout=subprocess.PIPE,stderr=subprocess.PIPE) as producer:
  result=subprocess.run(['cpio','--extract','--make-directories','--no-preserve-owner','--no-absolute-filenames','--quiet'],cwd=directory,stdin=producer.stdout,capture_output=True)
  producer.stdout.close();errors=producer.stderr.read();code=producer.wait()
 assert code==0 and result.returncode==0 and not errors and not result.stderr,(code,result.returncode,errors,result.stderr)
sources=list((directory/'usr/src/debug').rglob('MakeXmlOpts.cpp'));assert len(sources)==1
assert '/src/MakeXmlOpts.cpp' in str(sources[0]);assert sources[0].read_bytes()==Path('/reference.cpp').read_bytes()
assert not list((directory/'usr/src/debug').rglob('MakeXmlOpts.qpp'))
module,=list((directory/'usr/lib64/qore-modules').rglob('xml-api-2.0.qmod'))
command=['gdb','--batch','-nx','-q','-ex','set debuginfod enabled off','-ex','set debug-file-directory '+str(directory/'usr/lib/debug'),'-ex','set substitute-path /usr/src/debug '+str(directory/'usr/src/debug'),'-ex','file '+str(module),'-ex','info line MakeXmlOpts::createFromFlags','-ex','list MakeXmlOpts::createFromFlags','-ex','break MakeXmlOpts::createFromFlags']
done=subprocess.run(command,text=True,capture_output=True);(out/'gdb.log').write_text(done.stdout+done.stderr)
assert done.returncode==0 and not done.stderr,(done.returncode,done.stderr)
assert '/src/MakeXmlOpts.cpp' in done.stdout and 'Breakpoint 1 at' in done.stdout and 'createFromFlags(int flags' in done.stdout,done.stdout
record={'source':str(sources[0].relative_to(directory)),'source_sha256':hashlib.sha256(sources[0].read_bytes()).hexdigest(),'debugger_exit':done.returncode,'source_lookup_and_breakpoint':True}
(out/'checks.json').write_text(json.dumps(record,indent=2)+'\\n');print(json.dumps(record))
''')
images=json.loads((ROOT/'results/xml-native-debug-tools3-20261008/status.json').read_text())
def run(t):
 p=OUT/t;p.mkdir();b=ROOT/f'results/{t}-xml-native-source-candidate-20261008';m=json.loads((b/'build.json').read_text());assert m['exit_code']==0
 rpms=[]
 for name,digest in m['artifacts'].items():
  if '/RPMS/' not in name or '-doc-' in name:continue
  path=b/name
  with path.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==digest
  rpms.append('/build/'+name)
 assert len(rpms)==3,rpms
 cmd=['docker','run','--rm','--network','none','--user','1019:100','-v',str(b)+':/build:ro','-v',str(p)+':/results','-v',str(script)+':/check.py:ro','-v',str(ROOT/'work/checkouts/module-xml-native-source-20261008/src/MakeXmlOpts.cpp')+':/reference.cpp:ro',images[t]['image'],'python3','-B','-W','error','/check.py',*rpms]
 (p/'command.json').write_text(json.dumps(cmd,indent=2)+'\n')
 with (p/'run.log').open('w') as log:d=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
 return t,{'exit_code':d.returncode}
with ThreadPoolExecutor(max_workers=3) as pool:d=dict(pool.map(run,['fedora','leap','el10']))
(OUT/'status.json').write_text(json.dumps(d,indent=2)+'\n');print(json.dumps(d));assert all(x['exit_code']==0 for x in d.values())
