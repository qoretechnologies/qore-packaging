// Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
package main
/* static int twice(int n) { return n * 2; } */
import "C"
import (
 "fmt"
 "unsafe"
 "example.org/zero/a"
 "example.org/zero/b"
)
func main() { fmt.Printf("%p %p size=%d,%d value=%d\n", a.Address(), b.Address(), unsafe.Sizeof(*a.Address()), unsafe.Sizeof(*b.Address()), C.twice(21)) }
