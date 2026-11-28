import axios from 'axios';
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
  Actuator,
  DiagnosticsResponse
} from '../types';

const API_BASE_URL = (import.meta as any).env?.VITE_API_BASE_URL || '/api/v1';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000,
});

export const api = {
  // Greenhouses
  getGreenhouses: async (): Promise<Greenhouse[]> => {
    const res = await apiClient.get<Greenhouse[]>('/greenhouses');
    return res.data;
  },

  getGreenhouse: async (idOrCode: string): Promise<Greenhouse> => {
    const res = await apiClient.get<Greenhouse>(`/greenhouses/${idOrCode}`);
    return res.data;
  },

  createGreenhouse: async (data: Partial<Greenhouse>): Promise<Greenhouse> => {
    const res = await apiClient.post<Greenhouse>('/greenhouses', data);
    return res.data;
  },

  updateGreenhouse: async (idOrCode: string, data: Partial<Greenhouse>): Promise<Greenhouse> => {
    const res = await apiClient.put<Greenhouse>(`/greenhouses/${idOrCode}`, data);
    return res.data;
  },

  // Devices
  getDevices: async (greenhouseId?: string): Promise<Device[]> => {
    const params = greenhouseId ? { greenhouse_id: greenhouseId } : {};
    const res = await apiClient.get<Device[]>('/devices', { params });
    return res.data;
  },

  registerDevice: async (data: Partial<Device>): Promise<Device> => {
    const res = await apiClient.post<Device>('/devices', data);
    return res.data;
  },

  // Telemetry
  getLatestTelemetry: async (greenhouseId?: string, deviceId?: string): Promise<SensorReading | null> => {
    const params: Record<string, string> = {};
    if (greenhouseId) params.greenhouse_id = greenhouseId;
    if (deviceId) params.device_id = deviceId;
    const res = await apiClient.get<SensorReading | null>('/telemetry/latest', { params });
    return res.data;
  },

  getTelemetryHistory: async (
    greenhouseId?: string,
    limit: number = 50
  ): Promise<SensorReading[]> => {
    const params: Record<string, any> = { limit };
    if (greenhouseId) params.greenhouse_id = greenhouseId;
    const res = await apiClient.get<SensorReading[]>('/telemetry/history', { params });
    return res.data;
  },

  getTelemetryStatistics: async (greenhouseId: string, hours: number = 24): Promise<TelemetryStatistics> => {
    const res = await apiClient.get<TelemetryStatistics>('/telemetry/statistics', {
      params: { greenhouse_id: greenhouseId, hours }
    });
    return res.data;
  },

  postTelemetry: async (payload: any): Promise<any> => {
    const res = await apiClient.post('/telemetry', payload);
    return res.data;
  },

  // Alerts
  getAlerts: async (greenhouseId?: string, statusFilter?: string): Promise<Alert[]> => {
    const params: Record<string, string> = {};
    if (greenhouseId) params.greenhouse_id = greenhouseId;
    if (statusFilter) params.status = statusFilter;
    const res = await apiClient.get<Alert[]>('/alerts', { params });
    return res.data;
  },

  getActiveAlerts: async (greenhouseId?: string): Promise<Alert[]> => {
    const params = greenhouseId ? { greenhouse_id: greenhouseId } : {};
    const res = await apiClient.get<Alert[]>('/alerts/active', { params });
    return res.data;
  },

  resolveAlert: async (alertId: string, resolvedBy: string = 'Agronomist'): Promise<Alert> => {
    const res = await apiClient.patch<Alert>(`/alerts/${alertId}/resolve`, {
      resolved_by: resolvedBy,
      notes: 'Manually inspected and confirmed safe operation'
    });
    return res.data;
  },

  // Recommendations
  getRecommendations: async (greenhouseId?: string, category?: string): Promise<Recommendation[]> => {
    const params: Record<string, string> = {};
    if (greenhouseId) params.greenhouse_id = greenhouseId;
    if (category) params.category = category;
    const res = await apiClient.get<Recommendation[]>('/recommendations', { params });
    return res.data;
  },

  // Analytics & System
  getGreenhousesSummary: async (): Promise<GreenhouseSummary[]> => {
    const res = await apiClient.get<GreenhouseSummary[]>('/analytics/greenhouses');
    return res.data;
  },

  getTimeseriesAnalytics: async (greenhouseId: string = 'GH-001', limit: number = 30): Promise<TimeseriesPoint[]> => {
    const res = await apiClient.get<TimeseriesPoint[]>('/analytics/timeseries', {
      params: { greenhouse_id: greenhouseId, limit }
    });
    return res.data;
  },

  getSystemStatus: async (): Promise<SystemStatus> => {
    const res = await apiClient.get<SystemStatus>('/system/status');
    return res.data;
  },

  // Actuators & Automation
  getActuators: async (greenhouseId: string = 'GH-001'): Promise<ActuatorSystem> => {
    const res = await apiClient.get<ActuatorSystem>('/actuators', {
      params: { greenhouse_id: greenhouseId }
    });
    return res.data;
  },

  toggleActuator: async (
    actuatorId: string,
    greenhouseId: string = 'GH-001',
    targetState?: string
  ): Promise<{ status: string; actuator: Actuator }> => {
    const res = await apiClient.post(`/actuators/${actuatorId}/toggle`, {
      greenhouse_id: greenhouseId,
      target_state: targetState
    });
    return res.data;
  },

  setActuatorMode: async (
    greenhouseId: string = 'GH-001',
    mode: 'AUTO' | 'MANUAL'
  ): Promise<{ status: string; mode: string }> => {
    const res = await apiClient.post('/actuators/mode', {
      greenhouse_id: greenhouseId,
      mode
    });
    return res.data;
  },

  getVpdDiseaseDiagnostics: async (greenhouseId: string = 'GH-001'): Promise<DiagnosticsResponse> => {
    const res = await apiClient.get<DiagnosticsResponse>('/actuators/diagnostics/vpd-disease-risk', {
      params: { greenhouse_id: greenhouseId }
    });
    return res.data;
  },

  getExportCsvUrl: (greenhouseId: string = 'GH-001', limit: number = 500): string => {
    return `${API_BASE_URL}/telemetry/export?greenhouse_id=${greenhouseId}&limit=${limit}`;
  }
};
