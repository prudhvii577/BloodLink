import React, { useState } from 'react';
import { Link } from 'react-router-dom';
import { useLoad } from '../../hooks/useLoad.js';
import { Wait, Failure, Empty } from '../common/Feedback.jsx';
import { EligibilityBanner } from './EligibilityBanner.jsx';
import { PageHead } from '../common/PageHead.jsx';
import { apiFetch } from '../../services/api.js';
import { buildQuery, units, formatDate } from '../../utils/format.js';

export function PledgeTable({ history = false }) {
  const data = useLoad('/api/pledges/' + buildQuery({ status: history ? 'donated' : 'pledged' }));
  const [error, setError] = useState(null), [busy, setBusy] = useState(null);
  async function withdraw(id) {
    setBusy(id);
    setError(null);
    try {
      await apiFetch(`/api/pledges/${id}/withdraw/`, { method: 'POST' });
      data.retry();
    } catch (e) {
      setError(e);
    } finally {
      setBusy(null);
    }
  }
  return <>
    <PageHead
      eyebrow="Donor account"
      title={history ? 'Donation history' : 'My pledges'}
      description={history ? 'Your completed donations and their original details.' : 'Manage your promises to donate.'}
    />
    <EligibilityBanner />
    {error && <Failure error={error} />}
    {data.loading
      ? <Wait />
      : data.error
        ? <Failure {...data} />
        : !data.data.length
          ? <Empty>
            {history ? 'No recorded donations yet.' : 'No live pledges yet.'}
          </Empty>
          : <div className="panel scroll">
            <table>
              <thead>
                <tr>
                  <th>Request</th>
                  <th>Hospital</th>
                  <th>Group</th>
                  <th>Units</th>
                  <th>
                    {history ? 'Donation date' : 'Action'}
                  </th>
                </tr>
              </thead>
              <tbody>
                {data.data.map(p => <tr key={p.id}>
                  <td>
                    {p.request
                      ? <Link to={`/requests/${p.request}`}>
                        {p.request_title}
                      </Link>
                      : p.request_title}
                  </td>
                  <td>
                    {p.hospital_name}
                  </td>
                  <td>
                    {p.blood_group}
                  </td>
                  <td>
                    {units(p.units)}
                  </td>
                  <td>
                    {history

                      ? formatDate(p.donated_at)

                      : <button

                        className="button secondary"

                        disabled={busy === p.id}

                        onClick={() => withdraw(p.id)}

                      >Withdraw</button>}
                  </td>
                </tr>)}
              </tbody>
            </table>
          </div>}
  </>
}
