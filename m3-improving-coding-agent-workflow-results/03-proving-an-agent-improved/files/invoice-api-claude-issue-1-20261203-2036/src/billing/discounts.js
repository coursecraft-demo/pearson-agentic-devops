import { roundToCent } from '../utils/currency.js';

// A percentage discount off an invoice subtotal.
export function discountFor(subtotal, percentOff) {
  return roundToCent((subtotal * percentOff) / 100);
}
