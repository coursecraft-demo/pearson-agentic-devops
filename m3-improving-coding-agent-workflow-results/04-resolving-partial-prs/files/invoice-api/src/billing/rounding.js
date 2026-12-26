import { roundToCent } from '../utils/currency.js';

// Tax on an invoice subtotal at a percentage rate.
export function taxFor(subtotal, ratePercent) {
  return roundToCent((subtotal * ratePercent) / 100);
}
