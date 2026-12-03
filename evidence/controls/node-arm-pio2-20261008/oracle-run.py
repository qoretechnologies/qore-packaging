# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
out=Path('/control');rows=[]
for mode in ['release','debug']:
 for case in ['wrong-quadrant','wrong-remainder','wrong-sin','wrong-cos','malformed','missing']:
  expected=2 if case in ['malformed','missing'] else 1
  command=['/control/'+mode,'/control/'+case+'.txt']
  with (out/(mode+'-negative-'+case+'.log')).open('x') as log:r=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
  rows.append({'name':mode+'-'+case,'command':command,'exit_code':r.returncode,'expected_exit':expected});assert r.returncode==expected,rows[-1]
(out/'negative-status.json').write_text(json.dumps(rows,indent=2)+'\n')
for name,cmd in [('compile',['g++','-std=c++20','-O0','-g','--coverage','-DNDEBUG','-I/source/deps/v8','-I/source/deps/v8/include','/control/control.cc','-o','/control/coverage']),('normal',['/control/coverage','/control/vectors.txt']),('gcov',['gcov','-b','-c','coverage-control.gcno'])]:
 with (out/('coverage-'+name+'.log')).open('x') as log:r=subprocess.run(cmd,cwd=out,stdout=log,stderr=subprocess.STDOUT)
 rows.append({'name':'coverage-'+name,'command':cmd,'exit_code':r.returncode});(out/'oracle-status.json').write_text(json.dumps(rows,indent=2)+'\n');r.check_returncode()
