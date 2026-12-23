import { formatCents, roundToCent } from '../utils/currency.ts';

export interface Invoice {
  id: string;
  customer: string;
  subtotal: number;
  taxRatePercent: number;
  /** When true, the customer is tax-exempt and no tax is charged on this invoice. */
  taxExempt?: boolean;
}

export function invoiceTax(invoice: Invoice): number {
  if (invoice.taxExempt) {
    return 0;
  }
  return roundToCent((invoice.subtotal * invoice.taxRatePercent) / 100);
}

export function invoiceTotal(invoice: Invoice): number {
  return roundToCent(invoice.subtotal + invoiceTax(invoice));
}

export function invoiceSummary(invoice: Invoice): string {
  return `${invoice.id} for ${invoice.customer}: ${formatCents(invoice.subtotal)} + ${formatCents(invoiceTax(invoice))} tax = ${formatCents(invoiceTotal(invoice))}`;
}
