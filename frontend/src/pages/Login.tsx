import { useState, FormEvent } from 'react';
import { useNavigate } from 'react-router-dom';
import { useAuthStore } from '../stores/authStore';

export default function Login() {
  const [username, setUsername] = useState('');
  const [password, setPassword] = useState('');
  const { login, loading, error } = useAuthStore();
  const navigate = useNavigate();

  const handleSubmit = async (e: FormEvent) => {
    e.preventDefault();
    try {
      await login(username, password);
      // Redirect drivers to /driver, others to /
      const user = useAuthStore.getState().user;
      navigate(user?.role === 'driver' ? '/driver' : '/');
    } catch {
      // Error is stored in Zustand
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-surface-950 relative overflow-hidden">
      {/* Background gradient orbs */}
      <div className="absolute top-[-200px] left-[-100px] w-[500px] h-[500px] bg-brand-600/20 rounded-full blur-[120px]" />
      <div className="absolute bottom-[-150px] right-[-100px] w-[400px] h-[400px] bg-brand-500/15 rounded-full blur-[100px]" />

      <div className="w-full max-w-md mx-4 animate-fade-in">
        {/* Logo */}
        <div className="text-center mb-8">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-brand-500 to-brand-700 shadow-2xl shadow-brand-500/30 mb-4">
            <span className="text-2xl font-black text-white">N</span>
          </div>
          <h1 className="text-2xl font-bold text-white">NCRTC Bus Management</h1>
          <p className="text-sm text-surface-400 mt-1">Delhi-NCR Rapid Rail Feeder Network</p>
        </div>

        {/* Login Card */}
        <form onSubmit={handleSubmit} className="card space-y-5">
          <div>
            <label htmlFor="login-username" className="block text-xs font-semibold text-surface-400 mb-1.5 uppercase tracking-wider">
              Username
            </label>
            <input
              id="login-username"
              type="text"
              value={username}
              onChange={e => setUsername(e.target.value)}
              placeholder="e.g. aarav.sharma0"
              className="input"
              required
              autoFocus
            />
          </div>
          <div>
            <label htmlFor="login-password" className="block text-xs font-semibold text-surface-400 mb-1.5 uppercase tracking-wider">
              Password
            </label>
            <input
              id="login-password"
              type="password"
              value={password}
              onChange={e => setPassword(e.target.value)}
              placeholder="••••••••"
              className="input"
              required
            />
          </div>

          {error && (
            <div className="px-4 py-2.5 rounded-xl bg-red-500/10 border border-red-500/20 text-red-400 text-sm animate-slide-up">
              {error}
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="btn-primary w-full disabled:opacity-50"
          >
            {loading ? (
              <span className="flex items-center gap-2">
                <span className="animate-spin rounded-full h-4 w-4 border-2 border-white border-t-transparent" />
                Signing in...
              </span>
            ) : (
              'Sign In'
            )}
          </button>

          <div className="mt-6 pt-4 border-t border-surface-700/50">
            <p className="text-xs text-surface-400 text-center mb-3">Quick Login (Demo)</p>
            <div className="grid grid-cols-2 gap-3">
              <button
                type="button"
                onClick={async () => {
                  try {
                    await login('kavya.patel68', 'password123');
                    const user = useAuthStore.getState().user;
                    navigate(user?.role === 'driver' ? '/driver' : '/');
                  } catch (e) {}
                }}
                className="btn-ghost bg-brand-500/10 text-brand-400 border border-brand-500/20 hover:bg-brand-500/20 py-2"
              >
                Admin
              </button>
              
              <button
                type="button"
                onClick={async () => {
                  try {
                    await login('shaurya.yadav50', 'password123');
                    const user = useAuthStore.getState().user;
                    navigate(user?.role === 'driver' ? '/driver' : '/');
                  } catch (e) {}
                }}
                className="btn-ghost bg-green-500/10 text-green-400 border border-green-500/20 hover:bg-green-500/20 py-2"
              >
                Depot Manager
              </button>

              <button
                type="button"
                onClick={async () => {
                  try {
                    await login('ananya.sharma60', 'password123');
                    const user = useAuthStore.getState().user;
                    navigate(user?.role === 'driver' ? '/driver' : '/');
                  } catch (e) {}
                }}
                className="btn-ghost bg-purple-500/10 text-purple-400 border border-purple-500/20 hover:bg-purple-500/20 py-2"
              >
                Control Room
              </button>

              <button
                type="button"
                onClick={async () => {
                  try {
                    await login('aarav.sharma0', 'password123');
                    const user = useAuthStore.getState().user;
                    navigate(user?.role === 'driver' ? '/driver' : '/');
                  } catch (e) {}
                }}
                className="btn-ghost bg-accent-blue/10 text-accent-blue border border-accent-blue/20 hover:bg-accent-blue/20 py-2"
              >
                Driver
              </button>
            </div>
          </div>
        </form>
      </div>
    </div>
  );
}
