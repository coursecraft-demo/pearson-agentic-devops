import { test } from 'node:test';
import assert from 'node:assert/strict';
import { formatCents, roundToCent } from '../../src/utils/currency.ts';

test('formats an amount with two decimal places', () => {
  assert.equal(formatCents(12.5), '$12.50');
});

test('rounds to the nearest cent', () => {
  assert.equal(roundToCent(8.248), 8.25);
});
