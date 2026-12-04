import test from 'node:test';
import assert from 'node:assert/strict';
globalThis.window=globalThis;
await import('../../blog/static/blog/js/calendar-utils.js');
const c=window.CalendarUtils;
test('shared month grid and manual input reject invalid days',()=>{
  const leap=c.monthGrid(new Date(2024,1,1));
  assert.equal(leap.days.length,29);
  assert.equal(leap.offset,3);
  assert.equal(c.toISO(c.parseInput('29.02.2024')),'2024-02-29');
  assert.equal(c.parseInput('29.02.2025'),null);
  assert.equal(c.parseInput('2026-04-31'),null);
  assert.equal(c.parseInput(''),null);
});
test('shared two-click range supports reversed ends and resets',()=>{
  const a=c.parseInput('2026-12-15'),b=c.parseInput('2026-12-04');
  const first=c.rangeClick(a,false,a);
  assert.equal(first.pickingEnd,true);
  const second=c.rangeClick(first.start,first.pickingEnd,b);
  assert.deepEqual([c.toISO(second.start),c.toISO(second.end),second.pickingEnd],['2026-12-04','2026-12-15',false]);
  assert.deepEqual(c.rangeClick(second.start,false,a),{start:a,end:a,pickingEnd:true});
});
test('time options preserve 30 minute step',()=>{
  const times=c.timeOptions();
  assert.equal(times.length,48);
  assert.deepEqual([times[0],times[1],times[47]],['00:00','00:30','23:30']);
});
