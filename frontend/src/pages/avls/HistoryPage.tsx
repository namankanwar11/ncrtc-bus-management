import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { MapContainer, TileLayer, Polyline, CircleMarker, Popup } from 'react-leaflet';
import { getVehicles, getVehicleHistory } from '../../api/endpoints';
import type { GpsPing } from '../../types';

const NCR_CENTER: [number, number] = [28.65, 77.35];

export default function HistoryPage() {
  const [vehicleId, setVehicleId] = useState<number | null>(null);
  const [date, setDate] = useState(
    new Date(Date.now() - 86400000).toISOString().split('T')[0] // Yesterday
  );

  const { data: vehicles } = useQuery({
    queryKey: ['vehicles'],
    queryFn: () => getVehicles(),
  });

  const { data: pings, isLoading } = useQuery({
    queryKey: ['gps-history', vehicleId, date],
    queryFn: () => getVehicleHistory(vehicleId!, date),
    enabled: !!vehicleId && !!date,
  });

  const pathPositions = pings?.map(p => [p.lat, p.lng] as [number, number]) || [];

  return (
    <div className="space-y-4 animate-fade-in">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-white">GPS History</h1>
          <p className="text-sm text-surface-400">Replay a vehicle's path on a past date</p>
        </div>

        <div className="flex items-center gap-3">
          <select
            value={vehicleId || ''}
            onChange={e => setVehicleId(Number(e.target.value))}
            className="input w-56"
          >
            <option value="">Select Vehicle</option>
            {vehicles?.map(v => (
              <option key={v.id} value={v.id}>{v.reg_no}</option>
            ))}
          </select>
          <input
            type="date"
            value={date}
            onChange={e => setDate(e.target.value)}
            className="input w-44"
          />
        </div>
      </div>

      <div className="h-[calc(100vh-14rem)] rounded-2xl overflow-hidden border border-surface-700/50 shadow-xl relative">
        {isLoading && (
          <div className="absolute inset-0 z-[999] flex items-center justify-center bg-surface-900/60 backdrop-blur-sm">
            <div className="animate-spin rounded-full h-8 w-8 border-2 border-brand-500 border-t-transparent" />
          </div>
        )}

        <MapContainer center={NCR_CENTER} zoom={10} className="h-full w-full">
          <TileLayer
            attribution='&copy; OpenStreetMap'
            url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
          />

          {/* Path polyline */}
          {pathPositions.length > 1 && (
            <Polyline
              positions={pathPositions}
              pathOptions={{
                color: '#3378ff',
                weight: 4,
                opacity: 0.8,
              }}
            />
          )}

          {/* Ping dots */}
          {pings?.map((p, i) => (
            <CircleMarker
              key={p.id}
              center={[p.lat, p.lng]}
              radius={i === 0 || i === pings.length - 1 ? 6 : 3}
              pathOptions={{
                color: i === 0 ? '#10b981' : i === pings.length - 1 ? '#ef4444' : '#3378ff',
                fillColor: i === 0 ? '#10b981' : i === pings.length - 1 ? '#ef4444' : '#3378ff',
                fillOpacity: 0.8,
                weight: i === 0 || i === pings.length - 1 ? 3 : 1,
              }}
            >
              <Popup>
                <div className="text-sm">
                  <p className="font-semibold">
                    {i === 0 ? '🟢 Start' : i === pings.length - 1 ? '🔴 End' : `Ping #${i + 1}`}
                  </p>
                  <p>Time: {new Date(p.ts).toLocaleTimeString('en-IN')}</p>
                  <p>Speed: {p.speed_kmh} km/h</p>
                </div>
              </Popup>
            </CircleMarker>
          ))}
        </MapContainer>

        {/* Info overlay */}
        {pings && pings.length > 0 && (
          <div className="absolute bottom-4 left-4 z-[999] glass rounded-xl px-4 py-3 text-sm space-y-1">
            <p className="text-surface-300"><span className="text-accent-green">●</span> Start: {new Date(pings[0].ts).toLocaleTimeString('en-IN')}</p>
            <p className="text-surface-300"><span className="text-accent-red">●</span> End: {new Date(pings[pings.length - 1].ts).toLocaleTimeString('en-IN')}</p>
            <p className="text-surface-400">{pings.length} pings recorded</p>
          </div>
        )}

        {!vehicleId && (
          <div className="absolute inset-0 z-[999] flex items-center justify-center bg-surface-900/40 backdrop-blur-sm">
            <div className="text-center text-surface-400">
              <p className="text-4xl mb-3">📍</p>
              <p className="font-medium">Select a vehicle and date</p>
              <p className="text-sm">to view its GPS trail</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
