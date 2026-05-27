import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { getNotices, createNotice } from '../../api/endpoints';
import { useAuthStore } from '../../stores/authStore';

export default function NoticesPage() {
  const { user } = useAuthStore();
  const queryClient = useQueryClient();
  const [showForm, setShowForm] = useState(false);
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [targetRole, setTargetRole] = useState('');

  const { data: notices, isLoading } = useQuery({
    queryKey: ['notices'],
    queryFn: () => getNotices(),
  });

  const createMutation = useMutation({
    mutationFn: (data: { title: string; body: string; target_role?: string }) =>
      createNotice(data),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['notices'] });
      setShowForm(false);
      setTitle('');
      setBody('');
    },
  });

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    createMutation.mutate({
      title,
      body,
      target_role: targetRole || undefined,
    });
  };

  return (
    <div className="max-w-4xl mx-auto space-y-6 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-white">Notice Board</h1>
          <p className="text-sm text-surface-400">System announcements and communications</p>
        </div>
        {user?.role === 'admin' && (
          <button
            onClick={() => setShowForm(!showForm)}
            className="btn-primary"
          >
            {showForm ? 'Cancel' : 'Publish Notice'}
          </button>
        )}
      </div>

      {showForm && user?.role === 'admin' && (
        <form onSubmit={handleSubmit} className="card bg-brand-900/10 border-brand-500/20 space-y-4 animate-slide-up">
          <h2 className="text-lg font-bold text-white">Create New Notice</h2>
          <div className="grid grid-cols-2 gap-4">
            <div className="col-span-2">
              <label className="block text-xs text-surface-400 mb-1">Title</label>
              <input
                type="text"
                value={title}
                onChange={e => setTitle(e.target.value)}
                className="input"
                required
              />
            </div>
            <div className="col-span-2">
              <label className="block text-xs text-surface-400 mb-1">Body</label>
              <textarea
                value={body}
                onChange={e => setBody(e.target.value)}
                className="input min-h-[100px]"
                required
              />
            </div>
            <div>
              <label className="block text-xs text-surface-400 mb-1">Target Role (Optional)</label>
              <select
                value={targetRole}
                onChange={e => setTargetRole(e.target.value)}
                className="input"
              >
                <option value="">All Roles</option>
                <option value="driver">Drivers Only</option>
                <option value="depot_manager">Depot Managers Only</option>
              </select>
            </div>
          </div>
          <div className="flex justify-end pt-2">
            <button
              type="submit"
              disabled={createMutation.isPending}
              className="btn-primary"
            >
              {createMutation.isPending ? 'Publishing...' : 'Publish Notice'}
            </button>
          </div>
        </form>
      )}

      <div className="space-y-4">
        {isLoading ? (
          <div className="text-center py-10 text-surface-500">Loading notices...</div>
        ) : notices?.length ? (
          notices.map(notice => (
            <div key={notice.id} className="card hover:bg-surface-800/80 transition-colors">
              <div className="flex justify-between items-start mb-2">
                <h3 className="text-lg font-bold text-brand-300">{notice.title}</h3>
                <span className="text-xs text-surface-500 font-mono">
                  {new Date(notice.created_at).toLocaleString('en-IN')}
                </span>
              </div>
              <p className="text-sm text-surface-300 whitespace-pre-wrap">{notice.body}</p>
              
              <div className="flex gap-2 mt-4 pt-4 border-t border-surface-700/50">
                {notice.target_role && (
                  <span className="badge bg-surface-700/50 text-surface-300">Target: {notice.target_role}</span>
                )}
                {user?.role === 'admin' && (
                  <span className="badge bg-brand-500/10 text-brand-400 border border-brand-500/20">
                    Reads: {notice.read_count}
                  </span>
                )}
              </div>
            </div>
          ))
        ) : (
          <div className="card text-center py-10 text-surface-500">
            No notices available.
          </div>
        )}
      </div>
    </div>
  );
}
