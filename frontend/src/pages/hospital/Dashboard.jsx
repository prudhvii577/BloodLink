// Display dashboard numbers calculated by the backend.
import React from 'react';
import { Link } from 'react-router-dom';
import { FiPlus } from 'react-icons/fi';
import { useAuth } from '../../context/AuthContext.jsx';
import { useLoad } from '../../hooks/useLoad.js';
import { Wait, Failure } from '../../components/common/Feedback.jsx';
import { PageHead } from '../../components/common/PageHead.jsx';
import { formatDate } from '../../utils/format.js';

const tiles = [['total_requests', 'Total requests'], ['open_requests', 'Open'], ['accepted_requests', 'Accepted'], ['donated_requests', 'Donated'], ['closed_requests', 'Closed'], ['expired_requests', 'Expired'], ['cancelled_requests', 'Cancelled'], ['donors_reached', 'Donors reached'], ['units_donated', 'Units donated'], ['avg_hours_to_first_acceptance', 'Avg. hours to first acceptance']];
export function Dashboard() {
  const { user } = useAuth();
  const data = useLoad('/api/hospital/dashboard/');
  if (data.loading) return <Wait />;
  if (data.error) return <Failure {...data} />;
  const x = data.data, max = Math.max(1, ...x.daily_activity.flatMap(d => [d.posted, d.accepted]));
  return <>
    <PageHead
      eyebrow="Hospital dashboard"
      title={user.hospital_name}
      description="Monitor your blood requests and donor engagement."
      action={<Link className="button" to="/hospital/requests/new"><FiPlus /> Post request</Link>}
    />
    <section className="panel exchange-section">
      <h2>Blood exchange</h2>
      <p>Maintain your hospital's blood stock, find available units at other hospitals,
        and manage inter-hospital transfers.</p>
      <Link className="button" to="/hospital/exchange">Open blood exchange</Link>
    </section>
    <div className="tiles">
      {tiles.map(([k, t]) => <div className="panel tile" key={k}>
        <span>
          {t}
        </span>
        <strong>
          {x[k]}
        </strong>
      </div>)}
    </div>
    <div className="panel chart">
      <h2>Requests posted vs. accepted</h2>
      <p>Last seven days · <span className="legend posted" /> Posted <span className="legend accepted" /> Accepted</p>
      <div className="bars">
        {x.daily_activity.map(d => <div className="barcol" key={d.date}>
          <div className="barpair">
            <div
              className="posted"
              style={{ height: `${d.posted / max * 100}%` }}
              title={`${d.posted} posted`}
            >
              {d.posted || ''}
            </div>
            <div
              className="accepted"
              style={{ height: `${d.accepted / max * 100}%` }}
              title={`${d.accepted} accepted`}
            >
              {d.accepted || ''}
            </div>
          </div>
          <small>
            {formatDate(d.date).split(' ').slice(0, 2).join(' ')}
          </small>
        </div>)}
      </div>
    </div>
    <div className="three">
      {[['Status breakdown', x.status_breakdown], ['Components', x.components], ['Blood groups', x.blood_groups]].map(([title, vals]) => <section className="panel breakdown" key={title}>
        <h2>
          {title}
        </h2>
        {Object.entries(vals).map(([k, v]) => <div key={k}>
          <span>
            {k}
          </span>
          <strong>
            {v}
          </strong>
        </div>)}
      </section>)}
    </div>
  </>
}
