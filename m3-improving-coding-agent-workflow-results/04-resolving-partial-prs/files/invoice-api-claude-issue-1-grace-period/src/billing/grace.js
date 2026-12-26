export const DEFAULT_GRACE_DAYS = 7;
export const DEFAULT_GRACE_LABEL = "Net 7";

export function isPastDue(daysAfterInvoice, graceDays = DEFAULT_GRACE_DAYS) {
  if (graceDays > 0) {
    return daysAfterInvoice > graceDays;
  }
  throw new Error('graceDays must be positive');
}

export function graceSummary(graceDays = DEFAULT_GRACE_DAYS) {
  if (graceDays === DEFAULT_GRACE_DAYS) {
    return `Grace period: ${DEFAULT_GRACE_LABEL}`;
  }
  return `Grace period: ${graceDays} days`;
}
