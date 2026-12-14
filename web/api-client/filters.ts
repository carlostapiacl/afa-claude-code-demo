import type { Invoice } from './invoices';

export type InvoiceFilter = {
  status?: Invoice['status'];
  from?: string | Date;
  to?: string | Date;
};

const toTime = (value: string | Date): number =>
  value instanceof Date ? value.getTime() : Date.parse(value);

/**
 * Returns the invoices whose status matches `status` (when given) and whose
 * `issuedAt` falls within the inclusive range [from, to] (each bound only when given).
 */
export function filterInvoices(invoices: Invoice[], { status, from, to }: InvoiceFilter = {}): Invoice[] {
  const fromTime = from !== undefined ? toTime(from) : undefined;
  const toTimeValue = to !== undefined ? toTime(to) : undefined;

  return invoices.filter((invoice) => {
    if (status !== undefined && invoice.status !== status) return false;
    if (fromTime === undefined && toTimeValue === undefined) return true;

    const issued = Date.parse(invoice.issuedAt);
    if (Number.isNaN(issued)) return false;
    if (fromTime !== undefined && issued < fromTime) return false;
    if (toTimeValue !== undefined && issued > toTimeValue) return false;
    return true;
  });
}
