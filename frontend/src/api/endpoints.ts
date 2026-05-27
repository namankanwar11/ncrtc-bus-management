/**
 * API endpoint functions — typed wrappers around axios calls.
 */
import api from './client';
import type {
  User, Depot, Vehicle, Route, Duty, VehicleLive,
  VehicleDetail, GpsPing, Incident, Notice,
} from '../types';

// ── Auth ──────────────────────────────────────────────────────
export const login = async (username: string, password: string) => {
  const form = new URLSearchParams();
  form.append('username', username);
  form.append('password', password);
  const { data } = await api.post('/auth/login', form, {
    headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
  });
  return data as { access_token: string; token_type: string };
};

export const getMe = async () => {
  const { data } = await api.get('/auth/me');
  return data as User;
};

// ── Admin ─────────────────────────────────────────────────────
export const getDepots = async () => (await api.get('/admin/depots')).data as Depot[];
export const getVehicles = async (depotId?: number) => {
  const params = depotId ? { depot_id: depotId } : {};
  return (await api.get('/admin/vehicles', { params })).data as Vehicle[];
};
export const getUsers = async (role?: string) => {
  const params = role ? { role } : {};
  return (await api.get('/admin/users', { params })).data as User[];
};
export const getRoutes = async (depotId?: number) => {
  const params = depotId ? { depot_id: depotId } : {};
  return (await api.get('/admin/routes', { params })).data as Route[];
};

// ── AVLS ──────────────────────────────────────────────────────
export const getLiveVehicles = async () =>
  (await api.get('/avls/live')).data as VehicleLive[];

export const getVehicleDetail = async (id: number) =>
  (await api.get(`/avls/vehicle/${id}`)).data as VehicleDetail;

export const getVehicleHistory = async (id: number, date: string) =>
  (await api.get(`/avls/history/${id}`, { params: { date } })).data as GpsPing[];

// ── Scheduling ────────────────────────────────────────────────
export const getDuties = async (date?: string, depotId?: number) => {
  const params: Record<string, string | number> = {};
  if (date) params.target_date = date;
  if (depotId) params.depot_id = depotId;
  return (await api.get('/scheduling/duties', { params })).data as Duty[];
};

export const createDuty = async (data: {
  date: string;
  vehicle_id: number;
  driver_id: number;
  conductor_id?: number;
  route_id: number;
  start_time: string;
  end_time: string;
}) => (await api.post('/scheduling/duties', data)).data as Duty;

export const getMyDuties = async () =>
  (await api.get('/scheduling/my-duties')).data as Duty[];

export const acknowledgeDuty = async (dutyId: number) =>
  (await api.post('/scheduling/duties/acknowledge', { duty_id: dutyId })).data as Duty;

// ── Incidents ─────────────────────────────────────────────────
export const getIncidents = async (status?: string) => {
  const params = status ? { status } : {};
  return (await api.get('/incidents/', { params })).data as Incident[];
};

export const getIncident = async (id: number) =>
  (await api.get(`/incidents/${id}`)).data as Incident;

export const createIncident = async (data: {
  type: string; severity: string; depot_id: number;
  description: string; vehicle_id?: number;
}) => (await api.post('/incidents/', data)).data as Incident;

export const panicButton = async (data: {
  lat: number; lng: number; vehicle_id: number; description?: string;
}) => (await api.post('/incidents/panic', data)).data as Incident;

export const updateIncidentStatus = async (id: number, data: {
  to_status: string; note: string; assigned_to?: number;
}) => (await api.put(`/incidents/${id}/status`, data)).data as Incident;

// ── CMS ───────────────────────────────────────────────────────
export const getNotices = async () =>
  (await api.get('/notices/')).data as Notice[];

export const getUnreadNotices = async () =>
  (await api.get('/notices/unread')).data as Notice[];

export const markNoticeRead = async (id: number) =>
  (await api.post(`/notices/${id}/read`)).data;

export const createNotice = async (data: {
  title: string; body: string; target_role?: string; target_depot_id?: number;
}) => (await api.post('/notices/', data)).data as Notice;
