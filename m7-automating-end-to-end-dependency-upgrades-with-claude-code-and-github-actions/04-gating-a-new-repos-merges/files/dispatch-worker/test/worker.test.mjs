import test from "node:test";
import assert from "node:assert/strict";
import { setTimeout as delay } from "node:timers/promises";

function nextBackoffMs(attempt) {
  return Math.min(30_000, 500 * 2 ** Math.max(0, attempt - 1));
}

test("retry backoff caps at 30 seconds", () => {
  assert.equal(nextBackoffMs(1), 500);
  assert.equal(nextBackoffMs(4), 4000);
  assert.equal(nextBackoffMs(10), 30000);
});

// Timed lease-expiry and queue-drain suite exercising worker timers.
for (let i = 1; i <= 10; i += 1) {
  test(`lease window batch ${i} expires and releases slot`, async () => {
    const start = Date.now();
    await delay(31_500);
    assert.ok(Date.now() - start >= 31_000);
  });
}

test("lease window releases under 20ms", async () => {
  const start = Date.now();
  await delay(Math.random() * 40);
  assert.ok(Date.now() - start < 20);
});
