import React from 'react';
import { Link } from 'react-router-dom';
import { FiPlus } from 'react-icons/fi';
import { useLoad } from '../../hooks/useLoad.js';
import { Wait, Failure, Empty } from '../../components/common/Feedback.jsx';
import { PageHead } from '../../components/common/PageHead.jsx';
import { RequestCard } from '../../components/requests/RequestCard.jsx';

export function HospitalRequests() {
  const data = useLoad('/api/hospital/requests/');
  return <>
    <PageHead
      eyebrow="Hospital workspace"
      title="My requests"
      description="Manage the requests posted by your hospital."
      action={<Link className="button" to="/hospital/requests/new"><FiPlus /> Post request</Link>}
    />
    {data.loading
      ? <Wait />
      : data.error
        ? <Failure {...data} />
        : !data.data.length
          ? <Empty>No hospital requests yet.</Empty>
          : <div className="cards hospitalcards">
            {data.data.map(x => <RequestCard
              key={x.id}
              item={x}
              hospital
            />)}
          </div>}
  </>
}
