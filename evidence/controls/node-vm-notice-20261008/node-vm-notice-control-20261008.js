// Copyright 2026 Qore Technologies, s.r.o.; SPDX-License-Identifier: MIT
'use strict';
const assert = require('node:assert/strict');
const vm = require('node:vm');
const count = Number(process.argv[2]);
assert(Number.isInteger(count) && count > 0 && count <= 10000);
async function main() {
  let checks = 0;
  assert.throws(() => new vm.SourceTextModule('export const = 1;'), SyntaxError);
  ++checks;
  for (let i = 0; i < count; ++i) {
    const dependency = new vm.SourceTextModule(`export const base = ${i};`);
    const module = new vm.SourceTextModule('import {base} from "dependency"; export const answer = base + 42;');
    assert.equal(module.status, 'unlinked'); ++checks;
    await module.link((specifier) => {
      assert.equal(specifier, 'dependency'); ++checks;
      return dependency;
    });
    assert.equal(module.status, 'linked'); ++checks;
    await module.evaluate();
    assert.equal(module.status, 'evaluated'); ++checks;
    assert.equal(module.namespace.answer, i + 42); ++checks;
  }
  console.log(JSON.stringify({module_lifetimes: count * 2, checks, result: 'pass'}));
}
main().catch(error => { console.error(error); process.exitCode = 1; });
