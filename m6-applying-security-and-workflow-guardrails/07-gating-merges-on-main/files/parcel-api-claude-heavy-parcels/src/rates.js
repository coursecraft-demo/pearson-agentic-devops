const BASE_FEE = 5;
const HEAVY_PARCEL_FEE = 10;

export function shippingCost(weightKg) {
  const heavyFee = weightKg > 20 ? HEAVY_PARCEL_FEE : 0;
  return BASE_FEE + weightKg * 3 + heavyFee;
}
