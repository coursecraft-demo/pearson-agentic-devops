import test from 'node:test';
import assert from 'node:assert/strict';
import { shippingCost } from '../src/rates.js';

test('a 3 kg parcel costs 11 dollars', () => {
  assert.equal(shippingCost(3), 11);
});
