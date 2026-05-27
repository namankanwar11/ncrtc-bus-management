import { useEffect } from 'react';
import { Routes, Route, Navigate } from 'react-router-dom';
import { useAuthStore } from './stores/authStore';
import Layout from './components/Layout';
import Login from './pages/Login';
import Dashboard from './pages/Dashboard';
import LiveMapPage from './pages/avls/LiveMapPage';
import HistoryPage from './pages/avls/HistoryPage';
import RosterPage from './pages/scheduling/RosterPage';
import IncidentsPage from './pages/incidents/IncidentsPage';
import NoticesPage from './pages/notices/NoticesPage';
import DriverHome from './pages/driver/DriverHome';

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, token } = useAuthStore();
  if (!token) return <Navigate to="/login" replace />;
  if (!user) return (
    <div className="flex items-center justify-center h-screen bg-surface-950">
      <div className="animate-spin rounded-full h-10 w-10 border-2 border-brand-500 border-t-transparent" />
    </div>
  );
  return <>{children}</>;
}

function DriverRoute({ children }: { children: React.ReactNode }) {
  const { user, token } = useAuthStore();
  if (!token) return <Navigate to="/login" replace />;
  if (!user) return (
    <div className="flex items-center justify-center h-screen bg-surface-950">
      <div className="animate-spin rounded-full h-10 w-10 border-2 border-brand-500 border-t-transparent" />
    </div>
  );
  return <>{children}</>;
}

export default function App() {
  const { hydrate } = useAuthStore();

  useEffect(() => {
    hydrate();
  }, [hydrate]);

  return (
    <Routes>
      {/* Public */}
      <Route path="/login" element={<Login />} />

      {/* Driver PWA — mobile-responsive, no sidebar */}
      <Route path="/driver/*" element={
        <DriverRoute><DriverHome /></DriverRoute>
      } />

      {/* Management Dashboard — sidebar layout */}
      <Route path="/" element={
        <ProtectedRoute><Layout /></ProtectedRoute>
      }>
        <Route index element={<Dashboard />} />
        <Route path="avls" element={<LiveMapPage />} />
        <Route path="avls/history" element={<HistoryPage />} />
        <Route path="scheduling" element={<RosterPage />} />
        <Route path="incidents" element={<IncidentsPage />} />
        <Route path="notices" element={<NoticesPage />} />
      </Route>

      {/* Fallback */}
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
