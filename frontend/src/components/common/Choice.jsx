import React from 'react';

export function Choice({ label, value, onChange, options, all = 'All' }) {
  return <label>
    {label}
    <select aria-label={label} value={value} onChange={e => onChange(e.target.value)}>
      {all !== null && <option value="">
        {all}
      </option>}
      {options.map(x => {
        const [v, t] = Array.isArray(x) ? x : [x, x];
        return <option key={v} value={v}>
          {t}
        </option>
      })}
    </select>
  </label>
}
