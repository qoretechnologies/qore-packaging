# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess,shutil,hashlib,os
ROOT=Path(__file__).resolve().parent.parent
OUT=ROOT/'results/xml-native-autotools2-20261008';OUT.mkdir(exist_ok=False)
source=ROOT/'work/xml-native-autotools2-20261008'
checkout=ROOT/'work/checkouts/module-xml-native-source-20261008'
shutil.copytree(checkout,source,ignore=shutil.ignore_patterns('.git','build','build-debug'))
negative=OUT/'negative';(negative/'test/cmake').mkdir(parents=True)
(negative/'configure.ac').write_bytes(subprocess.check_output(['git','show','HEAD:configure.ac'],cwd=checkout))
shutil.copy2(checkout/'test/cmake/test_autotools_module_paths.py',negative/'test/cmake/test_autotools_module_paths.py')
with (OUT/'negative.log').open('w') as log:before=subprocess.run(['python3','-B','-W','error',str(negative/'test/cmake/test_autotools_module_paths.py'),'-v'],stdout=log,stderr=subprocess.STDOUT)
assert before.returncode==1
with (OUT/'positive.log').open('w') as log:subprocess.run(['python3','-B','-W','error',str(checkout/'test/cmake/test_autotools_module_paths.py'),'-v'],stdout=log,stderr=subprocess.STDOUT,check=True)
image=json.loads((ROOT/'results/xml-native-debug-tools3-20261008/status.json').read_text())['leap']['image']
script='''set -eu
cd /source
autoreconf -fi
for mode in disabled enabled; do
 option=--disable-single-compilation-unit
 if test "$mode" = enabled; then option=--enable-single-compilation-unit; fi
 ./configure --prefix=/usr "$option" --enable-debug
 make -C src -j2
 for suite in xml xml-literal; do
  /usr/bin/qore -b --enable-debug -l /source/src/.libs/xml.so test/$suite.qtest -v
 done
 make -C src clean
 test -s src/MakeXmlOpts.cpp
done
'''
cmd=['docker','run','--rm','--network','none','--user','1019:100','-v',str(source)+':/source',image,'sh','-c',script]
(OUT/'command.json').write_text(json.dumps(cmd,indent=2)+'\n');(OUT/'pid').write_text(str(os.getpid()))
with (OUT/'build.log').open('w') as log:done=subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT)
assert (source/'src/MakeXmlOpts.cpp').read_bytes()==(checkout/'src/MakeXmlOpts.cpp').read_bytes()
(OUT/'status.json').write_text(json.dumps({'exit_code':done.returncode,'image':image,'negative_exit':before.returncode,'original_source_preserved':True},indent=2)+'\n');print(done.returncode);raise SystemExit(done.returncode)
