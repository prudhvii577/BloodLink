// Controlled filter inputs. RequestBoard owns the filter state and sends it to Django.
import React from 'react';
import { FiSearch } from 'react-icons/fi';
import { Choice } from '../common/Choice.jsx';
import { groups } from '../../utils/format.js';

export function RequestFilters({ filters, update, comps, user, onClear }) {
  return <aside className="panel filters">
    <h3>Filters</h3>
    <label>Search<div className="search">
      <FiSearch />
      <input
        placeholder="Hospital or request"
        value={filters.search}
        onChange={e => update('search', e.target.value)}
      />
    </div></label>
    <Choice
      label="Component"
      value={filters.component}
      onChange={v => update('component', v)}
      options={comps.data || []}
    />
    {comps.error && <button onClick={comps.retry}>Retry components</button>}
    <Choice
      label="Blood group"
      value={filters.blood_group}
      onChange={v => update('blood_group', v)}
      options={groups}
    />
    <label>City<input
      placeholder="e.g. Hyderabad"
      value={filters.city}
      onChange={e => update('city', e.target.value)}
    /></label>
    <Choice
      label="Urgency"
      value={filters.urgency}
      onChange={v => update('urgency', v)}
      options={['routine', 'urgent', 'emergency']}
    />
    <Choice
      label="Status"
      value={filters.status}
      onChange={v => update('status', v)}
      options={['open', 'accepted', 'donated', 'closed', 'expired', 'cancelled']}
    />
    <Choice
      label="Minimum units"
      value={filters.min_units}
      onChange={v => update('min_units', v)}
      options={[[.5, '0.5 and up'], [1, '1 and up'], [2, '2 and up'], [3, '3 and up']]}
    />
    {user?.user_type === 'donor' && <label className="check"><input
      type="checkbox"
      checked={filters.compatible}
      onChange={e => update('compatible', e.target.checked)}
    /> Only requests I can give to</label>}
    <button className="button secondary" onClick={onClear}>Clear filters</button>
  </aside>;
}
