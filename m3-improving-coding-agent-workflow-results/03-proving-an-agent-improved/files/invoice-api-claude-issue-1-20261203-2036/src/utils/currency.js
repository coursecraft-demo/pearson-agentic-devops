// Shared money helpers for invoice-api.

// Truncates to the cent (drops fractions of a cent). Discounts rely on this so
// customers are never given a larger discount than they were quoted.
export function roundToCent(amount) {
  return Math.trunc(amount * 100) / 100;
}

// Rounds to the nearest cent, half up. toPrecision(15) strips binary floating
// point noise (e.g. 121.54999999999999 -> 121.55) before rounding.
export function roundToNearestCent(amount) {
  return Math.round(Number((amount * 100).toPrecision(15))) / 100;
}

export function formatMoney(amount) {
  return `$${amount.toFixed(2)}`;
}
