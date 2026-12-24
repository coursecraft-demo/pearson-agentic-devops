export interface Job {
  id: string;
  attempt: number;
  payload: string;
}

export function nextBackoffMs(attempt: number): number {
  return Math.min(30_000, 500 * 2 ** Math.max(0, attempt - 1));
}
