import { useState, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { MapContainer, TileLayer, Marker, Popup, Polyline, useMap } from 'react-leaflet';
import { Search } from 'lucide-react';
import L from 'leaflet';
import { getLiveVehicles, getVehicleDetail } from '../../api/endpoints';
import type { VehicleLive, VehicleDetail } from '../../types';

// Child component to handle map panning
function MapUpdater({ selectedVehicle, vehicles }: { selectedVehicle: VehicleDetail | null, vehicles: VehicleLive[] | undefined }) {
  const map = useMap();
  useEffect(() => {
    if (selectedVehicle && vehicles) {
      const vLive = vehicles.find(v => v.vehicle_id === selectedVehicle.vehicle_id);
      if (vLive) {
        map.flyTo([vLive.lat, vLive.lng], 14, { animate: true, duration: 1.5 });
      }
    }
  }, [selectedVehicle, vehicles, map]);
  return null;
}

// Custom bus marker icon
const busIcon = (speed: number) => L.divIcon({
  className: '',
  html: `<div style="
    width:32px;height:32px;border-radius:50%;
    background:${speed > 0 ? 'linear-gradient(135deg,#3378ff,#1b5af5)' : 'linear-gradient(135deg,#64748b,#475569)'};
    display:flex;align-items:center;justify-content:center;
    box-shadow:0 4px 12px ${speed > 0 ? 'rgba(51,120,255,0.4)' : 'rgba(0,0,0,0.3)'};
    border:2px solid ${speed > 0 ? '#599bff' : '#94a3b8'};
    font-size:14px;color:white;
  ">🚌</div>`,
  iconSize: [32, 32],
  iconAnchor: [16, 16],
  popupAnchor: [0, -20],
});

// Delhi-NCR center
const NCR_CENTER: [number, number] = [28.65, 77.35];

export default function LiveMapPage() {
  const [selectedVehicle, setSelectedVehicle] = useState<VehicleDetail | null>(null);
  const [searchTerm, setSearchTerm] = useState('');

  const { data: vehicles, isLoading } = useQuery({
    queryKey: ['live-vehicles'],
    queryFn: getLiveVehicles,
    refetchInterval: 7000, // Poll every 7s (matches tick interval)
  });

  const handleMarkerClick = async (v: VehicleLive) => {
    try {
      const detail = await getVehicleDetail(v.vehicle_id);
      setSelectedVehicle(detail);
    } catch {
      // Handle error silently
    }
  };

  return (
    <div className="flex gap-4 h-[calc(100vh-8rem)] animate-fade-in">
      {/* Map */}
      <div className="flex-1 rounded-2xl overflow-hidden border border-surface-700/50 shadow-xl">
        <MapContainer
          center={NCR_CENTER}
          zoom={10}
          className="h-full w-full"
          zoomControl={true}
        >
          <TileLayer
            attribution='&copy; <a href="https://www.openstreetmap.org">OpenStreetMap</a>'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />
          <MapUpdater selectedVehicle={selectedVehicle} vehicles={vehicles} />

          {vehicles?.map(v => (
            <Marker
              key={v.vehicle_id}
              position={[v.lat, v.lng]}
              icon={busIcon(v.speed_kmh)}
              eventHandlers={{ click: () => handleMarkerClick(v) }}
            >
              <Popup>
                <div className="text-sm">
                  <p className="font-bold">{v.reg_no}</p>
                  <p>Speed: {v.speed_kmh} km/h</p>
                  {v.driver_name && <p>Driver: {v.driver_name}</p>}
                  {v.route_code && <p>Route: {v.route_code}</p>}
                </div>
              </Popup>
            </Marker>
          ))}

          {/* Recent pings polyline for selected vehicle */}
          {selectedVehicle && selectedVehicle.recent_pings.length > 1 && (
            <Polyline
              positions={selectedVehicle.recent_pings.map(p => [p.lat, p.lng])}
              pathOptions={{ color: '#3378ff', weight: 3, opacity: 0.7, dashArray: '8 4' }}
            />
          )}
        </MapContainer>
      </div>

      {/* Side Panel */}
      <div className="w-80 flex flex-col gap-4">
        {/* Search */}
        <div className="card">
          <div className="relative">
            <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-surface-400 h-4 w-4" />
            <input
              type="text"
              placeholder="Search Reg No or Route..."
              className="input pl-10 w-full"
              value={searchTerm}
              onChange={e => setSearchTerm(e.target.value)}
            />
          </div>
          {searchTerm && (
            <div className="max-h-32 overflow-y-auto space-y-1 mt-2">
              {vehicles?.filter(v => 
                v.reg_no.toLowerCase().includes(searchTerm.toLowerCase()) || 
                v.route_code?.toLowerCase().includes(searchTerm.toLowerCase())
              ).slice(0, 5).map(v => (
                <button
                  key={v.vehicle_id}
                  onClick={() => { handleMarkerClick(v); setSearchTerm(''); }}
                  className="w-full text-left px-3 py-2 text-sm rounded bg-surface-800 hover:bg-brand-500/20 text-surface-200 transition-colors"
                >
                  <span className="font-bold text-brand-300">{v.reg_no}</span>
                  {v.route_code && <span className="ml-2 text-xs">({v.route_code})</span>}
                </button>
              ))}
            </div>
          )}
        </div>

        {/* Vehicle count */}
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <p className="text-xs text-surface-400 uppercase tracking-wider font-semibold">Tracking</p>
              <p className="text-2xl font-bold text-brand-400">{vehicles?.length || 0}</p>
            </div>
            <span className="text-3xl">🛰️</span>
          </div>
          <p className="text-xs text-surface-500 mt-2">
            Polling every 7s • {isLoading ? 'Updating...' : 'Live'}
          </p>
        </div>

        {/* Selected vehicle detail */}
        {selectedVehicle ? (
          <div className="card flex-1 overflow-y-auto animate-slide-in-right">
            <h3 className="text-sm font-semibold text-surface-300 uppercase tracking-wider mb-3">Vehicle Detail</h3>
            <div className="space-y-3 text-sm">
              <div>
                <span className="text-surface-500">Reg No:</span>
                <span className="ml-2 text-white font-semibold">{selectedVehicle.reg_no}</span>
              </div>
              <div>
                <span className="text-surface-500">Depot:</span>
                <span className="ml-2 text-white">{selectedVehicle.depot_name}</span>
              </div>
              {selectedVehicle.driver_name && (
                <div>
                  <span className="text-surface-500">Driver:</span>
                  <span className="ml-2 text-white">{selectedVehicle.driver_name}</span>
                </div>
              )}
              {selectedVehicle.route_code && (
                <div>
                  <span className="text-surface-500">Route:</span>
                  <span className="ml-2 text-white">{selectedVehicle.route_code} — {selectedVehicle.route_name}</span>
                </div>
              )}
              <div className="pt-2 border-t border-surface-700/50">
                <p className="text-xs text-surface-500 mb-2">Last 30 min pings ({selectedVehicle.recent_pings.length})</p>
                <div className="max-h-48 overflow-y-auto space-y-1">
                  {selectedVehicle.recent_pings.map(p => (
                    <div key={p.id} className="flex justify-between text-xs px-2 py-1 rounded bg-surface-800/50">
                      <span className="text-surface-400 font-mono">{new Date(p.ts).toLocaleTimeString('en-IN')}</span>
                      <span className="text-surface-300">{p.speed_kmh} km/h</span>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>
        ) : (
          <div className="card flex-1 flex items-center justify-center text-surface-500 text-sm text-center">
            <div>
              <p className="text-3xl mb-2">👆</p>
              <p>Click a vehicle marker<br/>to view details</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
