const assert = require("node:assert/strict");
const { test } = require("node:test");
const { shipmentNotFound } = require("../src/routes/shipments.ts");

test("a missing shipment returns 404", () => {
  assert.equal(shipmentNotFound("SHIP-104").status, 404);
});
