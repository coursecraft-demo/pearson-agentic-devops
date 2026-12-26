import { test } from 'node:test';
import assert from 'node:assert/strict';
import { graceSummary, isPastDue } from '../../src/billing/grace.js';

test('invoice within grace period is not past due', () => {
  assert.equal(isPastDue(5, 7), false);
});

test('invoice past grace period is past due', () => {
  assert.equal(isPastDue(8, 7), true);
});

test('uses the default label for a seven-day grace period', () => {
  assert.equal(graceSummary(), 'Grace period: Net 7');
});
