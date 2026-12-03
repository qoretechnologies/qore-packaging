# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
root=Path.cwd();out=root/'work/node-pio2-control-final-20261008'
row=(out/'vectors.txt').read_text().splitlines()[0].split()
fixtures={}
for name,index,value in [('wrong-quadrant',1,str((int(row[1])+4)&7)),('wrong-remainder0',2,'0x0p+0'),('wrong-remainder1',3,'0x0p+0'),('wrong-remainder2',4,'0x0p+0'),('wrong-sin',5,'0x1p+1'),('wrong-cos',6,'0x1p+1')]:
    data=row.copy()
    if name.startswith('wrong-remainder'):
        continue
    data[index]=value
    fixtures[name]=' '.join(data)+'\n'
data=row.copy();data[2:5]=['0x1p+1']*3;fixtures['wrong-remainder']=' '.join(data)+'\n'
fixtures['malformed']='0x1p+0 3\n'
for name,data in fixtures.items():(out/(name+'.txt')).write_text(data)
runner='''# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
out=Path('/control');rows=[]
for mode in ['release','debug']:
 for case in ['wrong-quadrant','wrong-remainder','wrong-sin','wrong-cos','malformed','missing']:
  expected=2 if case in ['malformed','missing'] else 1
  command=['/control/'+mode,'/control/'+case+'.txt']
  with (out/(mode+'-negative-'+case+'.log')).open('x') as log:r=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
  rows.append({'name':mode+'-'+case,'command':command,'exit_code':r.returncode,'expected_exit':expected});assert r.returncode==expected,rows[-1]
(out/'negative-status.json').write_text(json.dumps(rows,indent=2)+'\\n')
for name,cmd in [('compile',['g++','-std=c++20','-O0','-g','--coverage','-DNDEBUG','-I/source/deps/v8','-I/source/deps/v8/include','/control/control.cc','-o','/control/coverage']),('normal',['/control/coverage','/control/vectors.txt']),('gcov',['gcov','-b','-c','coverage-control.gcno'])]:
 with (out/('coverage-'+name+'.log')).open('x') as log:r=subprocess.run(cmd,cwd=out,stdout=log,stderr=subprocess.STDOUT)
 rows.append({'name':'coverage-'+name,'command':cmd,'exit_code':r.returncode});(out/'oracle-status.json').write_text(json.dumps(rows,indent=2)+'\\n');r.check_returncode()
'''
(out/'oracle-run.py').write_text(runner)
source=root/'results/leap-nodejs24-canonical-final-20261007/rpmbuild/BUILD/nodejs24-libnode-24.18.1-build/node-v24.18.1'
subprocess.run(['docker','run','--rm','--network','none','--user','1019:100','-v',str(out)+':/control','-v',str(source)+':/source:ro','sha256:471fb347e0308caa05f79e41ca4813767c6a7a687f03cc823a78b2a8e81a3414','python3','-B','-W','error','/control/oracle-run.py'],check=True)
print('All 12 negative-oracle checks and source coverage passed.')
