import type { Invoice } from './invoices';

export type InvoiceFilter = {
  status?: Invoice['status'];
  /** Inclusive lower bound on issuedAt (ISO string or Date). */
  from?: string | Date;
  /** Inclusive upper bound on issuedAt (ISO string or Date). */
  to?: string | Date;
};

function toTime(value: string | Date): number {
  return value instanceof Date ? value.getTime() : Date.parse(value);
}

/**
 * Returns the invoices whose status matches `status` (when given) and whose
 * issuedAt falls within [from, to] (each bound applied only when given).
 */
export function filterInvoices(
  invoices: Invoice[],
  { status, from, to }: InvoiceFilter = {},
): Invoice[] {
  const fromTime = from !== undefined ? toTime(from) : undefined;
  const toTimeBound = to !== undefined ? toTime(to) : undefined;

  return invoices.filter((invoice) => {
    if (status !== undefined && invoice.status !== status) return false;
    if (fromTime === undefined && toTimeBound === undefined) return true;

    const issued = Date.parse(invoice.issuedAt);
    if (Number.isNaN(issued)) return false;
    if (fromTime !== undefined && issued < fromTime) return false;
    if (toTimeBound !== undefined && issued >= toTimeBound) return false;
    return true;
  });
}
