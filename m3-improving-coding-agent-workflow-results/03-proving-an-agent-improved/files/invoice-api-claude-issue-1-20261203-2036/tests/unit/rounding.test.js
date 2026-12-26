import { test } from 'node:test';
import assert from 'node:assert/strict';
import { taxFor } from '../../src/billing/rounding.js';

test('taxFor charges the rate on the subtotal', () => {
  assert.equal(taxFor(100, 10), 10);
});

test('taxFor rounds to the nearest cent (INV-1042)', () => {
  assert.equal(taxFor(103.10, 8), 8.25);
});

test('taxFor rounds half a cent up', () => {
  assert.equal(taxFor(18.70, 6.5), 1.22);
});

test('taxFor rounds down below half a cent', () => {
  assert.equal(taxFor(100.01, 10), 10);
});
