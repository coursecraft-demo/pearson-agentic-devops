import { formatCents, roundToCent } from '../utils/currency.ts';
import { type Invoice, invoiceTotal } from '../invoices/invoice.ts';

export function refundAmount(invoice: Invoice, percent: number): number {
  return roundToCent((invoiceTotal(invoice) * percent) / 100);
}

export function refundNote(invoice: Invoice, percent: number): string {
  return `Refund of ${formatCents(refundAmount(invoice, percent))} on ${invoice.id}`;
}
