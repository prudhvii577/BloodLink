// Reusable request summary. Detail pages set showLink=false because the user is already there.
import React from 'react';
import { Link } from 'react-router-dom';
import { FiDroplet, FiMapPin, FiCalendar, FiArrowRight, FiPhone } from 'react-icons/fi';
import { Status } from '../common/Status.jsx';
import { units, formatDate } from '../../utils/format.js';

export function RequestCard({ item, hospital = false, showLink = true }) {
  const need = Number(item.units_needed), pledged = Number(item.units_pledged);
  return <article className="request-card">
    <div className="cardtop">
      {(item.imageUrl || item.image_url)
        ? <img
          src={item.imageUrl || item.image_url}
          alt=""
          onError={e => {
            e.currentTarget.style.display = 'none';
          }}
        />
        : null}
      <div className="cardart">
        <FiDroplet />
      </div>
      <span className="bloodbadge">
        {item.blood_group}
      </span>
      <Status value={item.urgency} />
    </div>
    <div className="cardbody">
      <div className="meta">
        <span>
          {item.component}
        </span>
        {item.is_critical && <span className="critical-label">DIRECT LINE</span>}
      </div>
      <h3>
        {item.title}
      </h3>
      <p className="hospitalname">
        {item.hospital_name}
      </p>
      <div className="details">
        <span><FiMapPin /> {item.city}</span>
        <span><FiCalendar /> {formatDate(item.needed_by)}</span>
      </div>
      <div className="progress-label">
        <span><b>
          {units(pledged)}
        </b> of {units(need)} units pledged</span>
        <Status value={item.status} />
      </div>
      <div className="progress">
        <div style={{ width: `${Math.min(100, need ? pledged / need * 100 : 0)}%` }} />
      </div>
      {item.is_critical && item.contact_phone && <div className="contact"><FiPhone /> {item.contact_name} · {item.contact_phone} · {item.ward}</div>}
      {hospital && <p>{item.pledge_count} live pledges · {item.donated_count} donations</p>}
      {showLink && <Link className="cardlink" to={hospital ? `/hospital/requests/${item.id}` : `/requests/${item.id}`}>{hospital ? 'Open request desk' : 'View request'} <FiArrowRight /></Link>}
    </div>
  </article>
}
