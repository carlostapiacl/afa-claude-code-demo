import { useState } from 'react';

type FilterValues = {
  status: 'all' | 'open' | 'paid';
  from: string;
  to: string;
};

type FiltersProps = {
  onChange: (filters: FilterValues) => void;
};

export function Filters({ onChange }: FiltersProps) {
  const [filters, setFilters] = useState<FilterValues>({
    status: 'all',
    from: '',
    to: '',
  });

  function updateFilters(changes: Partial<FilterValues>) {
    const nextFilters = { ...filters, ...changes };
    setFilters(nextFilters);
    onChange(nextFilters);
  }

  return (
    <>
      <label>
        Status
        <select
          value={filters.status}
          onChange={(event) =>
            updateFilters({ status: event.currentTarget.value as FilterValues['status'] })
          }
        >
          <option value="all">All</option>
          <option value="open">Open</option>
          <option value="paid">Paid</option>
        </select>
      </label>
      <label>
        From
        <input
          type="date"
          value={filters.from}
          onChange={(event) => updateFilters({ from: event.currentTarget.value })}
        />
      </label>
      <label>
        To
        <input
          type="date"
          value={filters.to}
          onChange={(event) => updateFilters({ to: event.currentTarget.value })}
        />
      </label>
    </>
  );
}
