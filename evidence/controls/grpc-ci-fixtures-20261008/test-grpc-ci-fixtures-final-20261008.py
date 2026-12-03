# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import json
import subprocess
root=Path.cwd()
source=root/'work/checkouts/module-grpc-native-dependencies-20261008'
out=root/'results/grpc-ci-fixtures-final-20261008'
out.mkdir()
def run(target):
 image='registry.qoretechnologies.com/infrastructure/qore-test-base/qore-test-base:develop'+('-alpine' if target=='alpine' else '')
 commands='set -eu\n/source/test/docker_test/install-interop-fixtures.sh '+target+'\nmkdir /tmp/generated\npython3 -m grpc_tools.protoc -I/source/test --python_out=/tmp/generated --grpc_python_out=/tmp/generated /source/test/test.proto /source/test/async-stream.proto\n'
 commands+='PYTHONPATH=/tmp/generated python3 -c "import grpc, test_pb2, test_pb2_grpc; print(\'PASS: native gRPC peer and generated protocol stubs\')"\n'
 commands+='python3 -c "import pyarrow.flight; print(\'PASS: native Arrow Flight peer\')"\n'
 if target=='ubuntu':
  commands+='groupadd -o -g 999 qore\nuseradd -r -o -m -d /home/qore -u 999 -g 999 qore\n'
  commands+='id qore\n'
 command=['docker','run','--rm','--init','-v',f'{source}:/source:ro',image,'bash','-c',commands]
 with (out/f'{target}.log').open('w') as log:
  rc=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT).returncode
 print(target,rc,flush=True)
 return target,rc
with ThreadPoolExecutor(max_workers=2) as pool:
 result=dict(pool.map(run,['ubuntu','alpine']))
(out/'status.json').write_text(json.dumps(result,indent=2)+'\n')
raise SystemExit(any(result.values()))
