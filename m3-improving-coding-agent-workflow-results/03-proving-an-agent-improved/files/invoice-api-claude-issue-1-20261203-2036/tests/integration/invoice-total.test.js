import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { discountFor } from '../../src/billing/discounts.js';
import { invoiceTotal } from '../../src/billing/invoice.js';

const invoices = JSON.parse(readFileSync(new URL('../../fixtures/invoices.json', import.meta.url)));

test('discounts on real invoices match what customers were quoted', () => {
  for (const invoice of invoices) {
    assert.equal(discountFor(invoice.subtotal, invoice.percentOff), invoice.expectedDiscount, invoice.id);
  }
});

test('every invoice total is positive', () => {
  for (const invoice of invoices) {
    assert.ok(invoiceTotal(invoice) > 0, invoice.id);
  }
});
