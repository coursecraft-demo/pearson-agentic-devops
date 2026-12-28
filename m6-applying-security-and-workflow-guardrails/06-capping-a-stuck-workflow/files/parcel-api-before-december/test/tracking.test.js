import assert from "node:assert/strict";
import test from "node:test";
import { trackingStatus } from "../src/tracking.js";

test("a known shipment has a status", () => {
  assert.equal(trackingStatus("PX-1001"), "in transit");
});
