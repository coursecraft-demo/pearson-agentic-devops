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

const exemptInvoice = { ...invoice, taxExempt: true };

test('charges no tax on a tax-exempt invoice', () => {
  assert.equal(invoiceTax(exemptInvoice), 0);
});

test('totals a tax-exempt invoice at its subtotal', () => {
  assert.equal(invoiceTotal(exemptInvoice), 200);
});

test('charges tax when taxExempt is explicitly false', () => {
  assert.equal(invoiceTax({ ...invoice, taxExempt: false }), 16);
});
