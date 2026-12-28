import { loadCarrier } from "../load-carrier.js";

const card = loadCarrier("northline");

export function rateCents({ zone, weightLbs, residential }) {
  const { baseCents, perLbCents } = card.zones[String(zone)];
  const subtotal = baseCents + weightLbs * perLbCents + (residential ? card.residentialFeeCents : 0);
  return Math.floor(subtotal * (1 + card.fuelSurchargeRate));
}
