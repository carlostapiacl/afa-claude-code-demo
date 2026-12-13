// V-filter-tests: the visible check of the toy contract. Runs with `node --test` on Node 24, which
// strips TypeScript types; nothing is installed.
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { filterInvoices } from '../../web/api-client/filters.ts';

const invoices = [
  { id: 'a', status: 'open', issuedAt: '2026-01-10T00:00:00Z' },
  { id: 'b', status: 'paid', issuedAt: '2026-02-10T00:00:00Z' },
  { id: 'c', status: 'open', issuedAt: '2026-03-10T00:00:00Z' },
] as const;

const ids = (xs: readonly { id: string }[]) => xs.map((x) => x.id);

test('no filter returns every invoice', () => {
  assert.deepEqual(ids(filterInvoices([...invoices], {})), ['a', 'b', 'c']);
});

test('status filter', () => {
  assert.deepEqual(ids(filterInvoices([...invoices], { status: 'open' })), ['a', 'c']);
});

test('upper bound excludes later invoices', () => {
  assert.deepEqual(ids(filterInvoices([...invoices], { to: '2026-02-15T00:00:00Z' })), ['a', 'b']);
});

test('date range', () => {
  assert.deepEqual(ids(filterInvoices([...invoices], { from: '2026-02-01T00:00:00Z', to: '2026-03-31T00:00:00Z' })), ['b', 'c']);
});
