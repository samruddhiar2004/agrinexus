import React, { useState } from 'react';
import { Cpu, Plus, Battery, Radio, Signal, CheckCircle2, AlertCircle, Clock } from 'lucide-react';
import { Device, Greenhouse } from '../types';
import { api } from '../services/api';

interface DevicesProps {
  devices: Device[];
  greenhouses: Greenhouse[];
  onRefresh: () => void;
}

export const Devices: React.FC<DevicesProps> = ({
  devices,
  greenhouses,
  onRefresh
}) => {
  const [showModal, setShowModal] = useState(false);
  const [formData, setFormData] = useState<{
    device_id: string;
    name: string;
    device_type: string;
    greenhouse_id: string;
    status: 'online' | 'offline' | 'warning';
    battery_level: number;
    firmware_version: string;
  }>({
    device_id: '',
    name: '',
    device_type: 'MULTI_SENSOR',
    greenhouse_id: greenhouses[0]?.code || 'GH-001',
    status: 'online',
    battery_level: 100.0,
    firmware_version: 'v2.1.0'
  });

  const handleOpenAdd = () => {
    setFormData({
      device_id: `SENSOR-00${devices.length + 1}`,
      name: 'Auxiliary Climate Node',
      device_type: 'MULTI_SENSOR',
      greenhouse_id: greenhouses[0]?.code || 'GH-001',
      status: 'online',
      battery_level: 98.0,
      firmware_version: 'v2.1.0'
    });
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.registerDevice(formData);
      setShowModal(false);
      onRefresh();
    } catch (err) {
      alert(`Registration error: ${err}`);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">IoT Hardware Edge Nodes</h1>
          <p className="text-xs text-slate-500">
            Real-time operational status, battery levels, and telemetry heartbeat of field sensors.
          </p>
        </div>
        <button
          onClick={handleOpenAdd}
          className="flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white shadow-xs transition-colors"
        >
          <Plus className="h-4 w-4" />
          <span>Provision Device</span>
        </button>
      </div>

      {/* Device Table */}
      <div className="bg-white rounded-xl border border-slate-200 overflow-hidden shadow-xs">
        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase font-semibold text-[10px] tracking-wider">
              <tr>
                <th className="py-3 px-4">Device ID</th>
                <th className="py-3 px-4">Hardware Node</th>
                <th className="py-3 px-4">Assigned Zone</th>
                <th className="py-3 px-4">Type</th>
                <th className="py-3 px-4">Status</th>
                <th className="py-3 px-4">Battery</th>
                <th className="py-3 px-4">Firmware</th>
                <th className="py-3 px-4">Last Seen</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              {devices.map((device) => {
                const isOnline = device.status === 'online';
                return (
                  <tr key={device.device_id} className="hover:bg-slate-50/80 transition-colors">
                    <td className="py-3.5 px-4 font-mono font-bold text-slate-900">
                      {device.device_id}
                    </td>
                    <td className="py-3.5 px-4 font-medium text-slate-800">
                      {device.name}
                    </td>
                    <td className="py-3.5 px-4">
                      <span className="px-2 py-0.5 rounded font-mono font-semibold text-[11px] bg-slate-100 text-slate-700">
                        {device.greenhouse_id}
                      </span>
                    </td>
                    <td className="py-3.5 px-4 font-mono text-[11px] text-slate-500">
                      {device.device_type}
                    </td>
                    <td className="py-3.5 px-4">
                      <span
                        className={`inline-flex items-center gap-1.5 px-2 py-0.5 rounded-full text-[11px] font-semibold border ${
                          isOnline
                            ? 'bg-emerald-50 text-emerald-700 border-emerald-200'
                            : 'bg-slate-100 text-slate-600 border-slate-200'
                        }`}
                      >
                        <span
                          className={`h-1.5 w-1.5 rounded-full ${
                            isOnline ? 'bg-emerald-500 animate-pulse' : 'bg-slate-400'
                          }`}
                        />
                        {device.status}
                      </span>
                    </td>
                    <td className="py-3.5 px-4">
                      <div className="flex items-center gap-1.5 font-medium">
                        <Battery className="h-4 w-4 text-slate-400" />
                        <span>{device.battery_level}%</span>
                      </div>
                    </td>
                    <td className="py-3.5 px-4 font-mono text-[11px] text-slate-500">
                      {device.firmware_version}
                    </td>
                    <td className="py-3.5 px-4 text-slate-400 font-mono text-[11px]">
                      {device.last_seen ? new Date(device.last_seen).toLocaleTimeString() : 'Never'}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </div>

      {/* Provision Modal */}
      {showModal && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-xs flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl border border-slate-200 shadow-xl max-w-md w-full p-6 space-y-4">
            <h3 className="text-lg font-bold text-slate-900">Provision New IoT Hardware Node</h3>
            <form onSubmit={handleSubmit} className="space-y-3 text-xs">
              <div>
                <label className="font-semibold text-slate-700 block mb-1">Unique Hardware ID</label>
                <input
                  type="text"
                  required
                  placeholder="e.g. SOIL-003"
                  value={formData.device_id}
                  onChange={(e) => setFormData({ ...formData, device_id: e.target.value })}
                  className="w-full border border-slate-200 rounded-lg p-2 font-mono"
                />
              </div>

              <div>
                <label className="font-semibold text-slate-700 block mb-1">Device Name / Label</label>
                <input
                  type="text"
                  required
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  className="w-full border border-slate-200 rounded-lg p-2"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="font-semibold text-slate-700 block mb-1">Target Greenhouse</label>
                  <select
                    value={formData.greenhouse_id}
                    onChange={(e) => setFormData({ ...formData, greenhouse_id: e.target.value })}
                    className="w-full border border-slate-200 rounded-lg p-2"
                  >
                    {greenhouses.map((gh) => (
                      <option key={gh.code} value={gh.code}>
                        {gh.code}
                      </option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="font-semibold text-slate-700 block mb-1">Sensor Type</label>
                  <select
                    value={formData.device_type}
                    onChange={(e) => setFormData({ ...formData, device_type: e.target.value })}
                    className="w-full border border-slate-200 rounded-lg p-2"
                  >
                    <option value="MULTI_SENSOR">MULTI_SENSOR</option>
                    <option value="TEMPERATURE">TEMPERATURE</option>
                    <option value="SOIL">SOIL</option>
                    <option value="ENVIRONMENTAL">ENVIRONMENTAL</option>
                  </select>
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-3">
                <button
                  type="button"
                  onClick={() => setShowModal(false)}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 text-slate-700 hover:bg-slate-50"
                >
                  Cancel
                </button>
                <button
                  type="submit"
                  className="px-4 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-700 text-white font-semibold"
                >
                  Provision Node
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
