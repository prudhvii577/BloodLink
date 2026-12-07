import React, { useEffect, useRef, useState } from 'react';
import { Failure } from '../common/Feedback.jsx';
import { requestTransfer } from '../../services/exchangeApi.js';
import { units } from '../../utils/format.js';

export function TransferRequestForm({ stock, onSent, onCancel }) {
  const [quantity, setQuantity] = useState('0.5');
  const [reason, setReason] = useState('');
  const formRef = useRef(null);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);

  useEffect(() => {
    formRef.current?.scrollIntoView({ block: 'start', behavior: 'smooth' });
  }, [stock.id]);

  async function submit(event) {
    event.preventDefault();
    setBusy(true);
    setError(null);
    try {
      await requestTransfer({ stock_id: stock.id, units: quantity, reason });
      onSent();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <form ref={formRef} className="panel exchange-form" onSubmit={submit}>
      <h2>Request blood from {stock.hospital_name}</h2>
      <p>{stock.blood_group} · {stock.component} · {units(stock.units_available)} units available</p>
      <label>
        Units needed
        <input type="number" required min="0.5" max={stock.units_available} step="0.5"
          value={quantity} onChange={e => setQuantity(e.target.value)} />
      </label>
      <label>
        Reason (optional; no patient identifiers)
        <input value={reason} maxLength={250} placeholder="e.g. Stock replenishment"
          onChange={e => setReason(e.target.value)} />
      </label>
      <p className="muted">The supplying hospital must approve before stock is reserved.</p>
      {error && <Failure error={error} />}
      <div className="actions">
        <button className="button" disabled={busy}>{busy ? 'Sending…' : 'Send transfer request'}</button>
        <button type="button" className="button secondary" onClick={onCancel}>Cancel</button>
      </div>
    </form>
  );
}
