// Load the authenticated profile once and expose it to every screen.
import React, { useState, useEffect, useContext, createContext, useCallback } from 'react';
import { apiFetch, getAccessToken, clearTokens } from '../services/api.js';

const Auth = createContext();
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null), [isUserLoaded, setLoaded] = useState(false), [authError, setAuthError] = useState(null);
  const refresh = useCallback(async () => {
    setAuthError(null);
    if (!getAccessToken()) {
      setUser(null);
      setLoaded(true);
      return null;
    }
    try {
      const u = await apiFetch('/api/users/profile/');
      setUser(u);
      return u;
    } catch (e) {
      if (e.status === 401) {
        clearTokens();
        setUser(null);
      } else setAuthError(e);
      return null;
    } finally {
      setLoaded(true);
    }
  }, []);
  useEffect(() => {
    refresh();
  }, [refresh]);
  return <Auth.Provider value={{ user, isUserLoaded, authError, refresh, setUser }}>
    {children}
  </Auth.Provider>
}
export const useAuth = () => useContext(Auth);
