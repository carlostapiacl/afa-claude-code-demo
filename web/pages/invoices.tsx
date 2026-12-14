import React, { useMemo, useState } from "react";
import { Filters, type FilterValues } from "../components/Filters";
import { filterInvoices, type InvoiceFilter } from "../api-client/filters";
import type { Invoice } from "../api-client/invoices";

export interface InvoicesPageProps {
  invoices?: Invoice[];
}

const INITIAL_VALUES: FilterValues = { status: "all", from: "", to: "" };

function toInvoiceFilter(values: FilterValues): InvoiceFilter {
  return {
    status: values.status === "all" ? undefined : (values.status as Invoice["status"]),
    from: values.from === "" ? undefined : values.from,
    to: values.to === "" ? undefined : values.to,
  };
}

export default function InvoicesPage({ invoices = [] }: InvoicesPageProps) {
  const [values, setValues] = useState<FilterValues>(INITIAL_VALUES);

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
            <li key={`${invoice.issuedAt}-${index}`}>
              <span className="invoice-status">{invoice.status}</span>{" "}
              <time dateTime={invoice.issuedAt}>{invoice.issuedAt}</time>
            </li>
          ))}
        </ul>
      )}
    </main>
  );
}
