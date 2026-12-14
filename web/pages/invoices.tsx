import { useEffect, useState, type ComponentProps } from 'react';
import { filterInvoices } from '../api-client/filters';
import { listInvoices, type Invoice } from '../api-client/invoices';
import { Filters } from '../components/Filters';

type FilterValues = Parameters<ComponentProps<typeof Filters>['onChange']>[0];

export default function InvoicesPage() {
  const [invoices, setInvoices] = useState<Invoice[] | null>(null);
  const [failed, setFailed] = useState(false);
  const [filters, setFilters] = useState<FilterValues>({
    status: 'all',
    from: '',
    to: '',
  });

  useEffect(() => {
    let active = true;
    listInvoices().then(
      (result) => { if (active) setInvoices(result); },
      () => { if (active) setFailed(true); },
    );
    return () => { active = false; };
  }, []);

  const visibleInvoices = filterInvoices(invoices ?? [], {
    status: filters.status === 'all' ? undefined : filters.status,
    from: filters.from || undefined,
    to: filters.to ? `${filters.to}T23:59:59.999Z` : undefined,
  });

  return (
    <main>
      <h1>Invoices</h1>
      <Filters onChange={setFilters} />
      {failed && <p role="alert">Could not load invoices.</p>}
      {!failed && invoices === null && <p role="status">Loading invoices…</p>}
      {invoices !== null && visibleInvoices.length === 0 && <p>No invoices found.</p>}
      {visibleInvoices.length > 0 && (
        <ul>
          {visibleInvoices.map(({ id, status, issuedAt }) => (
            <li key={id}>
              {id} · {status} · <time dateTime={issuedAt}>{issuedAt}</time>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
