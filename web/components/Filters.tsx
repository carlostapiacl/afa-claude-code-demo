import { useState } from 'react';

export type FilterStatus = 'all' | 'open' | 'paid';

export interface FilterValues {
  status: FilterStatus;
  from: string;
  to: string;
}

export interface FiltersProps {
  onChange: (values: FilterValues) => void;
}

export function Filters({ onChange }: FiltersProps) {
  const [values, setValues] = useState<FilterValues>({ status: 'all', from: '', to: '' });

  function update(patch: Partial<FilterValues>) {
    const next = { ...values, ...patch };
    setValues(next);
    onChange(next);
  }

  return (
    <div className="filters">
      <label>
        Status
        <select
          value={values.status}
          onChange={(e) => update({ status: e.target.value as FilterStatus })}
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
          value={values.from}
          onChange={(e) => update({ from: e.target.value })}
        />
      </label>
      <label>
        To
        <input
          type="date"
          value={values.to}
          onChange={(e) => update({ to: e.target.value })}
        />
      </label>
    </div>
  );
}
