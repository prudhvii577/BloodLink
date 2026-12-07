// All blood-exchange endpoints in one place.
import { apiFetch } from './api.js';
import { buildQuery } from '../utils/format.js';

export const inventoryUrl = '/api/hospital/inventory/';
export const stockSearchUrl = filters => '/api/hospital/stock-search/' + buildQuery(filters);
export const transfersUrl = filters => '/api/hospital/transfers/' + buildQuery(filters);

export function saveStock(values) {
  return apiFetch(inventoryUrl, { method: 'POST', body: values });
}

export function requestTransfer(values) {
  return apiFetch('/api/hospital/transfers/', { method: 'POST', body: values });
}

export function changeTransferStatus(id, action) {
  return apiFetch(`/api/hospital/transfers/${id}/${action}/`, { method: 'POST' });
}
