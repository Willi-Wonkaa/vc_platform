import test from 'node:test';
import assert from 'node:assert/strict';
import '../../blog/static/blog/js/table-order.js';
const {passesFilter,filterActive}=globalThis.VCTableOrder;
test('shared numeric, set and exclusion filters',()=>{
  assert.equal(passesFilter('12,5',{type:'number',min:10,max:13}),true);
  assert.equal(passesFilter('—',{type:'number',min:0,max:null}),false);
  assert.equal(passesFilter('Telegram, Email',{type:'set',mode:'include',picked:new Set(['Email'])}),true);
  assert.equal(passesFilter('Telegram, Email',{type:'set',mode:'exclude',picked:new Set(['Email'])}),false);
  assert.equal(passesFilter('Менеджер',{type:'values',excluded:new Set(['Менеджер'])}),false);
  assert.equal(filterActive({type:'number',min:null,max:null}),false);
});
