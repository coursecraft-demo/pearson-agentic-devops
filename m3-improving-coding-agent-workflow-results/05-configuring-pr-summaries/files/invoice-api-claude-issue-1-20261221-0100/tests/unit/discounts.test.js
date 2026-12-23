import { test } from 'node:test';
import assert from 'node:assert/strict';
import { discountFor } from '../../src/billing/discounts.js';

test('discountFor takes the percentage off', () => {
  assert.equal(discountFor(200, 15), 30);
});

test('discountFor caps percentage discounts at 100%', () => {
  assert.equal(discountFor(200, 120), 200);
});
