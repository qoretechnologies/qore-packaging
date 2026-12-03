# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import hashlib,json,shutil,subprocess
root=Path.cwd();source=root/'results/leap-nodejs24-canonical-final-20261007/rpmbuild/BUILD/nodejs24-libnode-24.18.1-build/node-v24.18.1'
out=root/'work/node-bti-control-20261008';out.mkdir();extracts=[]
def take(file,start,end):
 s=(source/file).read_text();a=s.index(start);b=s.index(end,a)+len(end);value=s[a:b]
 extracts.append({'file':file,'line':s[:a].count('\n')+1,'text':value,'sha256':hashlib.sha256(value.encode()).hexdigest()});return value
const='deps/v8/src/codegen/arm64/constants-arm64.h';cc='deps/v8/src/codegen/arm64/assembler-arm64.cc';inl='deps/v8/src/codegen/arm64/assembler-arm64-inl.h'
enums=take(const,'enum SystemHint {','\n};')+'\n'+take(const,'enum class BranchTargetIdentifier {','\n};')
bti=take(cc,'void Assembler::bti(BranchTargetIdentifier id) {','\n}')
imm=take(inl,'Instr Assembler::ImmHint(int imm7) {','\n}')
hint=take(cc,'void Assembler::hint(SystemHint code) {','}')
text='''// Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
// Exact BSD-licensed V8 enums, bti, hint and ImmHint bodies; host emitter adapter.
#include <array>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
struct Rejected {};
#define UNREACHABLE() do { throw Rejected{}; } while (false)
#ifdef DEBUG
#define DCHECK(x) do { if (!(x)) { throw Rejected{}; } } while (false)
#else
#define DCHECK(x) ((void)sizeof(x))
#endif
using Instr=uint32_t;
constexpr Instr HINT=0xD503201F;
constexpr int ImmHint_offset=5;
constexpr unsigned xzr=31;
static bool is_uint7(int x) { return static_cast<unsigned>(x)<128; }
'''+enums+'''
struct Assembler {
  Instr word=0;
  unsigned count=0;
  void Emit(Instr value) { word=value; ++count; }
  static Instr Rt(unsigned value) { return value; }
  static Instr ImmHint(int imm7);
  void hint(SystemHint code);
  __attribute__((noinline)) void bti(BranchTargetIdentifier id);
};
'''+imm+'\n'+hint+'\n'+bti+'''
static unsigned cases=0;
static void require(bool ok) { if (!ok) { std::fprintf(stderr,"FAIL case %u\\n",cases); std::abort(); } }
int main() {
  Assembler assembler;
  std::array<BranchTargetIdentifier,6> modes{BranchTargetIdentifier::kBti,BranchTargetIdentifier::kBtiCall,
    BranchTargetIdentifier::kBtiJump,BranchTargetIdentifier::kBtiJumpCall,BranchTargetIdentifier::kNone,BranchTargetIdentifier::kPacibsp};
  // Independent AArch64 instruction words, also checked against LLVM's assembler.
  std::array<uint32_t,4> expected{0xd503241f,0xd503245f,0xd503249f,0xd50324df};
  for (unsigned i=0;i<modes.size();++i) {
    auto before=assembler;
    bool rejected=false;
    try { assembler.bti(modes[i]); } catch (const Rejected&) { rejected=true; }
    require(rejected==(i>=4));
    if (i<4) { require(assembler.count==before.count+1 && assembler.word==expected[i]); }
    else { require(assembler.count==before.count && assembler.word==before.word); }
    ++cases;
  }
  for (int immediate=0;immediate<128;++immediate) {
    require(Assembler::ImmHint(immediate)==static_cast<uint32_t>(immediate*32));++cases;
  }
#ifdef DEBUG
  for (int invalid : {-2147483647-1,-1,128,2147483647}) {
    bool rejected=false;
    try { (void)Assembler::ImmHint(invalid); } catch (const Rejected&) { rejected=true; }
    require(rejected);++cases;
  }
#endif
  std::printf("PASS: %u BTI/encoding cases; 2 unsupported branch modes rejected\\n",cases);
}
'''
(out/'control.cc').write_text(text);(out/'source-extracts.json').write_text(json.dumps(extracts,indent=2)+'\n');shutil.copy2(source/'deps/v8/LICENSE',out/'V8-LICENSE')
asm='.text\nbti\nbti c\nbti j\nbti jc\n';(out/'encoding.s').write_text(asm)
cmd=['llvm-mc','-triple=aarch64','-mattr=+bti','-show-encoding',str(out/'encoding.s')]
r=subprocess.run(cmd,capture_output=True,text=True,check=True);assert not r.stderr,r.stderr
(out/'llvm-encoding.log').write_text(r.stdout)
for encoded in ['[0x1f,0x24,0x03,0xd5]','[0x5f,0x24,0x03,0xd5]','[0x9f,0x24,0x03,0xd5]','[0xdf,0x24,0x03,0xd5]']:assert encoded in r.stdout,r.stdout
runner='''# Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
from pathlib import Path
import json,subprocess
out=Path('/control');records=[]
for mode in ['release','debug']:
 flags=['-DNDEBUG'] if mode=='release' else ['-DDEBUG']
 commands=[['g++','-std=c++20','-O2','-g','-Wall','-Wextra','-Werror=switch-enum',*flags,'/control/control.cc','-o','/control/'+mode],['/control/'+mode],['valgrind','--error-exitcode=99','--leak-check=full','--show-leak-kinds=all','--errors-for-leak-kinds=all','/control/'+mode]]
 for name,command in zip(['compile','normal','valgrind'],commands):
  with (out/(mode+'-'+name+'.log')).open('x') as log:r=subprocess.run(command,stdout=log,stderr=subprocess.STDOUT)
  records.append({'name':mode+'-'+name,'command':command,'exit_code':r.returncode});(out/'status.json').write_text(json.dumps(records,indent=2)+'\\n');r.check_returncode()
'''
(out/'run.py').write_text(runner)
subprocess.run(['docker','run','--rm','--network','none','--user','1019:100','-v',str(out)+':/control','sha256:471fb347e0308caa05f79e41ca4813767c6a7a687f03cc823a78b2a8e81a3414','python3','-B','-W','error','/control/run.py'],check=True)
