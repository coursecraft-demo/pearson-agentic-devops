import { test } from 'node:test';
import assert from 'node:assert/strict';
import { invoiceTax, invoiceTotal } from '../../src/invoices/invoice.ts';

const invoice = { id: 'INV-1001', customer: 'Northwind', subtotal: 200, taxRatePercent: 8 };

test('charges tax at the invoice rate', () => {
  assert.equal(invoiceTax(invoice), 16);
});

test('adds tax to the subtotal', () => {
  assert.equal(invoiceTotal(invoice), 216);
});
