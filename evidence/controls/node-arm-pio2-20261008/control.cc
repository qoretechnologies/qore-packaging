// Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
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
    if (selected<0) { std::fprintf(stderr,"FAIL quadrant x=%a\n",x); return 1; }
    auto r=ulps(y[0]+y[1],expected_rem[selected]),s=ulps(actual_sin,expected_sin),c=ulps(actual_cos,expected_cos);
    if (std::fabs(y[0]+y[1])>0x1.921fc00000000p-1 || r>1 || s>2 || c>2 || !std::isfinite(y[0]+y[1])) {
      std::fprintf(stderr,"FAIL x=%a quadrant=%d/%d remainder=%llu sin=%llu cos=%llu\n",x,quadrant & 7,expected_quadrant,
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
  std::printf("PASS: %zu inputs; maximum ULP remainder=%llu sin=%llu cos=%llu\n",cases,
    static_cast<unsigned long long>(largest_remainder),static_cast<unsigned long long>(largest_sin),static_cast<unsigned long long>(largest_cos));
}
