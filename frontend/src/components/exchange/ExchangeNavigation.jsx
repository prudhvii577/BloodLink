import React from 'react';
import { NavLink } from 'react-router-dom';
import { FiDroplet, FiSearch, FiRepeat } from 'react-icons/fi';

export function ExchangeNavigation() {
  return (
    <>
      <div className="exchange-tabs" aria-label="Blood exchange pages">
        <NavLink end to="/hospital/exchange"><FiDroplet /> My inventory</NavLink>
        <NavLink to="/hospital/exchange/find"><FiSearch /> Find blood stock</NavLink>
        <NavLink to="/hospital/exchange/transfers"><FiRepeat /> Transfer requests</NavLink>
      </div>
      <p className="muted exchange-disclaimer">
        Educational stock-management demo. Actual transfers require verified facilities,
        clinical checks, and approved transport and storage procedures.
      </p>
    </>
  );
}
