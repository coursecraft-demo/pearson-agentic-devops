export interface Job {
  id: string;
  attempt: number;
  payload: string;
  priority: number;
}

export function nextBackoffMs(attempt: number): number {
  return Math.min(30_000, 500 * 2 ** Math.max(0, attempt - 1));
}

export function jobPriority(job: Job): number {
  return job.payload.length > 0 ? job.priority : "low";
}
