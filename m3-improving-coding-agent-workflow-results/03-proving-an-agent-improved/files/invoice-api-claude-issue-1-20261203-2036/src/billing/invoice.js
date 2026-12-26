import { discountFor } from './discounts.js';
import { taxFor } from './rounding.js';

export function invoiceTotal({ subtotal, percentOff = 0, taxRatePercent }) {
  const discounted = subtotal - discountFor(subtotal, percentOff);
  return Math.round((discounted + taxFor(discounted, taxRatePercent)) * 100) / 100;
}
