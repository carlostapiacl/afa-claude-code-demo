import type { Invoice } from './invoices';

type InvoiceFilters = {
  status?: Invoice['status'];
  from?: string;
  to?: string;
};

export function filterInvoices(
  invoices: readonly Invoice[],
  { status, from, to }: InvoiceFilters,
): Invoice[] {
  const start = from === undefined ? undefined : Date.parse(from);
  const end = to === undefined ? undefined : Date.parse(to);

  return invoices.filter((invoice) => {
    if (status !== undefined && invoice.status !== status) return false;
    if (start === undefined && end === undefined) return true;

    const issuedAt = Date.parse(invoice.issuedAt);
    return (start === undefined || issuedAt >= start) &&
      (end === undefined || issuedAt <= end);
  });
}
