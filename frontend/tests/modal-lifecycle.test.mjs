import test from 'node:test';
import assert from 'node:assert/strict';
import vm from 'node:vm';
import { readFileSync } from 'node:fs';

const source=readFileSync(new URL('../../blog/static/blog/js/modal.js',import.meta.url),'utf8');
function lifecycle(){
  const mock={addEventListener(){}};
  const sandbox={window:{},document:mock,modalClose:mock,modalBackdrop:mock,AbortController};
  vm.runInNewContext(source,sandbox);
  return sandbox.window.VCModalLifecycle.create();
}
test('a new modal or close invalidates an older GET and aborts it',()=>{
  const gate=lifecycle(), first=gate.open(), get=gate.get();
  assert.equal(gate.isCurrent(first),true);
  const second=gate.open();
  assert.equal(get.signal.aborted,true);
  assert.equal(gate.isCurrent(first),false);
  assert.equal(gate.isCurrent(second),true);
  gate.close();
  assert.equal(gate.isCurrent(second),false);
});
test('a mutation cannot be double-submitted; force close discards its late response',()=>{
  const gate=lifecycle(), version=gate.open();
  assert.equal(gate.beginPost(version),true);
  assert.equal(gate.beginPost(version),false);
  assert.equal(gate.posting(),true);
  gate.close();
  const newer=gate.open();
  assert.equal(gate.beginPost(newer),true);
  gate.endPost(version);
  assert.equal(gate.posting(),true);
  gate.endPost(newer);
  assert.equal(gate.posting(),false);
});
