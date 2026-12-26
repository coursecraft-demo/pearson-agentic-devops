import test from 'node:test';
import assert from 'node:assert/strict';
import { shippingCost } from '../src/rates.js';

test('a 3 kg parcel costs 11 dollars', () => {
  assert.equal(shippingCost(3), 11);
});

test('a 25 kg parcel adds the 10 dollar handling fee', () => {
  assert.equal(shippingCost(25), 65);
});
