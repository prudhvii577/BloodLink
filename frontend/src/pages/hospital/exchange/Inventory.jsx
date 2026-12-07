import React, { useState } from 'react';
import { PageHead } from '../../../components/common/PageHead.jsx';
import { Wait, Failure, Empty } from '../../../components/common/Feedback.jsx';
import { ExchangeNavigation } from '../../../components/exchange/ExchangeNavigation.jsx';
import { StockForm } from '../../../components/exchange/StockForm.jsx';
import { useLoad } from '../../../hooks/useLoad.js';
import { inventoryUrl } from '../../../services/exchangeApi.js';
import { units } from '../../../utils/format.js';

export function Inventory() {
  const inventory = useLoad(inventoryUrl);
  const components = useLoad('/api/components/');
  const [selected, setSelected] = useState(null);
  const [formVersion, setFormVersion] = useState(0);
  const [message, setMessage] = useState('');

  function saved() {
    setMessage('Inventory saved successfully.');
    setSelected(null);
    setFormVersion(v => v + 1);
    inventory.retry();
  }

  return (
    <>
      <PageHead eyebrow="Hospital blood exchange" title="My blood inventory"
        description="Maintain your stock and track units reserved for other hospitals." />
      <ExchangeNavigation />
      {message && <p className="success" role="status">{message}</p>}
      {components.error ? <Failure {...components} /> : components.loading ? <Wait /> :
        <StockForm key={`${selected?.id || 'new'}-${formVersion}`}
          components={components.data || []} selected={selected} onSaved={saved}
          onCancel={() => setSelected(null)} />}
      <section className="panel exchange-section">
        <h2>Current inventory</h2>
        <p className="muted">Available = on hand − reserved. Dispatching removes stock; receiving adds stock.</p>
        {inventory.loading ? <Wait /> : inventory.error ? <Failure {...inventory} /> :
          !inventory.data?.length ? <Empty>No stock recorded yet.</Empty> : (
            <div className="scroll">
              <table>
                <thead><tr>
                  <th>Group</th><th>Component</th><th>On hand</th>
                  <th>Reserved</th><th>Available</th><th>Action</th>
                </tr></thead>
                <tbody>
                  {inventory.data.map(stock => (
                    <tr key={stock.id}>
                      <td><span className="mini-blood">{stock.blood_group}</span></td>
                      <td>{stock.component}</td>
                      <td>{units(stock.units_on_hand)}</td>
                      <td>{units(stock.units_reserved)}</td>
                      <td><strong>{units(stock.units_available)}</strong></td>
                      <td><button className="button secondary"
                        onClick={() => { setSelected(stock); setMessage(''); setFormVersion(v => v + 1); }}>
                        Edit
                      </button></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
      </section>
    </>
  );
}
