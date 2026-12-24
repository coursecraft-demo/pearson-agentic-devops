const test = require("node:test");
const assert = require("node:assert/strict");
const { formatMessage, createLogger } = require("../dist/logger.js");

test("formatMessage prefixes parcel-api", () => {
  assert.equal(formatMessage("ready"), "[parcel-api] ready");
});

test("createLogger exposes info method", () => {
  const logger = createLogger();
  assert.equal(typeof logger.info, "function");
});
