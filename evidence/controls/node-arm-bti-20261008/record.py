# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import gzip,hashlib,importlib.util,json,re,shutil
root=Path.cwd();source=root/'results/leap-nodejs24-canonical-final-20261007/rpmbuild/BUILD/nodejs24-libnode-24.18.1-build/node-v24.18.1'
raw=(root/'results/node-native-rev5-live-20261008/aarch64-final.log').read_text()
loader=importlib.util.spec_from_file_location('audit',root/'work/write-scoped-audit.py');audit=importlib.util.module_from_spec(loader);loader.loader.exec_module(audit)
for kind in ['pio2','bti']:
 run=root/('work/node-pio2-control-final-20261008' if kind=='pio2' else 'work/node-bti-control-20261008')
 out=root/f'evidence/controls/node-arm-{kind}-20261008';out.mkdir(exist_ok=True)
 status=json.loads((run/'status.json').read_text());assert len(status)==6 and all(row['exit_code']==0 for row in status)
 qual=[]
 for mode in ['release','debug']:
  compiler=(run/(mode+'-compile.log')).read_text();warnings=[x for x in compiler.splitlines() if 'warning:' in x]
  expected='‘fq’ may be used uninitialized [-Wmaybe-uninitialized]' if kind=='pio2' else '‘op’ may be used uninitialized [-Wmaybe-uninitialized]'
  assert len(warnings)==1 and expected in warnings[0],warnings
  normal=(run/(mode+'-normal.log')).read_text()
  if kind=='pio2':assert normal=='PASS: 20169 inputs; maximum ULP remainder=0 sin=1 cos=1\n'
  else:assert normal==f'PASS: {134 if mode=="release" else 138} BTI/encoding cases; 2 unsupported branch modes rejected\n'
  vg=(run/(mode+'-valgrind.log')).read_text();assert 'ERROR SUMMARY: 0 errors from 0 contexts (suppressed: 0 from 0)' in vg and 'All heap blocks were freed' in vg and normal in vg
  qual.append({'mode':mode,'compiler_warning_reproduced':True,'normal':normal.strip(),'normal_exit':0,'valgrind_exit':0,'valgrind_errors':0,'all_allocations_freed':True})
 if kind=='pio2':
  assert (run/'ieee754.cc').read_bytes()==(source/'deps/v8/src/base/ieee754.cc').read_bytes()
  neg=json.loads((run/'negative-status.json').read_text());assert len(neg)==12 and all(row['exit_code']==row['expected_exit'] for row in neg)
  oracle=json.loads((run/'oracle-status.json').read_text());assert len(oracle)==15 and all(row['exit_code']==0 for row in oracle[-3:-1]) and oracle[-1]['exit_code']==3
  assert json.loads((run/'coverage-gcov13-status.json').read_text())['exit_code']==0
  gcov=(run/'ieee754.cc.gcov').read_text();coverage={}
  for line in [566,573,602,617]:
   match=re.search(r'^\s*(\d+):\s*'+str(line)+r':',gcov,re.M);assert match and int(match[1])>0;coverage[str(line)]=int(match[1])
  proof=[
   'The only production call to __kernel_rem_pio2 supplies prec=2, setting jk=4. jz starts at jk; recomputation only increases it.',
   'If z is nonzero, normalization retains or increases jz. If z is zero, leaving the recomputation test requires at least one nonzero iq index between jk and jz-1. Chopping zero chunks must stop at or above that index.',
   'Consequently jz>=jk>=2 before the fq loop; its first iteration stores fq[0], before case 1/2 reads that element. GCC does not prove this cross-loop invariant.',
   'The exposed private reducer may select adjacent quadrants near pi/4. Independent 450-digit references verify the chosen equivalent residual, kernel-domain bound, sine and cosine. No numerical tolerance was increased.']
  diagnostic='../deps/v8/src/base/ieee754.cc:617:16: warning: ‘fq’ may be used uninitialized [-Wmaybe-uninitialized]'
  extras={'reference':json.loads((run/'reference.json').read_text()),'coverage_execution_counts':coverage,'negative_oracle_cases':12,
   'initial_control_correction':'Initial oracle incorrectly required the nearest quadrant, rejecting a correct adjacent-quadrant reduction near pi/4. Final oracle validates all three possible residuals independently and enforces the kernel-domain bound. An unrelated fclose-function-pointer attribute warning was removed by a typed lambda deleter. Original logs are preserved. The initial default gcov was version 15 whereas g++ is 13; coverage was re-read successfully using the matching gcov-13, without repeating the run.'}
  scripts=['prepare-node-pio2-control-20261008.py','prepare-node-pio2-control-final-20261008.py','qualify-node-pio2-oracle-20261008.py']
  for p in (root/'work/node-pio2-control-20261008').glob('*.log'):(out/('initial-'+p.name+'.gz')).write_bytes(gzip.compress(p.read_bytes(),mtime=0))
  limits=['Full unchanged V8/fdlibm implementation is compiled and executed on x86_64 with GCC 13, reproducing the ARM warning. This does not claim native ARM execution.',
   '20,166 finite values span every binary exponent, four mantissas, both signs, pi/2 neighborhoods and reduction thresholds; three nonfinite values and signed zero are checked. This is not exhaustive enumeration of all double inputs.',
   'Reference checks the rounded double remainder and sin/cos, not a full double-double error bound. Maximum observed differences are 0 ULP for the remainder and 1 ULP for sin/cos; fixed limits are 1 and 2 ULP respectively.',
   'Coverage instrumentation is a separate O0 run. Its counts demonstrate execution of recomputation, chunk removal and fq consumption; the optimized runs and Valgrind use unchanged code without coverage.']
 else:
  for row in json.loads((run/'source-extracts.json').read_text()):assert row['text'] in (source/row['file']).read_text() and hashlib.sha256(row['text'].encode()).hexdigest()==row['sha256']
  proof=['All six declared BranchTargetIdentifier values are handled: four initialize SystemHint, while kNone and kPacibsp terminate via UNREACHABLE. GCC considers unnamed enum values beyond the internal contract.',
   'MacroAssembler::Bind filters kNone and kPacibsp; the remaining callers pass explicit named BTI identifiers. The hint argument is initialized on every permitted continuing path.',
   'The unchanged bti, hint and ImmHint bodies produce all four independently checked ARM instruction words; unsupported modes reject before emitting or modifying output. All 128 valid immediate encodings and Debug out-of-range rejections are checked.']
  diagnostic='../deps/v8/src/codegen/arm64/assembler-arm64-inl.h:1056:18: warning: ‘op’ may be used uninitialized [-Wmaybe-uninitialized]'
  extras={'independent_encoding_reference':'LLVM llvm-mc aarch64 +bti assembly of bti, bti c, bti j and bti jc matches all four output words.',
   'source_review':{'path':'deps/v8/src/codegen/arm64/macro-assembler-arm64-inl.h','sha256':hashlib.sha256((source/'deps/v8/src/codegen/arm64/macro-assembler-arm64-inl.h').read_bytes()).hexdigest(),'excerpt':'\n'.join((source/'deps/v8/src/codegen/arm64/macro-assembler-arm64-inl.h').read_text().splitlines()[391:449])}}
  scripts=['prepare-node-bti-control-20261008.py']
  limits=['Exact enum declarations and three function bodies are unchanged. The assembler buffer is replaced by a count/word emitter; register encoding uses the zero-register constant 31 and the unchanged hint bit positions.',
   'UNREACHABLE/DCHECK throw a trivial test-only exception to verify rejection and unchanged output. Production termination policy is unchanged. Fabricated unnamed enum values are outside the producer contract.',
   'This host control checks encoding, not execution or branch-protection enforcement on ARM hardware. Native OBS build/runtime qualification remains required.']
 assert diagnostic in raw
 for p in run.iterdir():
  if p.suffix in ['.log','.gcov','.txt']:(out/(p.name+'.gz')).write_bytes(gzip.compress(p.read_bytes(),mtime=0))
  elif p.suffix in ['.json','.cc','.py','.s'] or p.name=='V8-LICENSE':shutil.copy2(p,out/p.name)
 for script in scripts:shutil.copy2(root/'work'/script,out/script)
 shutil.copy2(root/'work/record-node-arm-math-bti-20261008.py',out/'record.py')
 passes={9:'New controls and records carry 2026 copyright; copied V8 code retains its BSD license.',53:'No production fix, flag change, suppression or runtime workaround. The exact retained diagnostic is pending user approval.',54:'Control-owned files use unique_ptr/lambda cleanup; BTI rejection uses stack state and unwinding. Both optimized Valgrind modes free all allocations.',55:'Controls run single-threaded without shared mutable production state.',56:'Typed native values and exact upstream functions/enums are retained. Conversion domains and unsupported inputs are explicitly checked.',57:'Finite boundary and mode matrices validate the relevant paths without changing production cost.',58:'Negative controls verify rejection and error exits; no invalid diagnostic case is silently accepted.',59:'Evidence records source proof, test results, adapters, oracle corrections and native-ARM qualification limits.',61:'Fixed inputs, offline containers and structured command arguments; no credentials or external writes.',62:'Both modes reproduce the exact warning and pass functional and Valgrind checks with zero errors and all allocations freed. Independent oracle/encoding checks prevent self-confirming expected values.'}
 audit.write(out/'audit.rst',f'V8 ARM {kind} compiler diagnostic review', 'All 62 checks: 10 Pass, 52 N/A, 0 Fail for control implementation. Retaining the production diagnostic is pending explicit user approval; package qualification remains open.',passes,'No Qore modules, QPP, DataProviders, JNI or public API changes. Finite standalone controls run outside a cancellable Qore context. Production I/O, loops and blocking behavior are unchanged.')
 record={'schema':1,'date':'2026-10-08','copyright':'Copyright 2026 Qore Technologies, s.r.o.','status':'Source and controls qualified; exact diagnostic acceptance pending user approval.','diagnostic':diagnostic,'source_proof':proof,'qualification':qual,'details':extras,'approval':{'state':'pending','scope':'Only the exact source site and data flow named above; no suppression or compiler-flag change.'},'limits':limits,'files_sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.iterdir())}}
 (root/f'evidence/node-arm-{kind}-diagnostic-20261008.json').write_text(json.dumps(record,indent=2)+'\n')
 print(kind, 'verified; files:',len(record['files_sha256']))
