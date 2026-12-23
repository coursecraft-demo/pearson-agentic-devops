// Money helpers shared by invoices, refunds and statements.

// TODO: rename to formatCurrency. It takes dollars, not cents.
export function formatCents(amount: number): string {
  return `$${amount.toFixed(2)}`;
}

export function roundToCent(amount: number): number {
  return Math.round(amount * 100) / 100;
}
