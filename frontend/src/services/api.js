// The only module that knows the API base URL, token cookies, and fetch.
import Cookies from 'js-cookie';
export const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000';
export const apiUrl = path => `${BASE_URL}${path}`;
export const getAccessToken = () => Cookies.get('jwt_token');
export const getRefreshToken = () => Cookies.get('refresh_token');
export function saveTokens({ access, refresh }) {
  Cookies.set('jwt_token', access, { expires: 30, sameSite: 'Lax' });
  Cookies.set('refresh_token', refresh, { expires: 30, sameSite: 'Lax' });
}
export function clearTokens() {
  Cookies.remove('jwt_token');
  Cookies.remove('refresh_token');
}
export function errorText(data) {
  if (typeof data === 'string') return data;
  if (data?.detail) return String(data.detail);
  return Object.entries(data || {}).map(([k, v]) => `${k.replaceAll('_', ' ')}: ${Array.isArray(v) ? v.join(', ') : typeof v === 'object' ? JSON.stringify(v) : v}`).join(' • ') || 'Something went wrong.';
}
export async function apiFetch(path, options = {}) {
  const headers = { 'Content-Type': 'application/json', ...options.headers };
  const token = getAccessToken();
  if (token) headers.Authorization = `Bearer ${token}`;
  let res;
  try {
    res = await fetch(apiUrl(path), { ...options, headers, body: options.body === undefined ? undefined : JSON.stringify(options.body) });
  } catch {
    throw Object.assign(new Error('Cannot connect to BloodLink. Check the backend and retry.'), { status: 0 });
  }
  const data = [204, 205].includes(res.status) ? null : await res.json().catch(() => null);
  if (!res.ok) throw Object.assign(new Error(errorText(data) || res.statusText), { status: res.status, data });
  return data;
}
