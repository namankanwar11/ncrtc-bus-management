/* ── TypeScript Type Definitions for the NCRTC system ─────── */

export interface User {
  id: number;
  username: string;
  full_name: string;
  role: 'driver' | 'depot_manager' | 'control_room' | 'admin' | 'executive';
  depot_id: number | null;
  phone: string | null;
}

export interface Depot {
  id: number;
  code: string;
  name: string;
  location_lat: number;
  location_lng: number;
  polygon_geojson: string | null;
}

export interface Vehicle {
  id: number;
  reg_no: string;
  depot_id: number;
  status: 'active' | 'maintenance' | 'retired';
}

export interface Stop {
  id: number;
  name: string;
  lat: number;
  lng: number;
}

export interface RouteStop {
  stop_id: number;
  sequence: number;
  planned_offset_min: number;
  stop_name?: string;
  lat?: number;
  lng?: number;
}

export interface Route {
  id: number;
  code: string;
  name: string;
  depot_id: number;
  stops: RouteStop[];
}

export interface Duty {
  id: number;
  date: string;
  vehicle_id: number;
  driver_id: number;
  conductor_id: number | null;
  route_id: number;
  start_time: string;
  end_time: string;
  status: 'scheduled' | 'acknowledged' | 'in_progress' | 'completed' | 'cancelled';
  ack_at: string | null;
  driver_name?: string;
  vehicle_reg_no?: string;
  route_code?: string;
}

export interface GpsPing {
  id: number;
  vehicle_id: number;
  ts: string;
  lat: number;
  lng: number;
  speed_kmh: number;
  ignition_on: boolean;
}

export interface VehicleLive {
  vehicle_id: number;
  reg_no: string;
  lat: number;
  lng: number;
  speed_kmh: number;
  ignition_on: boolean;
  ts: string;
  driver_name: string | null;
  route_code: string | null;
  route_name: string | null;
}

export interface VehicleDetail {
  vehicle_id: number;
  reg_no: string;
  depot_name: string;
  driver_name: string | null;
  route_code: string | null;
  route_name: string | null;
  recent_pings: GpsPing[];
}

export interface IncidentEvent {
  id: number;
  ts: string;
  actor_id: number;
  actor_name: string | null;
  from_status: string | null;
  to_status: string;
  note: string;
}

export interface Incident {
  id: number;
  type: 'breakdown' | 'accident' | 'complaint' | 'panic';
  severity: 'P1' | 'P2' | 'P3';
  status: 'open' | 'acknowledged' | 'in_progress' | 'resolved' | 'closed';
  raised_by: number;
  assigned_to: number | null;
  vehicle_id: number | null;
  depot_id: number;
  description: string;
  created_at: string;
  resolved_at: string | null;
  raised_by_name?: string;
  assigned_to_name?: string;
  events: IncidentEvent[];
}

export interface Notice {
  id: number;
  title: string;
  body: string;
  target_role: string | null;
  target_depot_id: number | null;
  created_by: number;
  created_at: string;
  author_name?: string;
  read_count: number;
  total_target: number;
}
