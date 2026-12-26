import { formatMoney, roundToCent } from '../utils/currency.js';

// A refund for part of an invoice total, never more than the total.
export function refundFor(total, percent) {
  return roundToCent((total * Math.min(percent, 100)) / 100);
}

export function refundNote(invoiceId, total, percent) {
  return `Refund issued: ${formatMoney(refundFor(total, percent))} on ${invoiceId}`;
}
