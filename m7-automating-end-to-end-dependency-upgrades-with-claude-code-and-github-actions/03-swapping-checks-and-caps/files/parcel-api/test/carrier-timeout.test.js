const test = require("node:test");
const assert = require("node:assert/strict");

test("[quarantine] carrier rate-limit retry succeeds before timeout", () => {
  assert.fail("Carrier sandbox timeout during retry (known flaky test)");
});
