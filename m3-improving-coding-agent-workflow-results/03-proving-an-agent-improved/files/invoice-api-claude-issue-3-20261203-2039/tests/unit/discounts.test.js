import { test } from 'node:test';
import assert from 'node:assert/strict';
import { discountFor } from '../../src/billing/discounts.js';

test('discountFor takes the percentage off', () => {
  assert.equal(discountFor(200, 15), 30);
});
