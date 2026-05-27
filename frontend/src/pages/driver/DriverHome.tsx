import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getMyDuties, acknowledgeDuty, panicButton, getUnreadNotices, markNoticeRead } from '../../api/endpoints';
import { useAuthStore } from '../../stores/authStore';
import { toast } from 'sonner';
import { Button } from '../../components/ui/button';
import { Skeleton } from '../../components/ui/skeleton';
import { motion, AnimatePresence } from 'framer-motion';
import { AlertTriangle, Bell, CalendarClock, LogOut, CheckCircle2, ShieldAlert } from 'lucide-react';
import { useTheme } from '../../components/theme-provider';

export default function DriverHome() {
  const { user, logout } = useAuthStore();
  const { theme, setTheme } = useTheme();
  const queryClient = useQueryClient();
  const [activeTab, setActiveTab] = useState<'duty' | 'notices'>('duty');

  // Queries
  const { data: duties, isLoading: loadingDuties } = useQuery({
    queryKey: ['my-duties'],
    queryFn: getMyDuties,
  });

  const { data: unreadNotices, isLoading: loadingNotices } = useQuery({
    queryKey: ['unread-notices'],
    queryFn: getUnreadNotices,
    refetchInterval: 3000,
  });

  // Mutations
  const ackMutation = useMutation({
    mutationFn: acknowledgeDuty,
    onMutate: async (dutyId) => {
      // Optimistic Update
      await queryClient.cancelQueries({ queryKey: ['my-duties'] });
      const previousDuties = queryClient.getQueryData(['my-duties']);
      queryClient.setQueryData(['my-duties'], (old: any) => 
        old.map((d: any) => d.id === dutyId ? { ...d, status: 'acknowledged' } : d)
      );
      return { previousDuties };
    },
    onError: (err, dutyId, context) => {
      queryClient.setQueryData(['my-duties'], context?.previousDuties);
      toast.error('Failed to acknowledge duty');
    },
    onSuccess: () => {
      toast.success('Duty acknowledged successfully');
    },
  });

  const panicMutation = useMutation({
    mutationFn: panicButton,
    onSuccess: () => toast.error('PANIC ALERT SENT! Control room notified.', {
      icon: <ShieldAlert className="text-destructive h-5 w-5" />,
      duration: 10000,
    }),
    onError: () => toast.error('Failed to send panic alert! Try again or use radio.'),
  });

  const readNoticeMutation = useMutation({
    mutationFn: markNoticeRead,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['unread-notices'] });
      toast.success('Notice marked as read');
    },
  });

  const handlePanic = () => {
    if (!navigator.geolocation) {
      toast.error('GPS not supported by your device');
      return;
    }
    
    const activeDuty = duties?.find(d => d.status === 'acknowledged' || d.status === 'in_progress');
    const vehicleId = activeDuty ? activeDuty.vehicle_id : undefined; 

    toast.promise(
      new Promise((resolve, reject) => {
        navigator.geolocation.getCurrentPosition(
          (pos) => resolve(pos),
          (err) => reject(err),
          { timeout: 10000 }
        );
      }).then((pos: any) => {
        return panicMutation.mutateAsync({
          lat: pos.coords.latitude,
          lng: pos.coords.longitude,
          ...(vehicleId ? { vehicle_id: vehicleId } : {}),
        });
      }),
      {
        loading: 'Acquiring GPS fix and transmitting...',
        success: 'Panic alert broadcasted successfully',
        error: 'Failed to acquire GPS or transmit alert',
      }
    );
  };

  const todayDuty = duties?.find(d => d.date === new Date().toISOString().split('T')[0]);

  return (
    <div className="min-h-[100dvh] bg-background flex flex-col max-w-md mx-auto relative shadow-2xl overflow-hidden pb-[80px]">
      {/* Header */}
      <div className="bg-card border-b border-border p-6 rounded-b-3xl z-10 relative">
        <div className="flex justify-between items-start">
          <div>
            <h1 className="text-xl font-bold text-foreground">Driver Portal</h1>
            <p className="text-muted-foreground font-medium text-sm">{user?.full_name}</p>
          </div>
          <div className="flex gap-2">
            <Button variant="ghost" size="icon" onClick={() => setTheme(theme === 'dark' ? 'light' : 'dark')}>
               {theme === 'dark' ? '🌙' : '☀️'}
            </Button>
            <Button variant="ghost" size="icon" onClick={logout} className="text-muted-foreground hover:text-destructive">
              <LogOut className="h-5 w-5" />
            </Button>
          </div>
        </div>
      </div>

      {/* Main Content Area */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        <AnimatePresence mode="wait">
          {activeTab === 'duty' ? (
            <motion.div
              key="duty"
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: 20 }}
              className="space-y-4"
            >
              <h2 className="text-xs text-muted-foreground uppercase tracking-widest font-semibold ml-2">Today's Shift</h2>
              {loadingDuties ? (
                <Skeleton className="h-[180px] w-full rounded-2xl" />
              ) : todayDuty ? (
                <div className="bg-card border border-border rounded-2xl p-5 shadow-sm relative overflow-hidden">
                  <div className="absolute top-0 left-0 w-1 h-full bg-brand-500" />
                  
                  <div className="space-y-4">
                    <div className="flex justify-between items-center">
                      <div className="flex flex-col">
                        <span className="text-4xl font-black text-foreground">{todayDuty.route_code}</span>
                        <span className="text-xs text-muted-foreground uppercase">Route</span>
                      </div>
                      <div className="flex flex-col items-end">
                        <span className="text-2xl font-bold text-brand-500 font-mono bg-brand-500/10 px-2 py-1 rounded-md">{todayDuty.vehicle_reg_no}</span>
                        <span className="text-xs text-muted-foreground uppercase mt-1">Vehicle</span>
                      </div>
                    </div>
                    
                    <div className="flex justify-between items-center pt-4 border-t border-border">
                      <span className="text-sm font-medium text-foreground bg-muted px-3 py-1.5 rounded-lg flex items-center gap-2">
                        <CalendarClock className="h-4 w-4 text-brand-500" />
                        {todayDuty.start_time.slice(0,5)} - {todayDuty.end_time.slice(0,5)}
                      </span>
                      
                      {todayDuty.status === 'scheduled' ? (
                        <Button 
                          onClick={() => ackMutation.mutate(todayDuty.id)}
                          disabled={ackMutation.isPending}
                          className="font-bold tracking-wide"
                        >
                          Acknowledge
                        </Button>
                      ) : (
                        <span className="badge-acknowledged px-3 py-1.5 text-xs flex items-center gap-1 bg-green-500/10 text-green-600 border border-green-500/20">
                          <CheckCircle2 className="h-3 w-3" /> Acknowledged
                        </span>
                      )}
                    </div>
                  </div>
                </div>
              ) : (
                <div className="bg-card border border-border rounded-2xl p-8 text-center text-muted-foreground">
                  No shift scheduled for today.
                </div>
              )}

              {/* Upcoming */}
              <h2 className="text-xs text-muted-foreground uppercase tracking-widest font-semibold ml-2 mt-6">Upcoming Roster</h2>
              {loadingDuties ? (
                 <Skeleton className="h-[60px] w-full rounded-xl" />
              ) : (
                <div className="space-y-2">
                  {duties?.filter(d => d.date > new Date().toISOString().split('T')[0]).slice(0,3).map(duty => (
                    <div key={duty.id} className="flex justify-between items-center p-4 rounded-xl bg-card border border-border shadow-sm">
                      <div>
                        <p className="text-sm text-foreground font-medium">{new Date(duty.date).toLocaleDateString('en-IN', { weekday: 'short', month: 'short', day: 'numeric' })}</p>
                        <p className="text-xs text-muted-foreground">{duty.start_time.slice(0,5)} - {duty.end_time.slice(0,5)}</p>
                      </div>
                      <div className="text-right">
                        <p className="text-brand-500 font-bold text-sm">{duty.route_code}</p>
                        <p className="text-xs font-mono text-muted-foreground">{duty.vehicle_reg_no}</p>
                      </div>
                    </div>
                  )) || <p className="text-sm text-muted-foreground text-center py-4">No upcoming duties</p>}
                </div>
              )}
            </motion.div>
          ) : (
            <motion.div
              key="notices"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              exit={{ opacity: 0, x: -20 }}
              className="space-y-4"
            >
               <h2 className="text-xs text-muted-foreground uppercase tracking-widest font-semibold ml-2">Unread Notices</h2>
               {loadingNotices ? (
                  <Skeleton className="h-[120px] w-full rounded-2xl" />
               ) : unreadNotices?.length ? (
                 unreadNotices.map(notice => (
                    <div key={notice.id} className="bg-amber-500/5 rounded-2xl p-5 border border-amber-500/20 shadow-sm relative overflow-hidden">
                      <div className="absolute top-0 left-0 w-1 h-full bg-amber-500" />
                      <div className="flex gap-3">
                        <Bell className="h-5 w-5 text-amber-500 shrink-0 mt-0.5" />
                        <div>
                          <h4 className="font-bold text-foreground text-sm mb-1">{notice.title}</h4>
                          <p className="text-sm text-muted-foreground mb-4">{notice.body}</p>
                          <Button 
                            variant="outline"
                            size="sm"
                            onClick={() => readNoticeMutation.mutate(notice.id)}
                            disabled={readNoticeMutation.isPending}
                            className="w-full border-amber-500/30 hover:bg-amber-500/10 hover:text-amber-600 text-amber-600"
                          >
                            Mark as Read
                          </Button>
                        </div>
                      </div>
                    </div>
                  ))
               ) : (
                  <div className="bg-card border border-border rounded-2xl p-8 text-center text-muted-foreground">
                    All caught up! No unread notices.
                  </div>
               )}
            </motion.div>
          )}
        </AnimatePresence>
      </div>

      <div className="fixed bottom-[80px] left-0 right-0 px-4 max-w-md mx-auto pointer-events-none">
         <motion.button
            whileTap={{ scale: 0.95 }}
            onClick={handlePanic}
            disabled={panicMutation.isPending}
            className="w-full py-4 rounded-2xl bg-destructive text-destructive-foreground font-black text-lg uppercase tracking-widest shadow-[0_0_40px_rgba(220,38,38,0.3)] border border-destructive/50 flex items-center justify-center gap-3 pointer-events-auto"
          >
            {panicMutation.isPending ? (
               <motion.div animate={{ opacity: [1, 0.5, 1] }} transition={{ repeat: Infinity }}>TRANSMITTING...</motion.div>
            ) : (
               <>
                 <AlertTriangle className="h-6 w-6" />
                 PANIC BUTTON
               </>
            )}
          </motion.button>
      </div>

      <div className="fixed bottom-0 left-0 right-0 h-[72px] bg-card border-t border-border max-w-md mx-auto flex pb-safe shadow-[0_-10px_40px_rgba(0,0,0,0.1)]">
        <button
          onClick={() => setActiveTab('duty')}
          className={`flex-1 flex flex-col items-center justify-center gap-1 transition-colors ${activeTab === 'duty' ? 'text-brand-500' : 'text-muted-foreground hover:text-foreground'}`}
        >
          <CalendarClock className="h-6 w-6" />
          <span className="text-[10px] font-semibold uppercase">Duty</span>
        </button>
        <button
          onClick={() => setActiveTab('notices')}
          className={`flex-1 flex flex-col items-center justify-center gap-1 relative transition-colors ${activeTab === 'notices' ? 'text-brand-500' : 'text-muted-foreground hover:text-foreground'}`}
        >
          <div className="relative">
            <Bell className="h-6 w-6" />
            {unreadNotices && unreadNotices.length > 0 && (
              <span className="absolute -top-1 -right-1 h-3 w-3 rounded-full bg-destructive border-2 border-card" />
            )}
          </div>
          <span className="text-[10px] font-semibold uppercase">Notices</span>
        </button>
      </div>
    </div>
  );
}
