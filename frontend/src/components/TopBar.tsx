import { useAuthStore } from '../stores/authStore';
import { useQuery } from '@tanstack/react-query';
import { getUnreadNotices } from '../api/endpoints';

export default function TopBar() {
  const { user, logout } = useAuthStore();

  const { data: unread } = useQuery({
    queryKey: ['unread-notices'],
    queryFn: getUnreadNotices,
    refetchInterval: 30000,
    enabled: !!user,
  });

  return (
    <header className="h-16 flex items-center justify-between px-6 glass border-b border-surface-700/50 z-10">
      <div className="flex items-center gap-3">
        <div className="flex items-center gap-2">
          <span className="relative flex h-2.5 w-2.5">
            <span className="animate-ping-slow absolute inline-flex h-full w-full rounded-full bg-accent-green opacity-75"></span>
            <span className="relative inline-flex rounded-full h-2.5 w-2.5 bg-accent-green"></span>
          </span>
          <span className="text-xs text-surface-400 font-medium">System Online</span>
        </div>
      </div>

      <div className="flex items-center gap-4">
        {/* Unread notices badge */}
        {unread && unread.length > 0 && (
          <div className="flex items-center gap-2 px-3 py-1.5 rounded-lg bg-amber-500/10 border border-amber-500/20">
            <span className="text-sm">📢</span>
            <span className="text-xs font-semibold text-amber-400">{unread.length} unread</span>
          </div>
        )}

        {/* Current time */}
        <div className="text-xs text-surface-500 font-mono">
          {new Date().toLocaleTimeString('en-IN', { hour: '2-digit', minute: '2-digit' })}
        </div>

        {/* Logout */}
        <button
          onClick={logout}
          className="btn-ghost text-xs text-surface-400 hover:text-red-400"
        >
          Logout
        </button>
      </div>
    </header>
  );
}
