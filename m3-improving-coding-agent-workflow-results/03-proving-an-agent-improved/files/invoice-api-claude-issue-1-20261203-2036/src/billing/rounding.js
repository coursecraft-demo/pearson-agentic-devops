import { roundToNearestCent } from '../utils/currency.js';

// Tax on an invoice subtotal at a percentage rate, rounded to the nearest cent.
export function taxFor(subtotal, ratePercent) {
  return roundToNearestCent((subtotal * ratePercent) / 100);
}
