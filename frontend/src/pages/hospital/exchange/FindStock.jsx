import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { FiMapPin } from 'react-icons/fi';
import { PageHead } from '../../../components/common/PageHead.jsx';
import { Choice } from '../../../components/common/Choice.jsx';
import { Wait, Failure, Empty } from '../../../components/common/Feedback.jsx';
import { ExchangeNavigation } from '../../../components/exchange/ExchangeNavigation.jsx';
import { TransferRequestForm } from '../../../components/exchange/TransferRequestForm.jsx';
import { useLoad } from '../../../hooks/useLoad.js';
import { stockSearchUrl } from '../../../services/exchangeApi.js';
import { groups, units } from '../../../utils/format.js';

const initialFilters = { blood_group: '', component: '', city: '' };

export function FindStock() {
  const [filters, setFilters] = useState(initialFilters);
  const [selected, setSelected] = useState(null);
  const navigate = useNavigate();
  const results = useLoad(stockSearchUrl(filters));
  const components = useLoad('/api/components/');

  function update(key, value) {
    setSelected(null);
    setFilters(old => ({ ...old, [key]: value }));
  }

  return (
    <>
      <PageHead eyebrow="Hospital blood exchange" title="Find blood stock"
        description="Search available blood components at other hospitals and request a transfer." />
      <ExchangeNavigation />
      <section className="panel exchange-filters">
        <Choice label="Blood group" value={filters.blood_group}
          onChange={v => update('blood_group', v)} options={groups} />
        <Choice label="Component" value={filters.component}
          onChange={v => update('component', v)} options={components.data || []} />
        <label>City<input placeholder="e.g. Hyderabad" value={filters.city}
          onChange={e => update('city', e.target.value)} /></label>
        <button className="button secondary" onClick={() => {
          setFilters(initialFilters); setSelected(null); results.retry();
        }}>Clear filters</button>
      </section>
      {components.error && <Failure {...components} />}
      {selected && <TransferRequestForm key={selected.id} stock={selected}
        onCancel={() => setSelected(null)}
        onSent={() => navigate('/hospital/exchange/transfers?direction=outgoing')} />}
      {results.loading ? <Wait /> : results.error ? <Failure {...results} /> :
        !results.data?.length ? <Empty>No available stock matches your search.</Empty> : (
          <div className="hospitalcards cards exchange-results">
            {results.data.map(stock => (
              <article className="panel stock-card" key={stock.id}>
                <div className="stock-card-heading">
                  <span className="mini-blood">{stock.blood_group}</span>
                  <span className="badge open">Available</span>
                </div>
                <h3>{stock.hospital_name}</h3>
                <p className="muted"><FiMapPin /> {stock.city}</p>
                <p>{stock.component}</p>
                <strong className="stock-quantity">{units(stock.units_available)} units</strong>
                <button className="button" onClick={() => setSelected(stock)}>Request blood</button>
              </article>
            ))}
          </div>
        )}
    </>
  );
}
