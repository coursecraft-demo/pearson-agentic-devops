import { test } from 'node:test';
import assert from 'node:assert/strict';
import { taxFor } from '../../src/billing/rounding.js';

test('taxFor charges the rate on the subtotal', () => {
  assert.equal(taxFor(100, 10), 10);
});
