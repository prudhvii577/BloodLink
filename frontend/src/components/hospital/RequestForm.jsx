import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext.jsx';
import { useLoad } from '../../hooks/useLoad.js';
import { Failure } from '../common/Feedback.jsx';
import { Choice } from '../common/Choice.jsx';
import { apiFetch } from '../../services/api.js';
import { groups, today } from '../../utils/format.js';

export function RequestForm({ item, onSaved, onCancel }) {
  const { user } = useAuth(), navigate = useNavigate();
  const comps = useLoad('/api/components/');
  const [v, setV] = useState(() => ({
    title: item?.title || '',
    city: item?.city || user.city || '',
    blood_group: item?.blood_group || '',
    component: item?.component || 'Whole Blood',
    urgency: item?.urgency || 'routine',
    units_needed: item?.units_needed || '1.00',
    needed_by: item?.needed_by || today(),
    imageUrl: item?.imageUrl || '',
    is_critical: item?.is_critical || false,
    contact_name: item?.contact_name || '',
    contact_phone: item?.contact_phone || '',
    ward: item?.ward || ''
  })), [err, setErr] = useState(null), [busy, setBusy] = useState(false);
  const set = (k, val) => setV(x => ({ ...x, [k]: val }));
  const field = (k, label, type = 'text', required = true, props = {}) => <label>
    {label}
    <input
      type={type}
      value={v[k]}
      required={required}
      onChange={e => set(k, e.target.value)}
      {...props}
    />
  </label>;
  async function submit(e) {
    e.preventDefault();
    setBusy(true);
    setErr(null);
    try {
      let body = { ...v };
      if (item) {
        body = Object.fromEntries(Object.entries(body).filter(([k, val]) => String(val) !== String(item[k] ?? '')));
      }
      const x = await apiFetch(item ? `/api/hospital/requests/${item.id}/` : '/api/hospital/requests/', { method: item ? 'PATCH' : 'POST', body });
      if (onSaved) onSaved(); else navigate(`/hospital/requests/${x.id}`);
    } catch (e) {
      setErr(e);
    } finally {
      setBusy(false);
    }
  }
  return <form className="panel requestform" onSubmit={submit}>
    <div className="formgrid">
      {field('title', 'Request title')}
      {field('city', 'City')}
      <Choice
        label="Blood group"
        value={v.blood_group}
        onChange={x => set('blood_group', x)}
        options={groups}
        all="Select group"
      />
      <Choice
        label="Component"
        value={v.component}
        onChange={x => set('component', x)}
        options={comps.data || ['Whole Blood']}
        all={null}
      />
      <Choice
        label="Urgency"
        value={v.urgency}
        onChange={x => set('urgency', x)}
        options={['routine', 'urgent', 'emergency']}
        all={null}
      />
      {field('units_needed', 'Units needed', 'number', true, { min: .5, step: .5 })}
      {field('needed_by', 'Needed by', 'date', true, { min: today() })}
      {field('imageUrl', 'Image URL (optional)', 'url', false)}
    </div>
    <label className="check"><input
      type="checkbox"
      checked={v.is_critical}
      onChange={e => set('is_critical', e.target.checked)}
    /> Critical – direct line</label>
    {v.is_critical && <div className="formgrid">
      {field('contact_name', 'Contact name')}
      {field('contact_phone', 'Contact phone', 'tel')}
      {field('ward', 'Ward')}
    </div>}
    {err && <Failure error={err} />}
    <div className="actions">
      <button className="button" disabled={busy}>
        {busy ? 'Saving…' : item ? 'Save changes' : 'Publish request'}
      </button>
      {onCancel && <button
        type="button"
        className="button secondary"
        onClick={onCancel}
      >Cancel edit</button>}
    </div>
  </form>
}
