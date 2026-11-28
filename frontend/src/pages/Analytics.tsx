import React, { useState } from 'react';
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  Legend,
  ResponsiveContainer
} from 'recharts';
import { Download } from 'lucide-react';
import { TimeseriesPoint, TelemetryStatistics } from '../types';
import { api } from '../services/api';

interface AnalyticsProps {
  greenhouseId: string;
  timeseries: TimeseriesPoint[];
  statistics?: TelemetryStatistics | null;
  onRefresh: () => void;
}

export const Analytics: React.FC<AnalyticsProps> = ({
  greenhouseId,
  timeseries,
  statistics
}) => {
  const [selectedMetric, setSelectedMetric] = useState<
    'temperature' | 'humidity' | 'soil_moisture' | 'light_intensity' | 'soil_ph' | 'ec'
  >('temperature');

  const metricConfig = {
    temperature: { label: 'Air Temperature', unit: '°C', color: '#f59e0b', domain: [10, 45] },
    humidity: { label: 'Relative Humidity', unit: '%', color: '#0284c7', domain: [20, 100] },
    soil_moisture: { label: 'Soil Moisture', unit: '%', color: '#10b981', domain: [10, 100] },
    light_intensity: { label: 'Light (PAR)', unit: 'Lux', color: '#eab308', domain: [0, 80000] },
    soil_ph: { label: 'Soil pH', unit: 'pH', color: '#8b5cf6', domain: [4, 9] },
    ec: { label: 'Electrical Conductivity', unit: 'mS/cm', color: '#ec4899', domain: [0.5, 3.5] }
  };

  const currentCfg = metricConfig[selectedMetric];

  return (
    <div className="space-y-6">
      {/* Header & Metric Tabs */}
      <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="flex items-center gap-3">
            <h1 className="text-xl font-bold text-slate-900">Environmental & Soil Sensor Analytics</h1>
            <a
              href={api.getExportCsvUrl(greenhouseId)}
              download
              className="inline-flex items-center gap-1.5 px-2.5 py-1 text-xs font-semibold rounded-md bg-emerald-50 text-emerald-700 border border-emerald-200 hover:bg-emerald-100 transition-colors"
            >
              <Download className="h-3 w-3" />
              <span>Export CSV</span>
            </a>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Microclimate trends, diurnal oscillation patterns, and historical statistics for {greenhouseId}.
          </p>
        </div>

        {/* Metric Selector Pills */}
        <div className="flex flex-wrap gap-1.5 bg-slate-100 p-1 rounded-lg border border-slate-200 text-xs font-semibold">
          {(Object.keys(metricConfig) as Array<keyof typeof metricConfig>).map((key) => (
            <button
              key={key}
              onClick={() => setSelectedMetric(key)}
              className={`px-3 py-1.5 rounded-md transition-all ${
                selectedMetric === key
                  ? 'bg-white text-slate-900 shadow-xs border border-slate-200'
                  : 'text-slate-600 hover:text-slate-900'
              }`}
            >
              {metricConfig[key].label}
            </button>
          ))}
        </div>
      </div>

      {/* Main Historical Chart */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-base font-bold text-slate-900">{currentCfg.label} Chronology</h2>
            <p className="text-xs text-slate-500">
              Granular observations captured at high-frequency intervals ({currentCfg.unit})
            </p>
          </div>
          <span className="text-xs font-semibold px-2.5 py-1 rounded-md bg-slate-100 text-slate-700">
            Window: Sliding 24 Hours
          </span>
        </div>

        <div className="h-80 w-full">
          {timeseries.length === 0 ? (
            <div className="h-full flex items-center justify-center text-slate-400 text-sm">
              No historical data points available yet. Start the IoT simulator to stream data.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={timeseries}>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="timestamp" stroke="#94a3b8" fontSize={11} tickMargin={8} />
                <YAxis stroke="#94a3b8" fontSize={11} domain={currentCfg.domain as any} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#ffffff',
                    borderRadius: '8px',
                    borderColor: '#e2e8f0',
                    fontSize: '12px',
                    boxShadow: '0 4px 6px -1px rgb(0 0 0 / 0.1)'
                  }}
                />
                <Legend wrapperStyle={{ fontSize: '12px', paddingTop: '10px' }} />
                <Line
                  type="monotone"
                  dataKey={selectedMetric}
                  name={`${currentCfg.label} (${currentCfg.unit})`}
                  stroke={currentCfg.color}
                  strokeWidth={2.5}
                  dot={{ r: 2 }}
                  activeDot={{ r: 5 }}
                />
              </LineChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      {/* Agronomic Statistical Table */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs">
        <h2 className="text-base font-bold text-slate-900 mb-1">
          24-Hour Statistical Dispersion & Moving Averages
        </h2>
        <p className="text-xs text-slate-500 mb-4">
          Calculated by the backend analytics engine over all registered readings.
        </p>

        <div className="overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="bg-slate-50 border-b border-slate-200 text-slate-500 uppercase font-semibold text-[10px] tracking-wider">
              <tr>
                <th className="py-2.5 px-4">Metric Parameter</th>
                <th className="py-2.5 px-4">Current Reading</th>
                <th className="py-2.5 px-4">24h Minimum</th>
                <th className="py-2.5 px-4">24h Average</th>
                <th className="py-2.5 px-4">24h Maximum</th>
                <th className="py-2.5 px-4">Status Envelope</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100 text-slate-700">
              <tr>
                <td className="py-3 px-4 font-semibold text-slate-900">Air Temperature (°C)</td>
                <td className="py-3 px-4 font-mono font-bold text-amber-600">
                  {statistics?.temperature?.latest ?? '--'} °C
                </td>
                <td className="py-3 px-4 font-mono">{statistics?.temperature?.min ?? '--'} °C</td>
                <td className="py-3 px-4 font-mono">{statistics?.temperature?.avg ?? '--'} °C</td>
                <td className="py-3 px-4 font-mono">{statistics?.temperature?.max ?? '--'} °C</td>
                <td className="py-3 px-4">
                  <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-800">
                    Normal
                  </span>
                </td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-semibold text-slate-900">Relative Humidity (%)</td>
                <td className="py-3 px-4 font-mono font-bold text-sky-600">
                  {statistics?.humidity?.latest ?? '--'} %
                </td>
                <td className="py-3 px-4 font-mono">{statistics?.humidity?.min ?? '--'} %</td>
                <td className="py-3 px-4 font-mono">{statistics?.humidity?.avg ?? '--'} %</td>
                <td className="py-3 px-4 font-mono">{statistics?.humidity?.max ?? '--'} %</td>
                <td className="py-3 px-4">
                  <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-800">
                    Normal
                  </span>
                </td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-semibold text-slate-900">Soil Moisture (%)</td>
                <td className="py-3 px-4 font-mono font-bold text-emerald-600">
                  {statistics?.soil_moisture?.latest ?? '--'} %
                </td>
                <td className="py-3 px-4 font-mono">{statistics?.soil_moisture?.min ?? '--'} %</td>
                <td className="py-3 px-4 font-mono">{statistics?.soil_moisture?.avg ?? '--'} %</td>
                <td className="py-3 px-4 font-mono">{statistics?.soil_moisture?.max ?? '--'} %</td>
                <td className="py-3 px-4">
                  <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-800">
                    Adequate
                  </span>
                </td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-semibold text-slate-900">Soil pH</td>
                <td className="py-3 px-4 font-mono font-bold text-indigo-600">
                  {statistics?.soil_ph?.latest ?? '--'}
                </td>
                <td className="py-3 px-4 font-mono">{statistics?.soil_ph?.min ?? '--'}</td>
                <td className="py-3 px-4 font-mono">{statistics?.soil_ph?.avg ?? '--'}</td>
                <td className="py-3 px-4 font-mono">{statistics?.soil_ph?.max ?? '--'}</td>
                <td className="py-3 px-4">
                  <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-800">
                    Slightly Acidic (Target)
                  </span>
                </td>
              </tr>
              <tr>
                <td className="py-3 px-4 font-semibold text-slate-900">Conductivity (mS/cm)</td>
                <td className="py-3 px-4 font-mono font-bold text-purple-600">
                  {statistics?.ec?.latest ?? '--'} mS/cm
                </td>
                <td className="py-3 px-4 font-mono">{statistics?.ec?.min ?? '--'} mS/cm</td>
                <td className="py-3 px-4 font-mono">{statistics?.ec?.avg ?? '--'} mS/cm</td>
                <td className="py-3 px-4 font-mono">{statistics?.ec?.max ?? '--'} mS/cm</td>
                <td className="py-3 px-4">
                  <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-800">
                    Optimal Fertigation
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};
