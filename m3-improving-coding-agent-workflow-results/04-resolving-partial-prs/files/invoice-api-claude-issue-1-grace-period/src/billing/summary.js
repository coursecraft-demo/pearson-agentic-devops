import { invoiceTotal } from './invoice.js';
import { formatMoney } from '../utils/currency.js';

// The one-line summary a customer sees for an invoice.
export function invoiceSummary(invoice) {
  return `${invoice.id} for ${invoice.customer}: ${formatMoney(invoiceTotal(invoice))}`;
}
