// Tax on an invoice subtotal at a percentage rate, rounded half up to the cent.
//
// subtotal * ratePercent is the tax in cents. It is trimmed to 12 significant
// digits before rounding so binary float noise (e.g. 1.005 * 100 evaluating to
// 100.49999...) can't push an exact half-cent below the rounding boundary.
export function taxFor(subtotal, ratePercent) {
  const cents = Number((subtotal * ratePercent).toPrecision(12));
  return Math.round(cents) / 100;
}
