import React from 'react';
import { useAuth } from '../../context/AuthContext.jsx';
import { useLoad } from '../../hooks/useLoad.js';
import { Wait, Failure } from '../../components/common/Feedback.jsx';
import { PageHead } from '../../components/common/PageHead.jsx';
import { groups } from '../../utils/format.js';

export function Compatibility() {
  const data = useLoad('/api/compatibility/');
  const { user } = useAuth();
  return <>
    <PageHead
      eyebrow="Know your group"
      title="Blood compatibility"
      description="Explore the project's red-cell compatibility table. Actual compatibility varies by component and requires clinical testing."
    />
    {data.loading
      ? <Wait />
      : data.error
        ? <Failure {...data} />
        : <div className="panel scroll">
          <table className="matrix">
            <thead>
              <tr>

                <th>Donor ↓ / Recipient →</th>

                {groups.map(g => <th key={g}>

                  {g}

                </th>)}
              </tr>
            </thead>
            <tbody>
              {groups.map(g => <tr key={g} className={user?.blood_group === g ? 'highlight' : ''}>

                <th>

                  {g}

                </th>

                {groups.map(p => <td key={p} className={data.data.gives_to[g].includes(p) ? 'yes' : 'no'}>

                  {data.data.gives_to[g].includes(p) ? '✓' : '—'}

                </td>)}
              </tr>)}
            </tbody>
          </table>
          <p>✓ Compatible in the demo table · — Not compatible</p>
        </div>}
  </>
}
