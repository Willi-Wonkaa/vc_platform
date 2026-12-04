import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window=globalThis;
globalThis.document={querySelectorAll:()=>[]};
await import('../../blog/static/blog/js/day-dashboard.js');
test('REQ-EVT-006 shared graph geometry uses selected groups and server values',()=>{
  const data={functions:[{id:1,label:'Первая функция',expected:4,arrived:3,ate:1,meals:[{title:'Обед',ate:1},{title:'Ужин',ate:0}]},{id:2,label:'Вторая',expected:0,arrived:0,ate:0}]};
  const model=window.VCDayBars.layout(data,['1','2']);
  assert.equal(model.groups.length,2);
  assert.equal(model.groups[0].bars[0].height,200);
  assert.equal(model.groups[0].bars[2].value,1);
  assert.match(model.groups[0].bars[2].tip,/Обед: 1/);
  assert.equal(model.groups[1].bars[0].height,1);
  assert.equal(window.VCDayBars.layout(data,[]).groups.length,0);
  assert.equal(window.VCDayBars.layout(data,['2']).groups.length,1);
});
