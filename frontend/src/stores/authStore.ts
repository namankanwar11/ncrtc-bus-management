/**
 * Auth store — Zustand state for authentication.
 */
import { create } from 'zustand';
import type { User } from '../types';
import { getMe, login as loginApi } from '../api/endpoints';

interface AuthState {
  user: User | null;
  token: string | null;
  loading: boolean;
  error: string | null;
  login: (username: string, password: string) => Promise<void>;
  logout: () => void;
  hydrate: () => Promise<void>;
}

export const useAuthStore = create<AuthState>((set) => ({
  user: null,
  token: localStorage.getItem('ncrtc_token'),
  loading: false,
  error: null,

  login: async (username, password) => {
    set({ loading: true, error: null });
    try {
      const { access_token } = await loginApi(username, password);
      localStorage.setItem('ncrtc_token', access_token);
      set({ token: access_token });
      const user = await getMe();
      set({ user, loading: false });
    } catch (err: any) {
      const msg = err.response?.data?.detail || 'Login failed';
      set({ error: msg, loading: false });
      throw err;
    }
  },

  logout: () => {
    localStorage.removeItem('ncrtc_token');
    set({ user: null, token: null });
  },

  hydrate: async () => {
    const token = localStorage.getItem('ncrtc_token');
    if (!token) return;
    try {
      set({ loading: true });
      const user = await getMe();
      set({ user, token, loading: false });
    } catch {
      localStorage.removeItem('ncrtc_token');
      set({ user: null, token: null, loading: false });
    }
  },
}));
