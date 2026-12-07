// Full request details and the donor pledge action.
import React, { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { FiHeart } from 'react-icons/fi';
import { useAuth } from '../../context/AuthContext.jsx';
import { useLoad } from '../../hooks/useLoad.js';
import { Wait, Failure } from '../../components/common/Feedback.jsx';
import { EligibilityBanner } from '../../components/donor/EligibilityBanner.jsx';
import { PageHead } from '../../components/common/PageHead.jsx';
import { RequestCard } from '../../components/requests/RequestCard.jsx';
import { apiFetch } from '../../services/api.js';
import { formatDate } from '../../utils/format.js';

export function RequestDetail() {
  const { id } = useParams(), { user, refresh } = useAuth();
  const data = useLoad(`/api/requests/${id}/`);
  const [message, setMessage] = useState(''), [err, setErr] = useState(null), [busy, setBusy] = useState(false);
  async function pledge() {
    setBusy(true);
    setErr(null);
    try {
      await apiFetch('/api/pledges/', { method: 'POST', body: { request: Number(id) } });
      setMessage('Pledge recorded. Please coordinate with the hospital.');
      data.retry();
      await refresh();
    } catch (e) {
      setErr(e);
    } finally {
      setBusy(false);
    }
  }
  if (data.loading) return <Wait />;
  if (data.error) return <Failure {...data} />;
  const x = data.data;
  return <>
    <Link className="back" to="/requests">← Back to requests</Link>
    <PageHead
      eyebrow="Blood request"
      title={x.title}
      description={`${x.hospital_name} · ${x.city}`}
    />
    <EligibilityBanner />
    <div className="two">
      <RequestCard item={x} showLink={false} />
      <section className="panel">
        <h2>Make a difference</h2>
        <p>Blood group: <strong>
          {x.blood_group}
        </strong> · {x.component}</p>
        <p>Required by {formatDate(x.needed_by)}.</p>
        {user?.user_type === 'donor'
          ? <>
            <p>
              {!user.is_eligible
                ? 'You are not yet eligible under the demo interval.'
                : x.can_give
                  ? 'Your blood group matches the project compatibility table.'
                  : 'Your blood group is not compatible with this request.'}
            </p>
            <button
              className="button"
              disabled={busy || !user.is_eligible || !x.can_give || !['open', 'accepted'].includes(x.status)}
              onClick={pledge}
            ><FiHeart /> I can give</button>
            {message && <p className="success">{message} <Link to="/pledges">My pledges</Link></p>}
            {err && <Failure error={err} />}
          </>
          : !user
            ? <Link className="button" to="/login">Log in to pledge</Link>
            : <p>Donors can pledge. Hospitals manage their requests from the request desk.</p>}
        <p className="muted">A pledge is a promise, not a confirmed donation. Clinical screening is required.</p>
      </section>
    </div>
  </>
}
