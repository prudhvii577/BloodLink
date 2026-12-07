import React from 'react';
import { useAuth } from '../../context/AuthContext.jsx';
import { EligibilityBanner } from '../../components/donor/EligibilityBanner.jsx';
import { PageHead } from '../../components/common/PageHead.jsx';
import { formatDate } from '../../utils/format.js';

export function Profile() {
  const { user, refresh } = useAuth();
  return <>
    <PageHead
      eyebrow="Account"
      title="My profile"
      description="Your BloodLink registration and donation information."
    />
    <EligibilityBanner />
    <section className="panel profile">
      <h2>
        {user.username}
      </h2>
      {Object.entries({
        Role: user.user_type,
        City: user.city,
        'Blood group': user.blood_group,
        'Hospital': user.hospital_name,
        Email: user.email,
        Phone: user.phone,
        'Last donation': user.user_type === 'donor' ? formatDate(user.last_donation) : ''
      }).filter(([, v]) => v).map(([k, v]) => <div key={k}>
        <span>
          {k}
        </span>
        <strong>
          {v}
        </strong>
      </div>)}
      <button className="button secondary" onClick={refresh}>Refresh profile</button>
    </section>
  </>
}
