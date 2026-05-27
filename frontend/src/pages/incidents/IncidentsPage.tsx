import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getIncidents, updateIncidentStatus } from '../../api/endpoints';
import { useAuthStore } from '../../stores/authStore';
import type { Incident } from '../../types';

export default function IncidentsPage() {
  const [selectedIncident, setSelectedIncident] = useState<Incident | null>(null);
  const [note, setNote] = useState('');
  const [newStatus, setNewStatus] = useState('');

  const queryClient = useQueryClient();
  const { user } = useAuthStore();

  const { data: incidents, isLoading } = useQuery({
    queryKey: ['incidents'],
    queryFn: () => getIncidents(),
    refetchInterval: 15000,
  });

  const updateMutation = useMutation({
    mutationFn: (data: { id: number; to_status: string; note: string }) =>
      updateIncidentStatus(data.id, data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['incidents'] });
      setSelectedIncident(null);
      setNote('');
      setNewStatus('');
    },
  });

  const handleStatusUpdate = (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedIncident || !newStatus || !note) return;
    updateMutation.mutate({
      id: selectedIncident.id,
      to_status: newStatus,
      note,
    });
  };

  const getAvailableStatuses = (current: string) => {
    const flow = ['open', 'acknowledged', 'in_progress', 'resolved', 'closed'];
    const idx = flow.indexOf(current);
    return flow.slice(idx + 1);
  };

  return (
    <div className="flex gap-4 h-[calc(100vh-8rem)] animate-fade-in">
      {/* Incident List */}
      <div className="flex-1 card overflow-hidden flex flex-col p-0">
        <div className="p-4 border-b border-surface-700/50 flex justify-between items-center">
          <h2 className="text-lg font-bold text-white">Incident Dashboard</h2>
        </div>
        <div className="flex-1 overflow-y-auto p-4 space-y-3">
          {isLoading && <div className="text-center text-surface-500 py-4">Loading incidents...</div>}
          {incidents?.map(inc => (
            <div
              key={inc.id}
              onClick={() => setSelectedIncident(inc)}
              className={`p-4 rounded-xl border cursor-pointer transition-all ${
                selectedIncident?.id === inc.id
                  ? 'bg-brand-900/30 border-brand-500/50 shadow-lg shadow-brand-500/10'
                  : 'bg-surface-800/40 border-surface-700/50 hover:bg-surface-800/80'
              }`}
            >
              <div className="flex justify-between items-start mb-2">
                <div className="flex items-center gap-2">
                  <span className={`badge-${inc.severity.toLowerCase()}`}>{inc.severity}</span>
                  <span className="text-xs text-surface-400 font-mono">
                    {new Date(inc.created_at).toLocaleString('en-IN')}
                  </span>
                </div>
                <span className={`badge-${inc.status}`}>{inc.status.replace('_', ' ')}</span>
              </div>
              <p className="text-sm text-white font-medium mb-1">{inc.type.toUpperCase()}</p>
              <p className="text-sm text-surface-300 truncate">{inc.description}</p>
            </div>
          ))}
        </div>
      </div>

      {/* Incident Detail & Actions */}
      <div className="w-96 card overflow-hidden flex flex-col p-0">
        {selectedIncident ? (
          <>
            <div className="p-4 border-b border-surface-700/50 bg-surface-800/50">
              <div className="flex justify-between items-start mb-2">
                <h3 className="font-bold text-white">Incident #{selectedIncident.id}</h3>
                <span className={`badge-${selectedIncident.severity.toLowerCase()}`}>{selectedIncident.severity}</span>
              </div>
              <p className="text-sm text-surface-300">{selectedIncident.description}</p>
              <div className="mt-3 text-xs text-surface-400 space-y-1">
                <p>Raised by: {selectedIncident.raised_by_name}</p>
                {selectedIncident.vehicle_id && <p>Vehicle ID: {selectedIncident.vehicle_id}</p>}
              </div>
            </div>

            <div className="flex-1 overflow-y-auto p-4">
              <h4 className="text-xs font-semibold text-surface-400 uppercase tracking-wider mb-3">Audit Trail</h4>
              <div className="space-y-4">
                {selectedIncident.events.map((evt, i) => (
                  <div key={evt.id} className="relative pl-4 border-l-2 border-surface-700">
                    <div className="absolute w-2 h-2 rounded-full bg-brand-500 -left-[5px] top-1.5" />
                    <p className="text-xs font-mono text-surface-500 mb-0.5">
                      {new Date(evt.ts).toLocaleString('en-IN')}
                    </p>
                    <p className="text-sm text-white">
                      <span className="font-semibold text-brand-300">{evt.actor_name}</span> changed status to{' '}
                      <span className="text-accent-cyan">{evt.to_status}</span>
                    </p>
                    <p className="text-sm text-surface-300 mt-1 italic">"{evt.note}"</p>
                  </div>
                ))}
              </div>
            </div>

            {/* Action Form */}
            {selectedIncident.status !== 'closed' && (
              <form onSubmit={handleStatusUpdate} className="p-4 border-t border-surface-700/50 bg-surface-900/50 space-y-3">
                <div>
                  <label className="block text-xs text-surface-400 mb-1">Update Status To</label>
                  <select
                    value={newStatus}
                    onChange={e => setNewStatus(e.target.value)}
                    className="input py-2 text-sm"
                    required
                  >
                    <option value="">Select new status...</option>
                    {getAvailableStatuses(selectedIncident.status).map(s => (
                      <option key={s} value={s}>{s.replace('_', ' ').toUpperCase()}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="block text-xs text-surface-400 mb-1">Audit Note (Required)</label>
                  <textarea
                    value={note}
                    onChange={e => setNote(e.target.value)}
                    className="input py-2 text-sm min-h-[60px]"
                    placeholder="Describe the action taken..."
                    required
                  />
                </div>
                <button
                  type="submit"
                  disabled={updateMutation.isPending || !newStatus || !note}
                  className="btn-primary w-full py-2"
                >
                  {updateMutation.isPending ? 'Updating...' : 'Update Incident'}
                </button>
              </form>
            )}
          </>
        ) : (
          <div className="flex-1 flex flex-col items-center justify-center text-surface-500 p-6 text-center">
            <p className="text-4xl mb-4">📝</p>
            <p className="text-sm">Select an incident from the list to view its audit trail and take action.</p>
          </div>
        )}
      </div>
    </div>
  );
}
