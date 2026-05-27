import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getDuties } from '../../api/endpoints';
import { useAuthStore } from '../../stores/authStore';
import { 
  Table, 
  TableBody, 
  TableCell, 
  TableHead, 
  TableHeader, 
  TableRow 
} from '../../components/ui/table';
import { Skeleton } from '../../components/ui/skeleton';
import { Calendar as CalendarIcon, UserX, Plus, X } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { getVehicles, getUsers, getRoutes, createDuty } from '../../api/endpoints';

export default function RosterPage() {
  const { user } = useAuthStore();
  const [date, setDate] = useState(new Date().toISOString().split('T')[0]);
  const [depotId] = useState<number | undefined>(
    user?.role === 'depot_manager' ? user.depot_id! : undefined
  );

  const { data: duties, isLoading } = useQuery({
    queryKey: ['duties', date, depotId],
    queryFn: () => getDuties(date, depotId),
  });

  const queryClient = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [newDuty, setNewDuty] = useState({
    vehicle_id: '', driver_id: '', route_id: '', start_time: '06:00', end_time: '14:00'
  });

  const { data: vehicles } = useQuery({ queryKey: ['vehicles', depotId], queryFn: () => getVehicles(depotId) });
  const { data: drivers } = useQuery({ queryKey: ['drivers'], queryFn: () => getUsers('driver') });
  const { data: routes } = useQuery({ queryKey: ['routes', depotId], queryFn: () => getRoutes(depotId) });

  const createMutation = useMutation({
    mutationFn: () => createDuty({
      date,
      vehicle_id: parseInt(newDuty.vehicle_id),
      driver_id: parseInt(newDuty.driver_id),
      route_id: parseInt(newDuty.route_id),
      start_time: newDuty.start_time,
      end_time: newDuty.end_time,
    }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['duties', date, depotId] });
      setShowForm(false);
      setNewDuty({ vehicle_id: '', driver_id: '', route_id: '', start_time: '06:00', end_time: '14:00' });
    }
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (newDuty.vehicle_id && newDuty.driver_id && newDuty.route_id) {
      createMutation.mutate();
    }
  };

  return (
    <div className="space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-foreground">Duty Roster</h1>
          <p className="text-sm text-muted-foreground">View and manage daily vehicle/driver assignments</p>
        </div>

        <div className="flex items-center gap-3">
          <div className="relative">
            <CalendarIcon className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground h-4 w-4" />
            <input
              type="date"
              value={date}
              onChange={e => setDate(e.target.value)}
              className="input pl-10 w-48"
            />
          </div>
          {['admin', 'depot_manager'].includes(user?.role || '') && (
            <button onClick={() => setShowForm(!showForm)} className="btn-primary">
              <Plus className="h-4 w-4" /> Assign Duty
            </button>
          )}
        </div>
      </div>

      <AnimatePresence>
        {showForm && (
          <motion.form 
            initial={{ opacity: 0, height: 0 }} 
            animate={{ opacity: 1, height: 'auto' }} 
            exit={{ opacity: 0, height: 0 }}
            onSubmit={handleSubmit} 
            className="card bg-brand-900/10 border-brand-500/20 overflow-hidden"
          >
            <div className="flex justify-between items-center mb-4">
              <h3 className="font-bold text-lg text-white">New Assignment for {date}</h3>
              <button type="button" onClick={() => setShowForm(false)} className="text-surface-400 hover:text-white"><X size={20}/></button>
            </div>
            <div className="grid grid-cols-5 gap-4 items-end">
              <div>
                <label className="block text-xs text-surface-400 mb-1">Driver</label>
                <select required value={newDuty.driver_id} onChange={e => setNewDuty({...newDuty, driver_id: e.target.value})} className="input py-2">
                  <option value="">Select Driver</option>
                  {drivers?.map(d => <option key={d.id} value={d.id}>{d.full_name}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-xs text-surface-400 mb-1">Vehicle</label>
                <select required value={newDuty.vehicle_id} onChange={e => setNewDuty({...newDuty, vehicle_id: e.target.value})} className="input py-2">
                  <option value="">Select Vehicle</option>
                  {vehicles?.map(v => <option key={v.id} value={v.id}>{v.reg_no}</option>)}
                </select>
              </div>
              <div>
                <label className="block text-xs text-surface-400 mb-1">Route</label>
                <select required value={newDuty.route_id} onChange={e => setNewDuty({...newDuty, route_id: e.target.value})} className="input py-2">
                  <option value="">Select Route</option>
                  {routes?.map(r => <option key={r.id} value={r.id}>{r.code}</option>)}
                </select>
              </div>
              <div className="flex gap-2">
                <div className="flex-1">
                  <label className="block text-xs text-surface-400 mb-1">Start</label>
                  <input type="time" required value={newDuty.start_time} onChange={e => setNewDuty({...newDuty, start_time: e.target.value})} className="input py-2 px-2" />
                </div>
                <div className="flex-1">
                  <label className="block text-xs text-surface-400 mb-1">End</label>
                  <input type="time" required value={newDuty.end_time} onChange={e => setNewDuty({...newDuty, end_time: e.target.value})} className="input py-2 px-2" />
                </div>
              </div>
              <div>
                <button type="submit" disabled={createMutation.isPending} className="btn-primary w-full py-2">
                  {createMutation.isPending ? 'Saving...' : 'Save Duty'}
                </button>
              </div>
            </div>
          </motion.form>
        )}
      </AnimatePresence>

      <div className="card overflow-hidden p-0 border border-border shadow-sm">
        <Table>
          <TableHeader className="bg-muted/50 sticky top-0 z-10">
            <TableRow>
              <TableHead className="w-[200px]">Driver</TableHead>
              <TableHead>Vehicle</TableHead>
              <TableHead>Route</TableHead>
              <TableHead>Shift</TableHead>
              <TableHead className="text-right">Status</TableHead>
            </TableRow>
          </TableHeader>
          <TableBody>
            {isLoading ? (
              // Skeleton Loader
              Array.from({ length: 5 }).map((_, i) => (
                <TableRow key={i}>
                  <TableCell><Skeleton className="h-4 w-32" /></TableCell>
                  <TableCell><Skeleton className="h-4 w-24" /></TableCell>
                  <TableCell><Skeleton className="h-4 w-16" /></TableCell>
                  <TableCell><Skeleton className="h-4 w-28" /></TableCell>
                  <TableCell className="text-right flex justify-end"><Skeleton className="h-6 w-24 rounded-full" /></TableCell>
                </TableRow>
              ))
            ) : duties?.length ? (
              // Data Rows
              duties.map(duty => (
                <TableRow key={duty.id} className="group">
                  <TableCell className="font-medium text-foreground group-hover:text-brand-400 transition-colors">
                    {duty.driver_name}
                  </TableCell>
                  <TableCell>
                    <span className="font-mono text-muted-foreground bg-accent px-2 py-1 rounded-md text-xs">
                      {duty.vehicle_reg_no}
                    </span>
                  </TableCell>
                  <TableCell className="font-medium">{duty.route_code}</TableCell>
                  <TableCell className="text-muted-foreground text-sm">
                    {duty.start_time.slice(0, 5)} - {duty.end_time.slice(0, 5)}
                  </TableCell>
                  <TableCell className="text-right">
                    <span className={`badge-${duty.status.toLowerCase()}`}>
                      {duty.status.replace('_', ' ')}
                    </span>
                  </TableCell>
                </TableRow>
              ))
            ) : (
              // Empty State
              <TableRow>
                <TableCell colSpan={5} className="h-64 text-center">
                  <motion.div 
                    initial={{ opacity: 0, y: 10 }} 
                    animate={{ opacity: 1, y: 0 }} 
                    className="flex flex-col items-center justify-center text-muted-foreground space-y-3"
                  >
                    <div className="h-16 w-16 rounded-full bg-muted flex items-center justify-center">
                      <UserX className="h-8 w-8 text-muted-foreground/50" />
                    </div>
                    <p className="text-lg font-medium text-foreground">No duties found</p>
                    <p className="text-sm">There are no assignments scheduled for this date.</p>
                  </motion.div>
                </TableCell>
              </TableRow>
            )}
          </TableBody>
        </Table>
      </div>
    </div>
  );
}
