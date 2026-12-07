import React, { useEffect, useRef, useState } from 'react';
import { Choice } from '../common/Choice.jsx';
import { Failure } from '../common/Feedback.jsx';
import { groups } from '../../utils/format.js';
import { saveStock } from '../../services/exchangeApi.js';

export function StockForm({ components, selected, onSaved, onCancel }) {
  const [values, setValues] = useState({
    blood_group: selected?.blood_group || groups[0],
    component: selected?.component || 'Whole Blood',
    units_on_hand: selected?.units_on_hand || '0',
  });
  const formRef = useRef(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const update = (key, value) => setValues(old => ({ ...old, [key]: value }));

  useEffect(() => {
    if (selected) formRef.current?.scrollIntoView({ block: 'start', behavior: 'smooth' });
  }, [selected]);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await saveStock(values);
      onSaved();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form ref={formRef} className="panel exchange-form" onSubmit={submit}>
      <h2>{selected ? 'Update stock' : 'Add or set stock'}</h2>
      <p className="muted">Enter the total physical units currently held, including reserved units. This sets the quantity; it does not add to the previous quantity.</p>
      {!selected ? (
        <div className="formgrid">
          <Choice label="Blood group" value={values.blood_group}
            onChange={v => update('blood_group', v)} options={groups} all={null} />
          <Choice label="Component" value={values.component}
            onChange={v => update('component', v)} options={components} all={null} />
        </div>
      ) : <p><strong>{selected.blood_group} · {selected.component}</strong></p>}
      <label>
        Total units on hand
        <input type="number" required min={selected?.units_reserved || 0}
          max="9999999.5" step="0.5" value={values.units_on_hand}
          onChange={e => update('units_on_hand', e.target.value)} />
      </label>
      {selected && <p className="muted">{selected.units_reserved} units reserved for approved transfers.</p>}
      {error && <Failure error={error} />}
      <div className="actions">
        <button className="button" disabled={busy}>{busy ? 'Saving…' : 'Save inventory'}</button>
        {selected && <button type="button" className="button secondary" onClick={onCancel}>Cancel edit</button>}
      </div>
    </form>
  );
}
