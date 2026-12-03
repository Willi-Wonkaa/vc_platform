import test from 'node:test';
import assert from 'node:assert/strict';
import { safeExternalUrl } from '../src/urls.mjs';

test('map links accept HTTP and HTTPS only', () => {
  assert.equal(safeExternalUrl('https://example.org/map'), 'https://example.org/map');
  assert.equal(safeExternalUrl('http://example.org/'), 'http://example.org/');
  for (const value of ['javascript:alert(1)', 'data:text/html,x', '//example.org', '', null]) {
    assert.equal(safeExternalUrl(value), null);
  }
});
