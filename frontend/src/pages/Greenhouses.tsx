import React, { useState } from 'react';
import { Warehouse, Plus, Edit2, MapPin, Layers, Target, CheckCircle2, AlertTriangle } from 'lucide-react';
import { Greenhouse, GreenhouseSummary } from '../types';
import { api } from '../services/api';

interface GreenhousesProps {
  greenhouses: Greenhouse[];
  summaries: GreenhouseSummary[];
  onSelectGreenhouse: (code: string) => void;
  onRefresh: () => void;
}

export const Greenhouses: React.FC<GreenhousesProps> = ({
  greenhouses,
  summaries,
  onSelectGreenhouse,
  onRefresh
}) => {
  const [showModal, setShowModal] = useState(false);
  const [editingGh, setEditingGh] = useState<Greenhouse | null>(null);
  const [formData, setFormData] = useState({
    code: '',
    name: '',
    location_name: 'Experimental Field 2',
    crop_type: 'Bell Peppers',
    area_sqm: 750,
    target_temp_min: 19.0,
    target_temp_max: 27.0,
    target_humidity_min: 55.0,
    target_humidity_max: 75.0,
    target_soil_moisture_min: 45.0,
    target_soil_moisture_max: 70.0
  });

  const handleOpenAdd = () => {
    setEditingGh(null);
    setFormData({
      code: `GH-00${greenhouses.length + 1}`,
      name: '',
      location_name: 'Experimental Sector 3',
      crop_type: 'Cucumbers & Herbs',
      area_sqm: 600,
      target_temp_min: 20.0,
      target_temp_max: 28.0,
      target_humidity_min: 50.0,
      target_humidity_max: 75.0,
      target_soil_moisture_min: 40.0,
      target_soil_moisture_max: 70.0
    });
    setShowModal(true);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      if (editingGh) {
        await api.updateGreenhouse(editingGh.code, formData);
      } else {
        await api.createGreenhouse(formData);
      }
      setShowModal(false);
      onRefresh();
    } catch (err) {
      alert(`Operation failed: ${err}`);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-900">Greenhouse Facility Management</h1>
          <p className="text-xs text-slate-500">
            Configure climate envelopes, agronomic crop targets, and sensor associations.
          </p>
        </div>
        <button
          onClick={handleOpenAdd}
          className="flex items-center gap-1.5 px-3.5 py-2 rounded-lg text-xs font-semibold bg-emerald-600 hover:bg-emerald-700 text-white shadow-xs transition-colors"
        >
          <Plus className="h-4 w-4" />
          <span>Register Greenhouse</span>
        </button>
      </div>

      {/* Grid of Greenhouses */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {greenhouses.map((gh) => {
          const summary = summaries.find((s) => s.code === gh.code);
          const isCritical = summary?.status === 'critical';
          const isWarning = summary?.status === 'warning';

          return (
            <div
              key={gh.code}
              className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs hover:shadow-md transition-all flex flex-col justify-between"
            >
              <div>
                {/* Title & Status */}
                <div className="flex items-start justify-between">
                  <div>
                    <span className="px-2 py-0.5 text-xs font-mono font-bold rounded bg-slate-100 text-slate-700">
                      {gh.code}
                    </span>
                    <h2 className="text-base font-bold text-slate-900 mt-1.5">{gh.name}</h2>
                    <div className="flex items-center gap-1 text-xs text-slate-400 mt-0.5">
                      <MapPin className="h-3 w-3" />
                      <span>{gh.location_name}</span>
                    </div>
                  </div>

                  <span
                    className={`px-2 py-0.5 text-[11px] font-semibold rounded-full border ${
                      isCritical
                        ? 'bg-rose-50 text-rose-700 border-rose-200'
                        : isWarning
                        ? 'bg-amber-50 text-amber-700 border-amber-200'
                        : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                    }`}
                  >
                    {isCritical ? 'Critical' : isWarning ? 'Warning' : 'Optimal'}
                  </span>
                </div>

                {/* Key specs */}
                <div className="mt-4 grid grid-cols-2 gap-3 py-3 border-y border-slate-100 text-xs">
                  <div>
                    <span className="text-slate-400 block">Cultivated Crop</span>
                    <span className="font-semibold text-slate-800">{gh.crop_type}</span>
                  </div>
                  <div>
                    <span className="text-slate-400 block">Covered Footprint</span>
                    <span className="font-semibold text-slate-800">{gh.area_sqm} m²</span>
                  </div>
                  <div>
                    <span className="text-slate-400 block">Sensor Nodes</span>
                    <span className="font-semibold text-slate-800">
                      {summary?.devices_count ?? 3} Devices Active
                    </span>
                  </div>
                  <div>
                    <span className="text-slate-400 block">Active Alerts</span>
                    <span
                      className={`font-semibold ${
                        (summary?.active_alerts_count || 0) > 0 ? 'text-rose-600' : 'text-emerald-600'
                      }`}
                    >
                      {summary?.active_alerts_count ?? 0} Unresolved
                    </span>
                  </div>
                </div>

                {/* Target Envelope */}
                <div className="mt-4 space-y-2">
                  <div className="flex items-center gap-1 text-[11px] font-semibold text-slate-500 uppercase tracking-wider">
                    <Target className="h-3.5 w-3.5" />
                    <span>Agronomic Target Envelopes</span>
                  </div>
                  <div className="space-y-1 text-xs text-slate-600 bg-slate-50 p-2.5 rounded-lg border border-slate-100 font-mono">
                    <div className="flex justify-between">
                      <span>Air Temp:</span>
                      <span className="font-semibold text-slate-800">
                        {gh.target_temp_min}°C – {gh.target_temp_max}°C
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span>Relative Humidity:</span>
                      <span className="font-semibold text-slate-800">
                        {gh.target_humidity_min}% – {gh.target_humidity_max}%
                      </span>
                    </div>
                    <div className="flex justify-between">
                      <span>Soil Moisture:</span>
                      <span className="font-semibold text-slate-800">
                        {gh.target_soil_moisture_min}% – {gh.target_soil_moisture_max}%
                      </span>
                    </div>
                  </div>
                </div>
              </div>

              {/* Actions */}
              <div className="mt-5 pt-3 border-t border-slate-100 flex items-center justify-between">
                <button
                  onClick={() => onSelectGreenhouse(gh.code)}
                  className="text-xs font-semibold text-emerald-600 hover:text-emerald-700"
                >
                  Select as Active Zone →
                </button>
                <button
                  onClick={() => {
                    setEditingGh(gh);
                    setFormData({
                      code: gh.code,
                      name: gh.name,
                      location_name: gh.location_name,
                      crop_type: gh.crop_type,
                      area_sqm: gh.area_sqm,
                      target_temp_min: gh.target_temp_min,
                      target_temp_max: gh.target_temp_max,
                      target_humidity_min: gh.target_humidity_min,
                      target_humidity_max: gh.target_humidity_max,
                      target_soil_moisture_min: gh.target_soil_moisture_min,
                      target_soil_moisture_max: gh.target_soil_moisture_max
                    });
                    setShowModal(true);
                  }}
                  className="p-1.5 text-slate-400 hover:text-slate-600 rounded-md hover:bg-slate-100"
                  title="Edit thresholds"
                >
                  <Edit2 className="h-3.5 w-3.5" />
                </button>
              </div>
            </div>
          );
        })}
      </div>

      {/* Modal for Add/Edit */}
      {showModal && (
        <div className="fixed inset-0 bg-slate-900/50 backdrop-blur-xs flex items-center justify-center z-50 p-4">
          <div className="bg-white rounded-xl border border-slate-200 shadow-xl max-w-lg w-full p-6 space-y-4">
            <h3 className="text-lg font-bold text-slate-900">
              {editingGh ? `Edit Envelope: ${editingGh.code}` : 'Register New Greenhouse'}
            </h3>
            <form onSubmit={handleSubmit} className="space-y-4 text-xs">
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="font-semibold text-slate-700 block mb-1">Code</label>
                  <input
                    type="text"
                    required
                    disabled={!!editingGh}
                    value={formData.code}
                    onChange={(e) => setFormData({ ...formData, code: e.target.value })}
                    className="w-full border border-slate-200 rounded-lg p-2 font-mono text-xs focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-500"
                  />
                </div>
                <div>
                  <label className="font-semibold text-slate-700 block mb-1">Crop Type</label>
                  <input
                    type="text"
                    required
                    value={formData.crop_type}
                    onChange={(e) => setFormData({ ...formData, crop_type: e.target.value })}
                    className="w-full border border-slate-200 rounded-lg p-2 text-xs focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-500"
                  />
                </div>
              </div>

              <div>
                <label className="font-semibold text-slate-700 block mb-1">Name</label>
                <input
                  type="text"
                  required
                  value={formData.name}
                  onChange={(e) => setFormData({ ...formData, name: e.target.value })}
                  placeholder="e.g. Gamma Hydroponic Lab"
                  className="w-full border border-slate-200 rounded-lg p-2 text-xs focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-500"
                />
              </div>

              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label className="font-semibold text-slate-700 block mb-1">Location</label>
                  <input
                    type="text"
                    value={formData.location_name}
                    onChange={(e) => setFormData({ ...formData, location_name: e.target.value })}
                    className="w-full border border-slate-200 rounded-lg p-2 text-xs"
                  />
                </div>
                <div>
                  <label className="font-semibold text-slate-700 block mb-1">Area (m²)</label>
                  <input
                    type="number"
                    value={formData.area_sqm}
                    onChange={(e) => setFormData({ ...formData, area_sqm: Number(e.target.value) })}
                    className="w-full border border-slate-200 rounded-lg p-2 text-xs"
                  />
                </div>
              </div>

              <div className="p-3 bg-slate-50 rounded-lg border border-slate-200 space-y-2">
                <span className="font-semibold text-slate-700 block">Microclimate Targets</span>
                <div className="grid grid-cols-2 gap-2">
                  <div>
                    <span className="text-[10px] text-slate-500">Min Temp (°C)</span>
                    <input
                      type="number"
                      step="0.5"
                      value={formData.target_temp_min}
                      onChange={(e) => setFormData({ ...formData, target_temp_min: Number(e.target.value) })}
                      className="w-full border border-slate-200 rounded p-1 text-xs"
                    />
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-500">Max Temp (°C)</span>
                    <input
                      type="number"
                      step="0.5"
                      value={formData.target_temp_max}
                      onChange={(e) => setFormData({ ...formData, target_temp_max: Number(e.target.value) })}
                      className="w-full border border-slate-200 rounded p-1 text-xs"
                    />
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-500">Min Humidity (%)</span>
                    <input
                      type="number"
                      value={formData.target_humidity_min}
                      onChange={(e) => setFormData({ ...formData, target_humidity_min: Number(e.target.value) })}
                      className="w-full border border-slate-200 rounded p-1 text-xs"
                    />
                  </div>
                  <div>
                    <span className="text-[10px] text-slate-500">Max Humidity (%)</span>
                    <input
                      type="number"
                      value={formData.target_humidity_max}
                      onChange={(e) => setFormData({ ...formData, target_humidity_max: Number(e.target.value) })}
                      className="w-full border border-slate-200 rounded p-1 text-xs"
                    />
                  </div>
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-2">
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
                  {editingGh ? 'Save Changes' : 'Create Greenhouse'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
};
