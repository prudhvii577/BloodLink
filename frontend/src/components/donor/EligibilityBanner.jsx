import React from 'react';
import { FiCheckCircle } from 'react-icons/fi';
import { useAuth } from '../../context/AuthContext.jsx';
import { formatDate } from '../../utils/format.js';

export function EligibilityBanner() {
  const { user } = useAuth();
  if (user?.user_type !== 'donor') return null;
  return <div className={'eligibility ' + (user.is_eligible ? 'eligible' : 'ineligible')}>
    <FiCheckCircle size={23} />
    <div>
      <strong>
        {user.is_eligible ? 'You can give blood today.' : `You can give again on ${formatDate(user.next_eligible_on)}.`}
      </strong>
      <div>
        {user.is_eligible
          ? 'Your donation interval meets the demo rule. Final eligibility requires blood-bank screening.'
          : `${user.days_until_eligible} days to go until your next donation.`}
      </div>
    </div>
  </div>
}
