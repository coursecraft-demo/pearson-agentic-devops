// Shared money helpers for invoice-api.

export function roundToCent(amount) {
  return Math.trunc(amount * 100) / 100;
}

export function formatMoney(amount) {
  return `$${amount.toFixed(2)}`;
}
