// Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
package b
var Empty [0]byte
//go:noinline
func Address() *[0]byte { return &Empty }
