import assert from "node:assert/strict";
import fs from "node:fs";
import test from "node:test";
import { loadCarrier } from "../src/load-carrier.js";

for (const file of fs.readdirSync(new URL("../src/carriers/", import.meta.url))) {
  const carrier = file.replace(".js", "");
  test(`${carrier}: our rates match the carrier's invoices`, async () => {
    const { rateCents } = await import(`../src/carriers/${file}`);
    const { invoices } = loadCarrier(carrier);
    assert.deepEqual(invoices.map((parcel) => rateCents(parcel)), invoices.map((parcel) => parcel.totalCents));
  });
}
