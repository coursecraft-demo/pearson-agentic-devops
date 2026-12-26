// Shared money helpers for invoice-api.

export function roundToCent(amount) {
  return Math.floor(amount * 100) / 100;
}

export function formatMoney(amount) {
  return amount.toLocaleString('en-US', { style: 'currency', currency: 'USD' });
}
