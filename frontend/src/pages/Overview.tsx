import React from 'react';
import {
  Thermometer,
  Droplets,
  Sprout,
  Sun,
  TestTube,
  Zap,
  AlertTriangle,
  Lightbulb,
  CheckCircle2,
  Clock,
  ArrowRight
} from 'lucide-react';
import {
  ResponsiveContainer,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
  Legend
} from 'recharts';
import { MetricCard } from '../components/MetricCard';
import { VpdCard } from '../components/VpdCard';
import { DiseaseRiskMatrix } from '../components/DiseaseRiskMatrix';
import { CropForecastCard } from '../components/CropForecastCard';
import { ActuatorControlPanel } from '../components/ActuatorControlPanel';
import {
  SensorReading,
  Alert,
  Recommendation,
  TimeseriesPoint,
  SystemStatus,
  Greenhouse,
  ActuatorSystem,
  DiagnosticsResponse
} from '../types';

interface OverviewProps {
  greenhouse?: Greenhouse;
  latestReading?: SensorReading | null;
  timeseries: TimeseriesPoint[];
  alerts: Alert[];
  recommendations: Recommendation[];
  systemStatus?: SystemStatus | null;
  actuatorSystem?: ActuatorSystem | null;
  diagnostics?: DiagnosticsResponse | null;
  onResolveAlert: (alertId: string) => void;
  onToggleActuator: (actuatorId: string) => void;
  onToggleMode: (mode: 'AUTO' | 'MANUAL') => void;
  onNavigateTab: (tab: string) => void;
}

export const Overview: React.FC<OverviewProps> = ({
  greenhouse,
  latestReading,
  timeseries,
  alerts,
  recommendations,
  systemStatus,
  actuatorSystem,
  diagnostics,
  onResolveAlert,
  onToggleActuator,
  onToggleMode,
  onNavigateTab
}) => {
  // Determine metric statuses based on thresholds
  const tempStatus =
    !latestReading?.temperature
      ? 'neutral'
      : latestReading.temperature < 15 || latestReading.temperature > 35
      ? 'critical'
      : latestReading.temperature < 18 || latestReading.temperature > 28
      ? 'warning'
      : 'optimal';

  const humidityStatus =
    !latestReading?.humidity
      ? 'neutral'
      : latestReading.humidity < 40 || latestReading.humidity > 85
      ? 'warning'
      : 'optimal';

  const moistureStatus =
    !latestReading?.soil_moisture
      ? 'neutral'
      : latestReading.soil_moisture < 25
      ? 'critical'
      : latestReading.soil_moisture < 40 || latestReading.soil_moisture > 75
      ? 'warning'
      : 'optimal';

  const phStatus =
    !latestReading?.soil_ph
      ? 'neutral'
      : latestReading.soil_ph < 5.5 || latestReading.soil_ph > 7.5
      ? 'warning'
      : 'optimal';

  return (
    <div className="space-y-6">
      {/* Top Banner / Zone Summary */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs flex flex-col md:flex-row md:items-center md:justify-between gap-4">
        <div>
          <div className="flex items-center gap-2">
            <span className="px-2 py-0.5 text-xs font-semibold rounded bg-emerald-100 text-emerald-800">
              {greenhouse?.code || 'GH-001'}
            </span>
            <h1 className="text-xl font-bold text-slate-900">
              {greenhouse?.name || 'High-Tech Solanaceae Zone'}
            </h1>
          </div>
          <p className="text-xs text-slate-500 mt-1">
            Crop:{' '}
            <span className="font-semibold text-slate-700">
              {greenhouse?.crop_type || 'Heirloom Tomatoes'}
            </span>{' '}
            | Area:{' '}
            <span className="font-semibold text-slate-700">
              {greenhouse?.area_sqm || 1200} m²
            </span>{' '}
            | Facility: {greenhouse?.location_name || 'North Sector Experimental Complex'}
          </p>
        </div>

        {/* Global Platform Counters */}
        <div className="flex items-center gap-4 text-xs">
          <div className="bg-slate-50 border border-slate-200 px-3 py-2 rounded-lg text-center">
            <span className="text-slate-400 block uppercase font-medium text-[10px]">Active Nodes</span>
            <span className="text-base font-bold text-slate-800">
              {systemStatus?.online_devices || 3} / {systemStatus?.total_devices || 3}
            </span>
          </div>
          <div className="bg-slate-50 border border-slate-200 px-3 py-2 rounded-lg text-center">
            <span className="text-slate-400 block uppercase font-medium text-[10px]">Readings Logged</span>
            <span className="text-base font-bold text-slate-800">
              {systemStatus?.total_readings || 0}
            </span>
          </div>
          <div className="bg-rose-50 border border-rose-200 px-3 py-2 rounded-lg text-center">
            <span className="text-rose-500 block uppercase font-medium text-[10px]">Active Alerts</span>
            <span className="text-base font-bold text-rose-700">
              {alerts.length}
            </span>
          </div>
        </div>
      </div>

      {/* Primary Telemetry Metric Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-6 gap-4">
        <MetricCard
          title="Air Temperature"
          value={latestReading?.temperature}
          unit="°C"
          targetRange="18 - 28°C"
          status={tempStatus}
          icon={Thermometer}
          iconBgColor="bg-amber-50 border-amber-100"
          iconColor="text-amber-600"
        />
        <MetricCard
          title="Air Humidity"
          value={latestReading?.humidity}
          unit="%"
          targetRange="50 - 75%"
          status={humidityStatus}
          icon={Droplets}
          iconBgColor="bg-sky-50 border-sky-100"
          iconColor="text-sky-600"
        />
        <MetricCard
          title="Soil Moisture"
          value={latestReading?.soil_moisture}
          unit="%"
          targetRange="40 - 70%"
          status={moistureStatus}
          icon={Sprout}
          iconBgColor="bg-emerald-50 border-emerald-100"
          iconColor="text-emerald-600"
        />
        <MetricCard
          title="Light (PAR)"
          value={latestReading?.light_intensity ? Math.round(latestReading.light_intensity).toLocaleString() : '--'}
          unit="Lux"
          targetRange="Full Sun"
          status="optimal"
          icon={Sun}
          iconBgColor="bg-yellow-50 border-yellow-100"
          iconColor="text-yellow-600"
        />
        <MetricCard
          title="Substrate pH"
          value={latestReading?.soil_ph}
          unit="pH"
          targetRange="6.0 - 6.8"
          status={phStatus}
          icon={TestTube}
          iconBgColor="bg-indigo-50 border-indigo-100"
          iconColor="text-indigo-600"
        />
        <MetricCard
          title="Conductivity (EC)"
          value={latestReading?.ec}
          unit="mS/cm"
          targetRange="1.2 - 2.2"
          status="optimal"
          icon={Zap}
          iconBgColor="bg-purple-50 border-purple-100"
          iconColor="text-purple-600"
        />
      </div>

      {/* Advanced Agronomy Diagnostics: VPD, Crop Pathogen Risk & Phenology Forecast */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        <VpdCard vpd={diagnostics?.vpd} />
        <DiseaseRiskMatrix risks={diagnostics?.disease_risks} />
        <CropForecastCard forecast={diagnostics?.crop_growth_and_yield} />
      </div>

      {/* Real-time Multi-Metric Chart */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-base font-bold text-slate-900">Real-Time Microclimate Telemetry</h2>
            <p className="text-xs text-slate-500">
              Live continuous telemetry stream (Temperature, Humidity, Soil Moisture)
            </p>
          </div>
          <button
            onClick={() => onNavigateTab('analytics')}
            className="flex items-center gap-1 text-xs font-semibold text-emerald-600 hover:text-emerald-700"
          >
            <span>Deep Analytics</span>
            <ArrowRight className="h-3.5 w-3.5" />
          </button>
        </div>

        <div className="h-72 w-full">
          {timeseries.length === 0 ? (
            <div className="h-full flex flex-col items-center justify-center text-slate-400 gap-2">
              <Clock className="h-8 w-8 animate-spin" />
              <p className="text-sm">Awaiting incoming sensor telemetry from simulator...</p>
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={timeseries}>
                <defs>
                  <linearGradient id="tempGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#f59e0b" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#f59e0b" stopOpacity={0.0} />
                  </linearGradient>
                  <linearGradient id="humGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#0284c7" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#0284c7" stopOpacity={0.0} />
                  </linearGradient>
                  <linearGradient id="moistGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%" stopColor="#10b981" stopOpacity={0.3} />
                    <stop offset="95%" stopColor="#10b981" stopOpacity={0.0} />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#f1f5f9" />
                <XAxis dataKey="timestamp" stroke="#94a3b8" fontSize={11} tickMargin={8} />
                <YAxis stroke="#94a3b8" fontSize={11} domain={[0, 100]} />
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
                <Area
                  type="monotone"
                  dataKey="temperature"
                  name="Temperature (°C)"
                  stroke="#f59e0b"
                  strokeWidth={2}
                  fillOpacity={1}
                  fill="url(#tempGrad)"
                />
                <Area
                  type="monotone"
                  dataKey="humidity"
                  name="Humidity (%)"
                  stroke="#0284c7"
                  strokeWidth={2}
                  fillOpacity={1}
                  fill="url(#humGrad)"
                />
                <Area
                  type="monotone"
                  dataKey="soil_moisture"
                  name="Soil Moisture (%)"
                  stroke="#10b981"
                  strokeWidth={2}
                  fillOpacity={1}
                  fill="url(#moistGrad)"
                />
              </AreaChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      {/* Autonomous Mechanical Actuators & Microclimate Controls */}
      <ActuatorControlPanel
        actuatorSystem={actuatorSystem}
        greenhouseId={greenhouse?.code || 'GH-001'}
        onToggleActuator={onToggleActuator}
        onToggleMode={onToggleMode}
      />

      {/* Lower Split Grid: Active Alerts & Agricultural Recommendations */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Active Alerts Panel */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <div className="p-2 rounded-lg bg-rose-50 border border-rose-200 text-rose-600">
                <AlertTriangle className="h-4 w-4" />
              </div>
              <h2 className="text-base font-bold text-slate-900">Active Threshold Alerts</h2>
            </div>
            <button
              onClick={() => onNavigateTab('alerts')}
              className="text-xs font-semibold text-emerald-600 hover:text-emerald-700"
            >
              View Full History
            </button>
          </div>

          <div className="flex-1 space-y-3">
            {alerts.length === 0 ? (
              <div className="h-48 border border-dashed border-slate-200 rounded-lg flex flex-col items-center justify-center text-slate-400 gap-2">
                <CheckCircle2 className="h-8 w-8 text-emerald-500" />
                <p className="text-sm font-medium text-slate-700">All Microclimates Normal</p>
                <p className="text-xs text-slate-400">No active agronomic threshold alerts for this zone.</p>
              </div>
            ) : (
              alerts.slice(0, 4).map((alert) => (
                <div
                  key={alert.alert_id}
                  className={`p-3.5 rounded-lg border flex items-start justify-between gap-3 ${
                    alert.severity === 'CRITICAL'
                      ? 'bg-rose-50/70 border-rose-200 text-rose-950'
                      : 'bg-amber-50/70 border-amber-200 text-amber-950'
                  }`}
                >
                  <div className="space-y-1">
                    <div className="flex items-center gap-2">
                      <span
                        className={`px-1.5 py-0.5 rounded text-[10px] font-bold uppercase tracking-wider ${
                          alert.severity === 'CRITICAL'
                            ? 'bg-rose-200 text-rose-800'
                            : 'bg-amber-200 text-amber-800'
                        }`}
                      >
                        {alert.severity}
                      </span>
                      <span className="font-semibold text-xs text-slate-900 capitalize">
                        {alert.condition.replace('_', ' ')}
                      </span>
                      <span className="text-[11px] text-slate-500 font-mono">
                        ({alert.current_value} vs {alert.threshold_value})
                      </span>
                    </div>
                    <p className="text-xs text-slate-700 leading-relaxed">{alert.message}</p>
                  </div>
                  <button
                    onClick={() => onResolveAlert(alert.alert_id)}
                    className="shrink-0 px-2.5 py-1 text-xs font-medium bg-white hover:bg-slate-50 text-slate-700 border border-slate-200 rounded-md shadow-2xs transition-colors"
                  >
                    Resolve
                  </button>
                </div>
              ))
            )}
          </div>
        </div>

        {/* Agricultural Recommendations Panel */}
        <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs flex flex-col">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <div className="p-2 rounded-lg bg-emerald-50 border border-emerald-200 text-emerald-600">
                <Lightbulb className="h-4 w-4" />
              </div>
              <h2 className="text-base font-bold text-slate-900">Crop Intelligence Recommendations</h2>
            </div>
            <button
              onClick={() => onNavigateTab('recommendations')}
              className="text-xs font-semibold text-emerald-600 hover:text-emerald-700"
            >
              All Directives
            </button>
          </div>

          <div className="flex-1 space-y-3">
            {recommendations.length === 0 ? (
              <div className="h-48 border border-dashed border-slate-200 rounded-lg flex flex-col items-center justify-center text-slate-400 gap-2">
                <CheckCircle2 className="h-8 w-8 text-emerald-500" />
                <p className="text-sm font-medium text-slate-700">Optimal Growth Conditions</p>
                <p className="text-xs text-slate-400">Microclimate matches optimal agronomical targets.</p>
              </div>
            ) : (
              recommendations.slice(0, 3).map((rec) => (
                <div
                  key={rec.recommendation_id}
                  className="p-3.5 rounded-lg border border-slate-200 bg-slate-50/50 hover:bg-slate-50 transition-colors space-y-1.5"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-xs font-bold text-slate-900">{rec.title}</span>
                    <span className="px-1.5 py-0.5 rounded text-[10px] font-semibold bg-emerald-100 text-emerald-800">
                      {rec.category}
                    </span>
                  </div>
                  <p className="text-xs text-slate-600 leading-relaxed">{rec.suggested_action}</p>
                  <div className="pt-1 flex items-center justify-between text-[11px] text-slate-400">
                    <span>Trigger: {rec.detected_condition}</span>
                    <span className="font-mono text-slate-500">{rec.relevant_readings}</span>
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
};
