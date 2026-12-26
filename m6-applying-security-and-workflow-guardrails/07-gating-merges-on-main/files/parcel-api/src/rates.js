const BASE_FEE = 5;

export function shippingCost(weightKg) {
  return BASE_FEE + weightKg * 2;
}
