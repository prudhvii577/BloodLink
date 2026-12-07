// Reusable API loading, error and retry state for GET requests.
import { useState, useEffect } from 'react';
import { apiFetch } from '../services/api.js';

export function useLoad(path) {
  const [state, setState] = useState({ loading: true, data: null, error: null }), [attempt, setAttempt] = useState(0);
  useEffect(() => {
    let live = true;
    if (!path) {
      setState({ loading: false, data: null, error: null });
      return;
    }
    setState({ loading: true, data: null, error: null });
    apiFetch(path).then(data => live && setState({ loading: false, data, error: null })).catch(error => live && setState({ loading: false, data: null, error }));
    return () => {
      live = false;
    };
  }, [path, attempt]);
  return { ...state, retry: () => setAttempt(a => a + 1) };
}
