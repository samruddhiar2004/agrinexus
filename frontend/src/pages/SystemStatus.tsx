import React, { useState } from 'react';
import {
  Activity,
  CheckCircle2,
  Database,
  Cloud,
  Server,
  Cpu,
  Layers,
  Flame,
  Droplets,
  AlertOctagon,
  Sparkles,
  Zap
} from 'lucide-react';
import { SystemStatus as SystemStatusType } from '../types';
import { api } from '../services/api';

interface SystemStatusProps {
  status?: SystemStatusType | null;
  onRefresh: () => void;
}

export const SystemStatusPage: React.FC<SystemStatusProps> = ({
  status,
  onRefresh
}) => {
  const [triggering, setTriggering] = useState<string | null>(null);
  const [triggerResult, setTriggerResult] = useState<string | null>(null);

  const handleSimulateCondition = async (type: string) => {
    setTriggering(type);
    setTriggerResult(null);

    let payload: any = {
      greenhouse_id: 'GH-001',
      device_id: 'TEMP-001',
      temperature: 24.5,
      humidity: 62.0,
      soil_moisture: 58.0,
      light_intensity: 12000.0,
      soil_ph: 6.5,
      ec: 1.5
    };

    if (type === 'heatwave') {
      payload.temperature = 39.2;
      payload.humidity = 42.0;
      payload.device_id = 'TEMP-001';
    } else if (type === 'drought') {
      payload.soil_moisture = 18.4;
      payload.device_id = 'SOIL-001';
    } else if (type === 'cold') {
      payload.temperature = 12.8;
      payload.device_id = 'TEMP-001';
    } else if (type === 'humidity_spike') {
      payload.humidity = 92.5;
      payload.device_id = 'TEMP-001';
    } else if (type === 'acidic_soil') {
      payload.soil_ph = 4.8;
      payload.device_id = 'SOIL-001';
    }

    try {
      const res = await api.postTelemetry(payload);
      setTriggerResult(
        `✓ Telemetry posted! ${res.alerts_triggered} alert(s) triggered, ${res.recommendations_triggered} recommendation(s) generated.`
      );
      onRefresh();
    } catch (err) {
      setTriggerResult(`Error: ${err}`);
    } finally {
      setTriggering(null);
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div>
        <h1 className="text-xl font-bold text-slate-900">System Diagnostics & Cloud Readiness</h1>
        <p className="text-xs text-slate-500">
          Operational metrics, service dependencies, database status, and live simulation testing.
        </p>
      </div>

      {/* Cloud & Architecture Status Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* Backend API */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs flex items-center justify-between">
          <div>
            <span className="text-slate-400 text-xs block">FastAPI Backend</span>
            <span className="text-base font-bold text-slate-800">
              {status?.status === 'healthy' ? 'Operational' : 'Connecting...'}
            </span>
            <span className="text-[11px] text-slate-500 block font-mono">
              Version {status?.version || '1.0.0'}
            </span>
          </div>
          <div className="p-3 rounded-lg bg-emerald-50 text-emerald-600 border border-emerald-100">
            <Server className="h-5 w-5" />
          </div>
        </div>

        {/* Database */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs flex items-center justify-between">
          <div>
            <span className="text-slate-400 text-xs block">Relational Database</span>
            <span className="text-base font-bold text-slate-800 capitalize">
              {status?.database_status || 'Connected'}
            </span>
            <span className="text-[11px] text-slate-500 block font-mono">
              PostgreSQL / PostGIS Ready
            </span>
          </div>
          <div className="p-3 rounded-lg bg-blue-50 text-blue-600 border border-blue-100">
            <Database className="h-5 w-5" />
          </div>
        </div>

        {/* Ingestion Mode */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs flex items-center justify-between">
          <div>
            <span className="text-slate-400 text-xs block">Ingestion Pipeline</span>
            <span className="text-base font-bold text-slate-800">
              {status?.ingestion_mode === 'AZURE' ? 'Azure IoT Hub' : 'Direct REST API'}
            </span>
            <span className="text-[11px] text-slate-500 block font-mono">
              Mode: {status?.ingestion_mode || 'LOCAL'}
            </span>
          </div>
          <div className="p-3 rounded-lg bg-purple-50 text-purple-600 border border-purple-100">
            <Cloud className="h-5 w-5" />
          </div>
        </div>

        {/* Edge Devices */}
        <div className="bg-white rounded-xl border border-slate-200 p-5 shadow-xs flex items-center justify-between">
          <div>
            <span className="text-slate-400 text-xs block">Active IoT Sensors</span>
            <span className="text-base font-bold text-slate-800">
              {status?.online_devices || 0} / {status?.total_devices || 0} Online
            </span>
            <span className="text-[11px] text-slate-500 block font-mono">
              {status?.total_readings || 0} Readings
            </span>
          </div>
          <div className="p-3 rounded-lg bg-emerald-50 text-emerald-600 border border-emerald-100">
            <Cpu className="h-5 w-5" />
          </div>
        </div>
      </div>

      {/* Interactive Simulation Sandbox */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-4">
        <div>
          <h2 className="text-base font-bold text-slate-900 flex items-center gap-2">
            <Zap className="h-4 w-4 text-emerald-600" />
            <span>Interactive IoT Telemetry Simulation Console</span>
          </h2>
          <p className="text-xs text-slate-500 mt-1">
            Test the real-time threshold alert engine and agricultural recommendations by injecting
            abnormal microclimate events directly into the pipeline.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 md:grid-cols-3 lg:grid-cols-6 gap-3">
          <button
            onClick={() => handleSimulateCondition('normal')}
            disabled={triggering !== null}
            className="p-3 rounded-lg border border-slate-200 bg-slate-50 hover:bg-slate-100 text-left transition-colors flex flex-col justify-between"
          >
            <span className="font-bold text-xs text-slate-900">Normal Baseline</span>
            <span className="text-[10px] text-slate-500 mt-1">24.5°C, 62% RH, 58% Moist</span>
          </button>

          <button
            onClick={() => handleSimulateCondition('heatwave')}
            disabled={triggering !== null}
            className="p-3 rounded-lg border border-rose-200 bg-rose-50/50 hover:bg-rose-50 text-left transition-colors flex flex-col justify-between"
          >
            <span className="font-bold text-xs text-rose-900 flex items-center gap-1">
              <Flame className="h-3 w-3 text-rose-600" />
              Heatwave Stress
            </span>
            <span className="text-[10px] text-rose-700 mt-1">39.2°C (Triggers Critical Alert)</span>
          </button>

          <button
            onClick={() => handleSimulateCondition('drought')}
            disabled={triggering !== null}
            className="p-3 rounded-lg border border-amber-200 bg-amber-50/50 hover:bg-amber-50 text-left transition-colors flex flex-col justify-between"
          >
            <span className="font-bold text-xs text-amber-900 flex items-center gap-1">
              <Droplets className="h-3 w-3 text-amber-600" />
              Low Soil Moisture
            </span>
            <span className="text-[10px] text-amber-700 mt-1">18.4% (Triggers Irrigation Rec)</span>
          </button>

          <button
            onClick={() => handleSimulateCondition('cold')}
            disabled={triggering !== null}
            className="p-3 rounded-lg border border-sky-200 bg-sky-50/50 hover:bg-sky-50 text-left transition-colors flex flex-col justify-between"
          >
            <span className="font-bold text-xs text-sky-900">Cold Temperature</span>
            <span className="text-[10px] text-sky-700 mt-1">12.8°C (Triggers Heating Rec)</span>
          </button>

          <button
            onClick={() => handleSimulateCondition('humidity_spike')}
            disabled={triggering !== null}
            className="p-3 rounded-lg border border-indigo-200 bg-indigo-50/50 hover:bg-indigo-50 text-left transition-colors flex flex-col justify-between"
          >
            <span className="font-bold text-xs text-indigo-900">Humidity Spike</span>
            <span className="text-[10px] text-indigo-700 mt-1">92.5% (Pathogen Risk Alert)</span>
          </button>

          <button
            onClick={() => handleSimulateCondition('acidic_soil')}
            disabled={triggering !== null}
            className="p-3 rounded-lg border border-purple-200 bg-purple-50/50 hover:bg-purple-50 text-left transition-colors flex flex-col justify-between"
          >
            <span className="font-bold text-xs text-purple-900">Acidic Soil pH</span>
            <span className="text-[10px] text-purple-700 mt-1">pH 4.8 (Nutrient Lockout)</span>
          </button>
        </div>

        {triggerResult && (
          <div className="p-3 rounded-lg bg-emerald-50 border border-emerald-200 text-xs font-medium text-emerald-800">
            {triggerResult}
          </div>
        )}
      </div>

      {/* Azure Architecture Matrix */}
      <div className="bg-white rounded-xl border border-slate-200 p-6 shadow-xs space-y-4">
        <h2 className="text-base font-bold text-slate-900">
          Microsoft Azure Target Infrastructure Topology
        </h2>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
          <div className="p-4 rounded-lg border border-slate-200 bg-slate-50 space-y-2">
            <span className="font-bold text-slate-800 block text-sm">App Hosting & Ingestion</span>
            <p className="text-slate-600 leading-relaxed">
              • <strong>Azure Container Apps:</strong> Serverless scalable hosting for FastAPI backend container.<br />
              • <strong>Azure Static Web Apps:</strong> High-performance globally distributed CDN for React.<br />
              • <strong>Azure IoT Hub:</strong> Managed bi-directional MQTT telemetry gateway for physical and simulated sensors.
            </p>
          </div>
          <div className="p-4 rounded-lg border border-slate-200 bg-slate-50 space-y-2">
            <span className="font-bold text-slate-800 block text-sm">Persistence & Governance</span>
            <p className="text-slate-600 leading-relaxed">
              • <strong>Azure Database for PostgreSQL:</strong> Managed relational database with automated backups & PostGIS.<br />
              • <strong>Azure Blob Storage:</strong> Cold-tier telemetry archive and multispectral imagery repository.<br />
              • <strong>Azure Key Vault:</strong> Centralized hardware secret & connection string management.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
