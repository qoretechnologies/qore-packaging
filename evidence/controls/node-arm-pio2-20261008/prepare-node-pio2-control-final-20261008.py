# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib
import json
import math
import shutil
import struct
import subprocess
import mpmath as mp

root=Path.cwd()
source=root/'results/leap-nodejs24-canonical-final-20261007/rpmbuild/BUILD/nodejs24-libnode-24.18.1-build/node-v24.18.1'
out=root/'work/node-pio2-control-final-20261008'
out.mkdir()
mp.mp.dps=450
inputs=set()
def add(x):
    if math.isfinite(x):
        inputs.add(struct.pack('>d',x))
        inputs.add(struct.pack('>d',-x))
for exponent in range(-1074,1024):
    for fraction in [1.0,1.25,1.625,math.nextafter(2.0,0.0)]:
        try:add(math.ldexp(fraction,exponent))
        except OverflowError:pass
def neighbors(x):
    add(x)
    lo=hi=x
    for _ in range(4):
        lo=math.nextafter(lo,-math.inf);hi=math.nextafter(hi,math.inf)
        add(lo);add(hi)
for multiplier in [*range(1,65),*[2**e for e in range(7,1023,8)]]:
    neighbors(float(mp.mpf(multiplier)*mp.pi/2))
for boundary in [0.0,2**19*math.pi/2,math.pi/4,math.pi/2,math.pi,math.ldexp(1.0,-1022)]:neighbors(boundary)
add(float.fromhex('0x1.fffffffffffffp+1023'))
values=sorted((struct.unpack('>d',bits)[0] for bits in inputs),key=lambda x:(x,math.copysign(1,x)))
with (out/'vectors.txt').open('x') as f:
    for x in values:
        exact=mp.mpf(x)
        quadrant=int(mp.nint(exact*2/mp.pi))
        remainders=[float(exact-mp.mpf(quadrant+delta)*mp.pi/2) for delta in [-1,0,1]]
        f.write(f'{x.hex()} {quadrant & 7} '+ ' '.join(r.hex() for r in remainders) +f' {float(mp.sin(exact)).hex()} {float(mp.cos(exact)).hex()}\n')
shutil.copy2(source/'deps/v8/src/base/ieee754.cc',out/'ieee754.cc')
shutil.copy2(source/'deps/v8/LICENSE',out/'V8-LICENSE')
cpp='''// Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
// Include the complete unmodified V8/fdlibm implementation, including its private reducer.
#include "ieee754.cc"
#include <algorithm>
#include <bit>
#include <cstdint>
#include <cstdio>
#include <limits>
#include <memory>
static uint64_t ordered(double d) {
  uint64_t b=std::bit_cast<uint64_t>(d);
  return (b>>63) ? ~b : (b | (uint64_t{1}<<63));
}
static uint64_t ulps(double a, double b) {
  if (a==b) { return 0; }
  auto x=ordered(a), y=ordered(b);
  return x>y ? x-y : y-x;
}
int main(int argc,char** argv) {
  if (argc!=2) { return 2; }
  auto close_file=[](FILE* f) { if (f) { std::fclose(f); } };
  std::unique_ptr<FILE,decltype(close_file)> file(std::fopen(argv[1],"r"),close_file);
  if (!file) { return 2; }
  size_t cases=0; uint64_t largest_remainder=0, largest_sin=0, largest_cos=0;
  while (true) {
    double x, expected_rem[3], expected_sin, expected_cos;
    int expected_quadrant;
    int read=std::fscanf(file.get(),"%la %d %la %la %la %la %la",&x,&expected_quadrant,&expected_rem[0],&expected_rem[1],&expected_rem[2],&expected_sin,&expected_cos);
    if (read==EOF) { if (std::ferror(file.get())) { return 2; } break; }
    if (read!=7) { return 2; }
    double y[2];
    int quadrant=v8::base::ieee754::__ieee754_rem_pio2(x,y);
    double actual_sin=v8::base::ieee754::sin(x),actual_cos=v8::base::ieee754::cos(x);
    int selected=-1;
    for (int delta=-1;delta<=1;++delta) {
      if (((expected_quadrant+delta)&7)==(quadrant&7)) { selected=delta+1; }
    }
    if (selected<0) { std::fprintf(stderr,"FAIL quadrant x=%a\\n",x); return 1; }
    auto r=ulps(y[0]+y[1],expected_rem[selected]),s=ulps(actual_sin,expected_sin),c=ulps(actual_cos,expected_cos);
    if (std::fabs(y[0]+y[1])>0x1.921fc00000000p-1 || r>1 || s>2 || c>2 || !std::isfinite(y[0]+y[1])) {
      std::fprintf(stderr,"FAIL x=%a quadrant=%d/%d remainder=%llu sin=%llu cos=%llu\\n",x,quadrant & 7,expected_quadrant,
        static_cast<unsigned long long>(r),static_cast<unsigned long long>(s),static_cast<unsigned long long>(c));
      return 1;
    }
    largest_remainder=std::max(largest_remainder,r);largest_sin=std::max(largest_sin,s);largest_cos=std::max(largest_cos,c);
    ++cases;
  }
  for (double x : {std::numeric_limits<double>::infinity(),-std::numeric_limits<double>::infinity(),std::numeric_limits<double>::quiet_NaN()}) {
    double y[2];
    int quadrant=v8::base::ieee754::__ieee754_rem_pio2(x,y);
    if (quadrant!=0 || !std::isnan(y[0]) || !std::isnan(y[1]) || !std::isnan(v8::base::ieee754::sin(x)) || !std::isnan(v8::base::ieee754::cos(x))) { return 1; }
    ++cases;
  }
  if (!std::signbit(v8::base::ieee754::sin(-0.0))) { return 1; }
  std::printf("PASS: %zu inputs; maximum ULP remainder=%llu sin=%llu cos=%llu\\n",cases,
    static_cast<unsigned long long>(largest_remainder),static_cast<unsigned long long>(largest_sin),static_cast<unsigned long long>(largest_cos));
}
'''
(out/'control.cc').write_text(cpp)
runner='''# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
out=Path('/control');records=[]
for mode in ['release','debug']:
 flags=['-DNDEBUG'] if mode=='release' else ['-DDEBUG']
 commands=[['g++','-std=c++20','-O2','-g','-Wall','-Wextra',*flags,'-I/source/deps/v8','-I/source/deps/v8/include','/control/control.cc','-o','/control/'+mode],['/control/'+mode,'/control/vectors.txt'],['valgrind','--error-exitcode=99','--leak-check=full','--show-leak-kinds=all','--errors-for-leak-kinds=all','/control/'+mode,'/control/vectors.txt']]
 for name,command in zip(['compile','normal','valgrind'],commands):
  with (out/(mode+'-'+name+'.log')).open('x') as log:r=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
  records.append({'name':mode+'-'+name,'command':command,'exit_code':r.returncode});(out/'status.json').write_text(json.dumps(records,indent=2)+'\\n');r.check_returncode()
'''
(out/'run.py').write_text(runner)
(out/'reference.json').write_text(json.dumps({'finite_inputs':len(values),'mpmath_version':mp.__version__,'decimal_precision':450,'vector_sha256':hashlib.sha256((out/'vectors.txt').read_bytes()).hexdigest(),'source_sha256':hashlib.sha256((out/'ieee754.cc').read_bytes()).hexdigest(),'domain':'Every binary exponent with four mantissas and both signs; near pi/2 multiples and algorithm branch boundaries; nonfinite and signed-zero checks in the C++ control.','oracle_correction':'The reducer contract permits adjacent quadrants near pi/4. Three independent high-precision residuals are generated; the selected residue must match the returned quadrant and fit the kernel domain. No accuracy limit changed.', 'limits':'Reference checks rounded double remainder and sin/cos, not a full double-double accuracy bound.'},indent=2)+'\n')
print('Prepared',len(values),'450-digit reference inputs',flush=True)
subprocess.run(['docker','run','--rm','--network','none','--user','1019:100','-v',str(out)+':/control',
 '-v',str(source)+':/source:ro','sha256:471fb347e0308caa05f79e41ca4813767c6a7a687f03cc823a78b2a8e81a3414',
 'python3','-B','-W','error','/control/run.py'],check=True)
