// Shared display helpers and URL encoding; eligibility is computed only by Django.
export const groups = ['O-', 'O+', 'A-', 'A+', 'B-', 'B+', 'AB-', 'AB+'];
export const buildQuery = values => {
  const p = new URLSearchParams();
  Object.entries(values).forEach(([k, v]) => {
    if (v !== '' && v !== undefined && v !== null && v !== false) p.set(k, String(v));
  });
  return p.size ? `?${p}` : '';
};
export const units = v => Number(v || 0).toLocaleString('en-IN', { maximumFractionDigits: 2 });
export const formatDate = v => v
  ? new Date(v.length === 10 ? v + 'T12:00:00' : v).toLocaleDateString('en-IN', { day: 'numeric', month: 'short', year: 'numeric' })
  : 'Never';
export const today = () => {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
};
