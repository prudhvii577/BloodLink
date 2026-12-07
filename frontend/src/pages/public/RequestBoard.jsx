// The public board: filter state, API results, and pagination.
import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FiPlus } from 'react-icons/fi';
import { useAuth } from '../../context/AuthContext.jsx';
import { useLoad } from '../../hooks/useLoad.js';
import { Wait, Failure, Empty } from '../../components/common/Feedback.jsx';
import { EligibilityBanner } from '../../components/donor/EligibilityBanner.jsx';
import { RequestCard } from '../../components/requests/RequestCard.jsx';
import { CriticalRequests } from '../../components/requests/CriticalRequests.jsx';
import { Choice } from '../../components/common/Choice.jsx';
import { Hero } from '../../components/requests/Hero.jsx';
import { RequestFilters } from '../../components/requests/RequestFilters.jsx';
import { buildQuery } from '../../utils/format.js';

const initialFilters = {
  search: '',
  component: '',
  blood_group: '',
  city: '',
  urgency: '',
  status: '',
  min_units: '',
  ordering: '',
  compatible: false,
  page: 1
};
export function RequestBoard() {
  const { user, isUserLoaded } = useAuth();
  const [filters, setFilters] = useState(initialFilters);
  const update = (k, v) => setFilters(f => ({ ...f, [k]: v, page: k === 'page' ? v : 1 }));
  const comps = useLoad('/api/components/');
  const data = useLoad(isUserLoaded
    ? '/api/requests/' + buildQuery({ ...filters, compatible: user?.user_type === 'donor' && filters.compatible })
    : null);
  useEffect(() => {
    data.retry();
  }, [user?.id, user?.is_eligible]);
  return <>
    <Hero />
    <EligibilityBanner />
    <CriticalRequests />
    <div className="section-title">
      <div>
        <div className="eyebrow">Request board</div>
        <h2>Find blood requests</h2>
        <p>Browse requests by location, blood group and component.</p>
      </div>
      {user?.user_type === 'hospital' && <Link className="button" to="/hospital/requests/new"><FiPlus /> Post request</Link>}
    </div>
    <div className="board">
      <RequestFilters
        filters={filters}
        update={update}
        comps={comps}
        user={user}
        onClear={() => setFilters(initialFilters)}
      />
      <div>
        <div className="resultsbar">
          <strong>
            {data.data ? `${data.data.count} requests found` : 'Blood requests'}
          </strong>
          <Choice
            label="Sort by"
            value={filters.ordering}
            onChange={v => update('ordering', v)}
            all="Newest first"
            options={[['needed_by', 'Needed soonest'], ['-units_needed', 'Most units'], ['units_needed', 'Fewest units'], ['title', 'Title A–Z']]}
          />
        </div>
        {data.loading
          ? <Wait />
          : data.error
            ? <Failure {...data} />
            : !data.data?.results.length
              ? <Empty>No requests match these filters.</Empty>
              : <>
                <div className="cards">
                  {data.data.results.map(x => <RequestCard key={x.id} item={x} />)}
                </div>
                <div className="pager">
                  <button disabled={!data.data.previous} onClick={() => update('page', filters.page - 1)}>Previous</button>
                  <span>Page {filters.page} of {data.data.total_pages}</span>
                  <button disabled={!data.data.next} onClick={() => update('page', filters.page + 1)}>Next</button>
                </div>
              </>}
      </div>
    </div>
  </>
}
