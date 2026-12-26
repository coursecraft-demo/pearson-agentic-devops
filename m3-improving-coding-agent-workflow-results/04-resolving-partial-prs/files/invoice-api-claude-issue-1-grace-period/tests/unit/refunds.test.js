import { test } from 'node:test';
import assert from 'node:assert/strict';
import { refundNote } from '../../src/billing/refunds.js';

test('refundNote names the amount and the invoice', () => {
  assert.equal(refundNote('INV-1001', 216, 50), 'Refund of $108.00 on INV-1001');
});
