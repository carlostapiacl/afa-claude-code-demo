import { useMemo, useState } from 'react';
import { Filters, type FilterValues } from '../components/Filters';
import { filterInvoices, type InvoiceFilter } from '../api-client/filters';
import type { Invoice } from '../api-client/invoices';

export interface InvoicesPageProps {
  invoices?: Invoice[];
}

function toInvoiceFilter(values: FilterValues): InvoiceFilter {
  return {
    status: values.status === 'all' ? undefined : (values.status as Invoice['status']),
    from: values.from === '' ? undefined : values.from,
    // A date input gives "YYYY-MM-DD", which parses to the start of that day.
    // Extend it to the end of the day so the upper bound includes the whole day.
    to: values.to === '' ? undefined : `${values.to}T23:59:59.999Z`,
  };
}

export default function InvoicesPage({ invoices = [] }: InvoicesPageProps) {
  const [values, setValues] = useState<FilterValues>({ status: 'all', from: '', to: '' });

  const visible = useMemo(
    () => filterInvoices(invoices, toInvoiceFilter(values)),
    [invoices, values],
  );

  return (
    <main>
      <h1>Invoices</h1>
      <Filters onChange={setValues} />
      {visible.length === 0 ? (
        <p>No invoices match these filters.</p>
      ) : (
        <ul className="invoices">
          {visible.map((invoice, index) => (
            <li key={index}>
              <span className="invoice-status">{invoice.status}</span>{' '}
              <time dateTime={invoice.issuedAt}>{invoice.issuedAt}</time>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
