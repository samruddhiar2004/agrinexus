import React, { useState, useEffect, useCallback } from 'react';
import { Sidebar } from './components/Sidebar';
import { Navbar } from './components/Navbar';
import { Overview } from './pages/Overview';
import { Greenhouses } from './pages/Greenhouses';
import { Devices } from './pages/Devices';
import { Analytics } from './pages/Analytics';
import { Alerts } from './pages/Alerts';
import { Recommendations } from './pages/Recommendations';
import { SystemStatusPage } from './pages/SystemStatus';
import { api } from './services/api';
import {
  Greenhouse,
  Device,
  SensorReading,
  Alert,
  Recommendation,
  TelemetryStatistics,
  SystemStatus,
  GreenhouseSummary,
  TimeseriesPoint,
  ActuatorSystem,
  DiagnosticsResponse
} from './types';

export const App: React.FC = () => {
  const [activeTab, setActiveTab] = useState<string>('overview');
  const [greenhouses, setGreenhouses] = useState<Greenhouse[]>([]);
  const [selectedGreenhouse, setSelectedGreenhouse] = useState<string>('GH-001');
  const [devices, setDevices] = useState<Device[]>([]);
  const [latestReading, setLatestReading] = useState<SensorReading | null>(null);
  const [timeseries, setTimeseries] = useState<TimeseriesPoint[]>([]);
  const [alerts, setAlerts] = useState<Alert[]>([]);
  const [recommendations, setRecommendations] = useState<Recommendation[]>([]);
  const [statistics, setStatistics] = useState<TelemetryStatistics | null>(null);
  const [summaries, setSummaries] = useState<GreenhouseSummary[]>([]);
  const [systemStatus, setSystemStatus] = useState<SystemStatus | null>(null);
  const [actuatorSystem, setActuatorSystem] = useState<ActuatorSystem | null>(null);
  const [diagnostics, setDiagnostics] = useState<DiagnosticsResponse | null>(null);

  const [refreshing, setRefreshing] = useState<boolean>(false);
  const [pollInterval, setPollInterval] = useState<number>(5000); // 5 seconds default
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  // Fetch all primary dashboard data
  const fetchData = useCallback(async (isManual: boolean = false) => {
    if (isManual) setRefreshing(true);
    setErrorMsg(null);

    try {
      // 1. Core metadata
      const [ghList, devList, statResp, sysResp, sumResp] = await Promise.allSettled([
        api.getGreenhouses(),
        api.getDevices(selectedGreenhouse),
        api.getTelemetryStatistics(selectedGreenhouse, 24),
        api.getSystemStatus(),
        api.getGreenhousesSummary()
      ]);

      if (ghList.status === 'fulfilled' && ghList.value.length > 0) {
        setGreenhouses(ghList.value);
        if (!selectedGreenhouse && ghList.value[0]) {
          setSelectedGreenhouse(ghList.value[0].code);
        }
      }
      if (devList.status === 'fulfilled') setDevices(devList.value);
      if (statResp.status === 'fulfilled') setStatistics(statResp.value);
      if (sysResp.status === 'fulfilled') setSystemStatus(sysResp.value);
      if (sumResp.status === 'fulfilled') setSummaries(sumResp.value);

      // 2. Real-time telemetry, alerts, and recommendations
      const [latestRes, tsRes, alertsRes, recsRes, actRes, diagRes] = await Promise.allSettled([
        api.getLatestTelemetry(selectedGreenhouse),
        api.getTimeseriesAnalytics(selectedGreenhouse, 30),
        api.getActiveAlerts(selectedGreenhouse),
        api.getRecommendations(selectedGreenhouse),
        api.getActuators(selectedGreenhouse),
        api.getVpdDiseaseDiagnostics(selectedGreenhouse)
      ]);

      if (latestRes.status === 'fulfilled') setLatestReading(latestRes.value);
      if (tsRes.status === 'fulfilled') setTimeseries(tsRes.value);
      if (alertsRes.status === 'fulfilled') setAlerts(alertsRes.value);
      if (recsRes.status === 'fulfilled') setRecommendations(recsRes.value);
      if (actRes.status === 'fulfilled') setActuatorSystem(actRes.value);
      if (diagRes.status === 'fulfilled') setDiagnostics(diagRes.value);
    } catch (err: any) {
      console.error('Data sync failed:', err);
      setErrorMsg('Could not reach backend API at http://localhost:8000. Is FastAPI server running?');
    } finally {
      if (isManual) setRefreshing(false);
    }
  }, [selectedGreenhouse]);

  // Initial load
  useEffect(() => {
    fetchData(true);
  }, [fetchData]);

  // Polling loop
  useEffect(() => {
    if (pollInterval <= 0) return;
    const interval = setInterval(() => {
      fetchData(false);
    }, pollInterval);
    return () => clearInterval(interval);
  }, [pollInterval, fetchData]);

  const handleResolveAlert = async (alertId: string) => {
    try {
      await api.resolveAlert(alertId, 'Field Agronomist');
      // Optimistic update
      setAlerts((prev) => prev.filter((a) => a.alert_id !== alertId));
      fetchData(false);
    } catch (err) {
      alert(`Failed to resolve alert: ${err}`);
    }
  };

  const handleToggleActuator = async (actuatorId: string) => {
    try {
      const res = await api.toggleActuator(actuatorId, selectedGreenhouse);
      if (res.status === 'success' && actuatorSystem) {
        setActuatorSystem({
          ...actuatorSystem,
          actuators: actuatorSystem.actuators.map((a) =>
            a.id === actuatorId ? res.actuator : a
          )
        });
      }
    } catch (err) {
      alert(`Actuator toggle failed: ${err}`);
    }
  };

  const handleToggleMode = async (mode: 'AUTO' | 'MANUAL') => {
    try {
      await api.setActuatorMode(selectedGreenhouse, mode);
      if (actuatorSystem) {
        setActuatorSystem({ ...actuatorSystem, mode });
      }
    } catch (err) {
      alert(`Mode switch failed: ${err}`);
    }
  };

  const currentGreenhouseObj = greenhouses.find((g) => g.code === selectedGreenhouse) || greenhouses[0];

  return (
    <div className="flex h-screen bg-slate-50 overflow-hidden text-slate-800">
      {/* Sidebar Navigation */}
      <Sidebar
        activeTab={activeTab}
        setActiveTab={setActiveTab}
        activeAlertCount={alerts.length}
      />

      {/* Main Content Area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Navbar */}
        <Navbar
          greenhouses={greenhouses}
          selectedGreenhouse={selectedGreenhouse}
          onSelectGreenhouse={setSelectedGreenhouse}
          refreshing={refreshing}
          onManualRefresh={() => fetchData(true)}
          pollInterval={pollInterval}
          setPollInterval={setPollInterval}
          ingestionMode={systemStatus?.ingestion_mode || 'LOCAL'}
        />

        {/* Global Error Banner if Backend is Unreachable */}
        {errorMsg && (
          <div className="bg-amber-500 text-white text-xs py-2 px-6 flex items-center justify-between font-medium">
            <span>{errorMsg}</span>
            <button
              onClick={() => fetchData(true)}
              className="underline hover:no-underline font-semibold"
            >
              Retry Connection
            </button>
          </div>
        )}

        {/* Page Content Scroll Container */}
        <main className="flex-1 overflow-y-auto p-6 md:p-8">
          <div className="max-w-7xl mx-auto">
            {activeTab === 'overview' && (
              <Overview
                greenhouse={currentGreenhouseObj}
                latestReading={latestReading}
                timeseries={timeseries}
                alerts={alerts}
                recommendations={recommendations}
                systemStatus={systemStatus}
                actuatorSystem={actuatorSystem}
                diagnostics={diagnostics}
                onResolveAlert={handleResolveAlert}
                onToggleActuator={handleToggleActuator}
                onToggleMode={handleToggleMode}
                onNavigateTab={setActiveTab}
              />
            )}

            {activeTab === 'greenhouses' && (
              <Greenhouses
                greenhouses={greenhouses}
                summaries={summaries}
                onSelectGreenhouse={(code) => {
                  setSelectedGreenhouse(code);
                  setActiveTab('overview');
                }}
                onRefresh={() => fetchData(true)}
              />
            )}

            {activeTab === 'devices' && (
              <Devices
                devices={devices}
                greenhouses={greenhouses}
                onRefresh={() => fetchData(true)}
              />
            )}

            {activeTab === 'analytics' && (
              <Analytics
                greenhouseId={selectedGreenhouse}
                timeseries={timeseries}
                statistics={statistics}
                onRefresh={() => fetchData(true)}
              />
            )}

            {activeTab === 'alerts' && (
              <Alerts
                alerts={alerts}
                onResolveAlert={handleResolveAlert}
                onRefresh={() => fetchData(true)}
              />
            )}

            {activeTab === 'recommendations' && (
              <Recommendations recommendations={recommendations} />
            )}

            {activeTab === 'system' && (
              <SystemStatusPage
                status={systemStatus}
                onRefresh={() => fetchData(true)}
              />
            )}
          </div>
        </main>
      </div>
    </div>
  );
};
export default App;
