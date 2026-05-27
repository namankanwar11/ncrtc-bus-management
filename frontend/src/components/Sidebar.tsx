import { NavLink } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';
import { 
  LayoutDashboard, 
  Map as MapIcon, 
  History, 
  CalendarDays, 
  AlertTriangle, 
  Bell, 
  ChevronLeft, 
  ChevronRight,
  Bus
} from 'lucide-react';
import { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Button } from './ui/button';
import { cn } from '../lib/utils';

const NAV_ITEMS = [
  { to: '/',          label: 'Dashboard',  icon: LayoutDashboard, roles: ['admin','control_room','depot_manager','executive'] },
  { to: '/avls',      label: 'Live Map',   icon: MapIcon, roles: ['admin','control_room','depot_manager','executive'] },
  { to: '/avls/history', label: 'GPS History', icon: History, roles: ['admin','control_room','depot_manager','executive'] },
  { to: '/scheduling', label: 'Scheduling', icon: CalendarDays, roles: ['admin','depot_manager','control_room','executive'] },
  { to: '/incidents', label: 'Incidents',  icon: AlertTriangle, roles: ['admin','control_room','depot_manager'] },
  { to: '/notices',   label: 'Notices',    icon: Bell, roles: ['admin','control_room','depot_manager','executive','driver'] },
];

export default function Sidebar() {
  const { user } = useAuthStore();
  const [collapsed, setCollapsed] = useState(false);

  const visibleItems = NAV_ITEMS.filter(item =>
    user && item.roles.includes(user.role)
  );

  return (
    <motion.aside 
      initial={false}
      animate={{ width: collapsed ? 80 : 256 }}
      className="flex flex-col glass border-r border-border z-20 relative transition-all duration-300 ease-in-out"
    >
      <Button
        variant="ghost"
        size="icon"
        className="absolute -right-4 top-6 rounded-full border shadow-sm bg-background hover:bg-accent z-50 h-8 w-8"
        onClick={() => setCollapsed(!collapsed)}
      >
        {collapsed ? <ChevronRight size={16} /> : <ChevronLeft size={16} />}
      </Button>

      {/* Logo */}
      <div className="flex items-center gap-3 px-6 py-5 border-b border-border min-h-[80px]">
        <div className="w-10 h-10 shrink-0 rounded-xl bg-gradient-to-br from-brand-500 to-brand-700 flex items-center justify-center text-white shadow-lg shadow-brand-500/30">
          <Bus size={20} />
        </div>
        <AnimatePresence>
          {!collapsed && (
            <motion.div
              initial={{ opacity: 0, width: 0 }}
              animate={{ opacity: 1, width: 'auto' }}
              exit={{ opacity: 0, width: 0 }}
              className="overflow-hidden whitespace-nowrap"
            >
              <h1 className="text-sm font-bold text-foreground tracking-wide">NCRTC</h1>
              <p className="text-[10px] text-muted-foreground font-medium uppercase tracking-widest">Bus Management</p>
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      {/* Navigation */}
      <nav className="flex-1 py-4 px-3 space-y-1 overflow-y-auto">
        {visibleItems.map(item => (
          <NavLink
            key={item.to}
            to={item.to}
            end={item.to === '/'}
            className={({ isActive }) => cn(
              "flex items-center gap-3 px-4 py-2.5 rounded-xl text-sm font-medium transition-all duration-200 group relative",
              isActive
                ? "bg-brand-600/20 text-brand-400 shadow-sm"
                : "text-muted-foreground hover:bg-accent hover:text-foreground"
            )}
          >
            {({ isActive }) => (
              <>
                {isActive && (
                  <motion.div
                    layoutId="activeNavIndicator"
                    className="absolute inset-0 bg-brand-600/10 rounded-xl z-0"
                    transition={{ type: "spring", stiffness: 300, damping: 30 }}
                  />
                )}
                <item.icon size={20} className="relative z-10 shrink-0 transition-transform group-hover:scale-110" />
                <AnimatePresence>
                  {!collapsed && (
                    <motion.span
                      initial={{ opacity: 0, width: 0 }}
                      animate={{ opacity: 1, width: 'auto' }}
                      exit={{ opacity: 0, width: 0 }}
                      className="relative z-10 whitespace-nowrap overflow-hidden"
                    >
                      {item.label}
                    </motion.span>
                  )}
                </AnimatePresence>
              </>
            )}
          </NavLink>
        ))}
      </nav>

      {/* User badge */}
      <div className="px-4 py-4 border-t border-border">
        <div className="flex items-center gap-3 px-3 py-2 rounded-xl bg-accent/50 overflow-hidden">
          <div className="w-8 h-8 shrink-0 rounded-full bg-gradient-to-br from-brand-400 to-brand-600 flex items-center justify-center text-white text-xs font-bold">
            {user?.full_name?.charAt(0) || '?'}
          </div>
          <AnimatePresence>
            {!collapsed && (
              <motion.div
                initial={{ opacity: 0, width: 0 }}
                animate={{ opacity: 1, width: 'auto' }}
                exit={{ opacity: 0, width: 0 }}
                className="flex-1 min-w-0 whitespace-nowrap"
              >
                <p className="text-xs font-semibold text-foreground truncate">{user?.full_name}</p>
                <p className="text-[10px] text-muted-foreground capitalize">{user?.role?.replace('_', ' ')}</p>
              </motion.div>
            )}
          </AnimatePresence>
        </div>
      </div>
    </motion.aside>
  );
}
