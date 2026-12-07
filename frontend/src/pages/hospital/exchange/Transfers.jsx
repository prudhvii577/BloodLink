import React, { useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { PageHead } from '../../../components/common/PageHead.jsx';
import { Choice } from '../../../components/common/Choice.jsx';
import { Wait, Failure, Empty } from '../../../components/common/Feedback.jsx';
import { ExchangeNavigation } from '../../../components/exchange/ExchangeNavigation.jsx';
import { TransferCard } from '../../../components/exchange/TransferCard.jsx';
import { useLoad } from '../../../hooks/useLoad.js';
import { useAuth } from '../../../context/AuthContext.jsx';
import { transfersUrl, changeTransferStatus } from '../../../services/exchangeApi.js';

export function Transfers() {
  const { user } = useAuth();
  const [params, setParams] = useSearchParams();
  const direction = params.get('direction') || '';
  const [status, setStatus] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState(null);
  const [message, setMessage] = useState('');
  const transfers = useLoad(transfersUrl({ direction, status }));

  async function act(id, action) {
    setBusy(true);
    setError(null);
    setMessage('');
    try {
      const updated = await changeTransferStatus(id, action);
      setMessage(`Transfer #${id} is now ${updated.status}.`);
      transfers.retry();
    } catch (err) {
      setError(err);
    } finally {
      setBusy(false);
    }
  }

  return (
    <>
      <PageHead eyebrow="Hospital blood exchange" title="Transfer requests"
        description="Manage requests sent to you, requests you made, and completed transfer history." />
      <ExchangeNavigation />
      <section className="panel exchange-filters">
        <Choice label="Direction" value={direction}
          onChange={v => setParams(v ? { direction: v } : {})}
          options={[['incoming', 'Incoming requests — supply blood'], ['outgoing', 'Outgoing requests — receive blood']]}
          all="All requests" />
        <Choice label="Status" value={status} onChange={setStatus}
          options={['pending', 'approved', 'dispatched', 'completed', 'rejected', 'cancelled']} />
        <button className="button secondary" onClick={transfers.retry}>Refresh</button>
      </section>
      <p className="muted">Pending → Approved → Dispatched → Completed. Approval reserves stock; the receiving hospital confirms delivery.</p>
      {message && <p className="success" role="status">{message}</p>}
      {error && <Failure error={error} />}
      {transfers.loading ? <Wait /> : transfers.error ? <Failure {...transfers} /> :
        !transfers.data?.length ? <Empty>No transfers match these filters.</Empty> : (
          <div className="cards exchange-results">
            {transfers.data.map(transfer => (
              <TransferCard key={transfer.id} transfer={transfer} userId={user.id}
                busy={busy} onAction={act} />
            ))}
          </div>
        )}
    </>
  );
}
