// Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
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
enum SystemHint {
  NOP = 0,
  YIELD = 1,
  WFE = 2,
  WFI = 3,
  SEV = 4,
  SEVL = 5,
  CSDB = 20,
  BTI = 32,
  BTI_c = 34,
  BTI_j = 36,
  BTI_jc = 38
};
enum class BranchTargetIdentifier {
  // Do not emit a BTI instruction.
  kNone,

  // Emit a BTI instruction. Cannot be the target of indirect jumps/calls.
  kBti,

  // Emit a "BTI c" instruction. Can be the target of indirect jumps (BR) with
  // x16/x17 as the target register, or indirect calls (BLR).
  kBtiCall,

  // Emit a "BTI j" instruction. Can be the target of indirect jumps (BR).
  kBtiJump,

  // Emit a "BTI jc" instruction, which is a combination of "BTI j" and "BTI c".
  kBtiJumpCall,

  // Emit a PACIBSP instruction, which acts like a "BTI c" or a "BTI jc",
  // based on the value of SCTLR_EL1.BT0.
  kPacibsp
};
struct Assembler {
  Instr word=0;
  unsigned count=0;
  void Emit(Instr value) { word=value; ++count; }
  static Instr Rt(unsigned value) { return value; }
  static Instr ImmHint(int imm7);
  void hint(SystemHint code);
  __attribute__((noinline)) void bti(BranchTargetIdentifier id);
};
Instr Assembler::ImmHint(int imm7) {
  DCHECK(is_uint7(imm7));
  return imm7 << ImmHint_offset;
}
void Assembler::hint(SystemHint code) { Emit(HINT | ImmHint(code) | Rt(xzr)); }
void Assembler::bti(BranchTargetIdentifier id) {
  SystemHint op;
  switch (id) {
    case BranchTargetIdentifier::kBti:
      op = BTI;
      break;
    case BranchTargetIdentifier::kBtiCall:
      op = BTI_c;
      break;
    case BranchTargetIdentifier::kBtiJump:
      op = BTI_j;
      break;
    case BranchTargetIdentifier::kBtiJumpCall:
      op = BTI_jc;
      break;
    case BranchTargetIdentifier::kNone:
    case BranchTargetIdentifier::kPacibsp:
      // We always want to generate a BTI instruction here, so disallow
      // skipping its generation or generating a PACIBSP instead.
      UNREACHABLE();
  }
  hint(op);
}
static unsigned cases=0;
static void require(bool ok) { if (!ok) { std::fprintf(stderr,"FAIL case %u\n",cases); std::abort(); } }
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
  std::printf("PASS: %u BTI/encoding cases; 2 unsupported branch modes rejected\n",cases);
}
