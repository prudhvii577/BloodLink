// Wait for authentication to load before enforcing account permissions.
import React from 'react';
import { Navigate } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';
import { Wait, Failure } from '../components/common/Feedback.jsx';

export function ProtectedRoute({ role, children }) {
  const { user, isUserLoaded, authError, refresh } = useAuth();
  if (!isUserLoaded) return <Wait />;
  if (authError) return <Failure error={authError} retry={refresh} />;
  if (!user) return <Navigate to="/login" replace />;
  if (role && user.user_type !== role) return <Navigate to="/not-found" replace />;
  return children;
}
