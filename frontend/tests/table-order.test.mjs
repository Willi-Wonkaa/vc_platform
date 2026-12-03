import test from 'node:test';
import assert from 'node:assert/strict';
import '../../blog/static/blog/js/table-order.js';

const { nextDirection, sortRows, hiddenRuns } = globalThis.VCTableOrder;

test('three-state sort and original order are preserved', () => {
  const rows = [{n: 10}, {n: 2}, {n: 0}];
  assert.equal(nextDirection(null), 'asc');
  assert.equal(nextDirection('asc'), 'desc');
  assert.equal(nextDirection('desc'), null);
  assert.deepEqual(sortRows(rows, row => row.n, 'asc').map(row => row.n), [0, 2, 10]);
  assert.deepEqual(sortRows(rows, row => row.n, 'desc').map(row => row.n), [10, 2, 0]);
  assert.deepEqual(sortRows(rows, row => row.n, null), rows);
  assert.deepEqual(rows.map(row => row.n), [10, 2, 0]);
});

test('locale sorting and hidden runs match legacy semantics', () => {
  const rows = ['Яна', 'Анна', 'Борис'];
  assert.deepEqual(sortRows(rows, value => value, 'asc'), ['Анна', 'Борис', 'Яна']);
  assert.deepEqual(hiddenRuns(6, index => [0, 1, 4, 5].includes(index)), [
    {start: 0, end: 1, anchor: 2, direction: '◂'},
    {start: 4, end: 5, anchor: 3, direction: '▸'},
  ]);
});
