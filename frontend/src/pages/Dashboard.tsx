import { useQuery } from '@tanstack/react-query';
import { getIncidents, getLiveVehicles, getDuties, getUnreadNotices } from '../api/endpoints';
import { useAuthStore } from '../stores/authStore';

function StatCard({ icon, label, value, color }: {
  icon: string; label: string; value: string | number; color: string;
}) {
  return (
    <div className="card-hover animate-slide-up">
      <div className="flex items-center justify-between">
        <div>
          <p className="text-xs font-semibold text-surface-400 uppercase tracking-wider">{label}</p>
          <p className={`text-3xl font-bold mt-1 ${color}`}>{value}</p>
        </div>
        <div className="text-3xl opacity-60">{icon}</div>
      </div>
    </div>
  );
}

export default function Dashboard() {
  const { user } = useAuthStore();

  const { data: vehicles } = useQuery({
    queryKey: ['live-vehicles'],
    queryFn: getLiveVehicles,
    refetchInterval: 10000,
  });

  const { data: incidents } = useQuery({
    queryKey: ['incidents'],
    queryFn: () => getIncidents(),
  });

  const { data: duties } = useQuery({
    queryKey: ['duties-today'],
    queryFn: () => getDuties(new Date().toISOString().split('T')[0]),
  });

  const { data: unread } = useQuery({
    queryKey: ['unread-notices'],
    queryFn: getUnreadNotices,
  });

  const activeVehicles = vehicles?.length || 0;
  const openIncidents = incidents?.filter(i => i.status === 'open').length || 0;
  const p1Incidents = incidents?.filter(i => i.severity === 'P1' && i.status !== 'closed').length || 0;
  const todayDuties = duties?.length || 0;

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="animate-fade-in">
        <h1 className="text-2xl font-bold text-white">
          Welcome back, <span className="text-brand-400">{user?.full_name?.split(' ')[0]}</span>
        </h1>
        <p className="text-sm text-surface-400 mt-1">
          NCRTC Bus Management System — Overview
        </p>
      </div>

      {/* Stat Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard icon="🚌" label="Active Vehicles" value={activeVehicles} color="text-accent-green" />
        <StatCard icon="📅" label="Today's Duties" value={todayDuties} color="text-brand-400" />
        <StatCard icon="🚨" label="Open Incidents" value={openIncidents} color="text-accent-amber" />
        <StatCard icon="🔴" label="P1 Alerts" value={p1Incidents} color="text-accent-red" />
      </div>

      {/* Quick panels */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        {/* Recent Incidents */}
        <div className="card animate-slide-up">
          <h2 className="text-sm font-semibold text-surface-300 uppercase tracking-wider mb-4">Recent Incidents</h2>
          <div className="space-y-2">
            {incidents?.slice(0, 5).map(inc => (
              <div key={inc.id} className="flex items-center gap-3 px-3 py-2 rounded-lg bg-surface-800/50 hover:bg-surface-700/50 transition-colors">
                <span className={`badge-${inc.severity.toLowerCase()}`}>{inc.severity}</span>
                <span className="text-sm text-surface-300 flex-1 truncate">{inc.description}</span>
                <span className={`badge-${inc.status}`}>{inc.status}</span>
              </div>
            )) || (
              <p className="text-sm text-surface-500">No incidents</p>
            )}
          </div>
        </div>

        {/* Unread Notices */}
        <div className="card animate-slide-up">
          <h2 className="text-sm font-semibold text-surface-300 uppercase tracking-wider mb-4">Unread Notices</h2>
          <div className="space-y-2">
            {unread?.slice(0, 5).map(n => (
              <div key={n.id} className="px-3 py-2 rounded-lg bg-surface-800/50 hover:bg-surface-700/50 transition-colors">
                <p className="text-sm font-medium text-white">{n.title}</p>
                <p className="text-xs text-surface-500 mt-0.5">
                  {new Date(n.created_at).toLocaleDateString('en-IN')}
                </p>
              </div>
            )) || (
              <p className="text-sm text-surface-500">All caught up!</p>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
