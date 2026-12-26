import { formatMoney, roundToCent } from '../utils/currency.js';

// A refund for part of an invoice total.
export function refundFor(total, percent) {
  return roundToCent((total * percent) / 100);
}

export function refundNote(invoiceId, total, percent) {
  return `Refund of ${formatMoney(refundFor(total, percent))} on ${invoiceId}`;
}
