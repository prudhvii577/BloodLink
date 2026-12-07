import React from 'react';
import { FiDroplet, FiRefreshCw } from 'react-icons/fi';

export function Wait() {
  return <div className="notice"><span className="spinner" /> Loading BloodLink…</div>
}
export function Failure({ error, retry }) {
  return <div className="notice error">
    <strong>
      {error?.status === 404 ? 'Not found' : 'Unable to complete request'}
    </strong>
    <p>
      {error?.message}
    </p>
    {retry && <button className="button secondary" onClick={retry}><FiRefreshCw /> Retry</button>}
  </div>
}
export function Empty({ children }) {
  return <div className="notice">
    <FiDroplet size={28} />
    <h3>
      {children}
    </h3>
  </div>
}
