import { invoiceTotal } from './invoice.js';
import { formatMoney } from '../utils/currency.js';

// The one-line summary a customer sees for an invoice.
export function invoiceSummary(invoice, { includeCustomer = true } = {}) {
  const label = includeCustomer ? `${invoice.id} for ${invoice.customer}` : invoice.id;
  return `${label}: ${formatMoney(invoiceTotal(invoice))}`;
}
