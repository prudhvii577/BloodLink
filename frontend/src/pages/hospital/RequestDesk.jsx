// Hospital workflow: matching donors, pledges, edits, and donation actions.
import React, { useState } from 'react';
import { Link, useParams } from 'react-router-dom';
import { FiHeart, FiUsers } from 'react-icons/fi';
import { useLoad } from '../../hooks/useLoad.js';
import { Wait, Failure, Empty } from '../../components/common/Feedback.jsx';
import { PageHead } from '../../components/common/PageHead.jsx';
import { Status } from '../../components/common/Status.jsx';
import { RequestForm } from '../../components/hospital/RequestForm.jsx';
import { apiFetch } from '../../services/api.js';
import { buildQuery, units, formatDate } from '../../utils/format.js';

export function RequestDesk() {
  const { id } = useParams();
  const [on, setOn] = useState(''), [err, setErr] = useState(null), [edit, setEdit] = useState(false), [busy, setBusy] = useState(false);
  const data = useLoad(`/api/hospital/requests/${id}/`), donors = useLoad(`/api/hospital/requests/${id}/donors/` + buildQuery({ on })), pledges = useLoad(`/api/hospital/requests/${id}/pledges/`);
  function reload() {
    data.retry();
    donors.retry();
    pledges.retry();
  }
  async function act(path, method = 'POST') {
    setBusy(true);
    setErr(null);
    try {
      await apiFetch(path, { method });
      reload();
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
    <Link className="back" to="/hospital/requests">← My requests</Link>
    <PageHead
      eyebrow="Request desk"
      title={x.title}
      description={`${x.blood_group} · ${x.component} · ${x.city}`}
      action={<Status value={x.status} />}
    />
    <div className="panel">
      <div className="actions">
        {['open', 'accepted'].includes(x.status) && <>
          <button className="button secondary" onClick={() => setEdit(!edit)}>Edit request</button>
          <button
            disabled={busy}
            className="button secondary"
            onClick={() => act(`/api/hospital/requests/${id}/cancel/`)}
          >Cancel request</button>
          <button
            disabled={busy}
            className="button secondary"
            onClick={() => act(`/api/hospital/requests/${id}/expire/`)}
          >Expire</button>
        </>}
        {x.status === 'donated' && <button
          disabled={busy}
          className="button"
          onClick={() => act(`/api/hospital/requests/${id}/close/`)}
        >Close request</button>}
        <span>{units(x.units_pledged)} / {units(x.units_needed)} units pledged · {x.needed_by}</span>
      </div>
      {err && <Failure error={err} />}
    </div>
    {edit && <RequestForm
      item={x}
      onSaved={() => {
        setEdit(false);
        reload();
      }}
      onCancel={() => setEdit(false)}
    />}
    <div className="two desk">
      <section className="panel">
        <h2><FiUsers /> Matching donors</h2>
        <p>Eligible and compatible donors in {x.city}, longest-rested first.</p>
        <label>Preview eligibility on another date<input
          type="date"
          value={on}
          onChange={e => setOn(e.target.value)}
        /></label>
        <button className="button secondary" onClick={() => setOn('')}>Use today</button>
        {donors.loading
          ? <Wait />
          : donors.error
            ? <Failure {...donors} />
            : !donors.data.length
              ? <Empty>No eligible matching donors.</Empty>
              : donors.data.map(d => <div className="donorrow" key={d.id}>
                <span className="mini-blood">
                  {d.blood_group}
                </span>
                <div>
                  <strong>
                    {d.name}
                  </strong>
                  <small>Last donation: {formatDate(d.last_donation)}</small>
                  <small>{d.phone || 'No phone'} · {d.email || 'No email'}</small>
                </div>
              </div>)}
      </section>
      <section className="panel">
        <h2><FiHeart /> Pledges</h2>
        <p>Record a donation only when it has actually been collected.</p>
        {pledges.loading
          ? <Wait />
          : pledges.error
            ? <Failure {...pledges} />
            : !pledges.data.length
              ? <Empty>No pledges yet.</Empty>
              : pledges.data.map(p => <div className="donorrow" key={p.id}>
                <span className="mini-blood">
                  {p.blood_group}
                </span>
                <div>
                  <strong>
                    {p.donor_name}
                  </strong>
                  <small>{units(p.units)} unit · <Status value={p.status} /></small>
                </div>
                {p.status === 'pledged' && ['accepted', 'donated'].includes(x.status) && <button

                  className="button"

                  disabled={busy}

                  onClick={() => act(`/api/hospital/pledges/${p.id}/donate/`)}

                >Donation recorded</button>}
              </div>)}
      </section>
    </div>
  </>
}
