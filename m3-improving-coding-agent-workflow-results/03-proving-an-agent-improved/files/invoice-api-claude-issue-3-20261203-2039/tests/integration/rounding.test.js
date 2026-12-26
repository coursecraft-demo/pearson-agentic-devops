import { test } from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { taxFor } from '../../src/billing/rounding.js';

const invoices = JSON.parse(readFileSync(new URL('../../fixtures/invoices.json', import.meta.url)));

// Tax on each fixture invoice's subtotal, rounded half up to the cent.
const expectedTax = {
  'INV-1042': 8.25, // 103.10 * 8%     = 8.248
  'INV-1043': 4.09, // 56.35  * 7.25%  = 4.085375
  'INV-1051': 22.19, // 249.99 * 8.875% = 22.1866125
  'INV-1060': 1.22, // 18.70  * 6.5%   = 1.2155 (exact half cent rounds up)
};

test('taxFor rounds half up to the cent on real invoices', () => {
  for (const invoice of invoices) {
    assert.ok(invoice.id in expectedTax, `no expected tax for ${invoice.id}`);
    assert.equal(taxFor(invoice.subtotal, invoice.taxRatePercent), expectedTax[invoice.id], invoice.id);
  }
});
