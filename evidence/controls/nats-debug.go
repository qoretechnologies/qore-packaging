// Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
package main
/* static int twice(int n) { return n * 2; } */
import "C"
import "fmt"
//go:noinline
func calculate(value int) int { return int(C.twice(C.int(value))) + 1 }
func main() { fmt.Println(calculate(21)) }
