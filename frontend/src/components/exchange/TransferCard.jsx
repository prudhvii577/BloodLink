import React from 'react';
import { formatDate, units } from '../../utils/format.js';

const statusText = {
  pending: 'Awaiting supplying hospital approval',
  approved: 'Stock reserved; awaiting dispatch',
  dispatched: 'In transit; awaiting receipt',
  completed: 'Received and added to inventory',
  rejected: 'Request declined by supplying hospital',
  cancelled: 'Request cancelled',
};

export function TransferCard({ transfer, userId, busy, onAction }) {
  const supplier = transfer.sender === userId;
  const requester = transfer.receiver === userId;
  const status = transfer.status;
  const actions = [];
  if (supplier && status === 'pending') {
    actions.push(['approve', 'Approve'], ['reject', 'Reject']);
  }
  if (supplier && status === 'approved') actions.push(['dispatch', 'Mark dispatched']);
  if (requester && status === 'dispatched') actions.push(['receive', 'Confirm receipt']);
  if (requester && ['pending', 'approved'].includes(status)) actions.push(['cancel', 'Cancel request']);

  return (
    <article className="panel exchange-transfer">
      <div className="stock-card-heading">
        <div><span className="mini-blood">{transfer.blood_group}</span> <strong>{units(transfer.units)} units · {transfer.component}</strong></div>
        <span className={`badge transfer-${status}`}>{status}</span>
      </div>
      <h3>Transfer #{transfer.id}</h3>
      <div className="transfer-parties">
        <div><small>Supplying hospital</small><strong>{transfer.sender_name}</strong><span>{transfer.sender_city}</span></div>
        <span aria-hidden="true">→</span>
        <div><small>Receiving hospital</small><strong>{transfer.receiver_name}</strong><span>{transfer.receiver_city}</span></div>
      </div>
      {transfer.reason && <p>{transfer.reason}</p>}
      <p className="muted">{statusText[status]} · Updated {formatDate(transfer.updated_at)}</p>
      <div className="actions">
        {actions.map(([action, label]) => (
          <button key={action} className={['reject', 'cancel'].includes(action) ? 'button secondary' : 'button'}
            disabled={busy} onClick={() => onAction(transfer.id, action)}>
            {label}
          </button>
        ))}
      </div>
    </article>
  );
}
