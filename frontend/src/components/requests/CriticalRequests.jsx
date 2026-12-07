import React, { useEffect } from 'react';
import { Link } from 'react-router-dom';
import { FiArrowRight, FiActivity, FiLock } from 'react-icons/fi';
import { useAuth } from '../../context/AuthContext.jsx';
import { useLoad } from '../../hooks/useLoad.js';
import { Wait, Failure } from '../common/Feedback.jsx';
import { buildQuery } from '../../utils/format.js';

export function CriticalRequests() {
  const { user, isUserLoaded } = useAuth();
  const load = useLoad(isUserLoaded ? '/api/requests/' + buildQuery({ is_critical: true, page_size: 6 }) : null);
  useEffect(() => {
    if (isUserLoaded) load.retry();
  }, [user?.id, user?.is_eligible, isUserLoaded]);
  return <section className="critical">
    <div className="section-title">
      <div>
        <div className="eyebrow">Priority network</div>
        <h2><FiActivity /> Critical – direct line</h2>
        <p>Urgent requests with hospital contact information.</p>
      </div>
    </div>
    {!isUserLoaded || load.loading
      ? <Wait />
      : load.error?.status === 401
        ? <div className="gate">
          <FiLock />
          <span>Log in as an eligible donor or hospital to see critical requests.</span>
          <Link className="button" to="/login">Log in</Link>
        </div>
        : load.error?.status === 403
          ? <div className="gate">
            <FiLock />
            <span>
              {load.error.message}
            </span>
          </div>
          : load.error
            ? <Failure {...load} />
            : <div className="critical-grid">
              {load.data?.results?.map(x => <Link

                className="critical-item"

                key={x.id}

                to={`/requests/${x.id}`}
              >
                <b>
                  {x.blood_group}
                </b>
                <span>
                  <strong>
                    {x.title}
                  </strong>
                  <small>{x.hospital_name} · {x.contact_phone}</small>
                </span>
                <FiArrowRight />
              </Link>)}
            </div>}
  </section>
}
