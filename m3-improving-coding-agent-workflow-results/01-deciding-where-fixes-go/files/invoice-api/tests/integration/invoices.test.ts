import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { invoiceSummary } from '../../src/invoices/invoice.ts';
import { refundNote } from '../../src/refunds/refund.ts';

const invoices = JSON.parse(readFileSync(new URL('../../fixtures/invoices.json', import.meta.url), 'utf8'));

test('real invoices summarize the way customers see them', () => {
  for (const { summary, ...invoice } of invoices) {
    assert.equal(invoiceSummary(invoice), summary, invoice.id);
  }
});

test('a half refund on a real invoice reads correctly', () => {
  const [{ summary, ...invoice }] = invoices;
  assert.equal(refundNote(invoice, 50), 'Refund of $55.68 on INV-1042');
});
