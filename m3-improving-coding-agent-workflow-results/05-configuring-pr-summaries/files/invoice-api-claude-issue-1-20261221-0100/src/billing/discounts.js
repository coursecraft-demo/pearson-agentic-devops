import { roundToCent } from '../utils/currency.js';

// A percentage discount off an invoice subtotal, capped at 100%.
export function discountFor(subtotal, percentOff) {
  return roundToCent((subtotal * Math.min(percentOff, 100)) / 100);
}
