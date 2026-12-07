import React from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext.jsx';
import { Layout } from './components/layout/Layout.jsx';
import { ProtectedRoute } from './routes/ProtectedRoute.jsx';
import { RequestBoard } from './pages/public/RequestBoard.jsx';
import { RequestDetail } from './pages/public/RequestDetail.jsx';
import { Compatibility } from './pages/public/Compatibility.jsx';
import { Profile } from './pages/account/Profile.jsx';
import { HospitalRequests } from './pages/hospital/HospitalRequests.jsx';
import { NewRequest } from './pages/hospital/NewRequest.jsx';
import { RequestDesk } from './pages/hospital/RequestDesk.jsx';
import { Dashboard } from './pages/hospital/Dashboard.jsx';
import { Login } from './pages/auth/Login.jsx';
import { Register } from './pages/auth/Register.jsx';
import { MyPledges } from './pages/donor/MyPledges.jsx';
import { DonationHistory } from './pages/donor/DonationHistory.jsx';
import { NotFound } from './pages/public/NotFound.jsx';

import { Inventory } from './pages/hospital/exchange/Inventory.jsx';
import { FindStock } from './pages/hospital/exchange/FindStock.jsx';
import { Transfers } from './pages/hospital/exchange/Transfers.jsx';

export function App() {
  return <AuthProvider>
    <Layout>
      <Routes>
        <Route path="/" element={<Navigate to="/requests" replace />} />
        <Route path="/requests" element={<RequestBoard />} />
        <Route path="/requests/:id" element={<RequestDetail />} />
        <Route path="/compatibility" element={<Compatibility />} />
        <Route path="/login" element={<Login />} />
        <Route path="/register" element={<Register />} />
        <Route path="/pledges" element={<ProtectedRoute role="donor">
          <MyPledges />
        </ProtectedRoute>} />
        <Route path="/pledges/history" element={<ProtectedRoute role="donor">
          <DonationHistory />
        </ProtectedRoute>} />
        <Route path="/profile" element={<ProtectedRoute>
          <Profile />
        </ProtectedRoute>} />
        <Route path="/hospital" element={<ProtectedRoute role="hospital">
          <Dashboard />
        </ProtectedRoute>} />
        <Route path="/hospital/requests" element={<ProtectedRoute role="hospital">
          <HospitalRequests />
        </ProtectedRoute>} />
        <Route path="/hospital/requests/new" element={<ProtectedRoute role="hospital">
          <NewRequest />
        </ProtectedRoute>} />
        <Route path="/hospital/requests/:id" element={<ProtectedRoute role="hospital">
          <RequestDesk />
        </ProtectedRoute>} />
        <Route path="/hospital/exchange" element={<ProtectedRoute role="hospital">
          <Inventory />
        </ProtectedRoute>} />
        <Route path="/hospital/exchange/find" element={<ProtectedRoute role="hospital">
          <FindStock />
        </ProtectedRoute>} />
        <Route path="/hospital/exchange/transfers" element={<ProtectedRoute role="hospital">
          <Transfers />
        </ProtectedRoute>} />
        <Route path="*" element={<NotFound />} />
      </Routes>
    </Layout>
  </AuthProvider>
}
