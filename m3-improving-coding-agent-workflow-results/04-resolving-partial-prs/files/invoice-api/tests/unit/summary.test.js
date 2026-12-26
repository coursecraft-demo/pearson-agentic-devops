import { test } from 'node:test';
import assert from 'node:assert/strict';
import { invoiceSummary } from '../../src/billing/summary.js';

test('invoiceSummary names the invoice, the customer and the total', () => {
  const invoice = { id: 'INV-1001', customer: 'Northwind', subtotal: 200, taxRatePercent: 8 };
  assert.equal(invoiceSummary(invoice), 'INV-1001 for Northwind: $216.00');
});
