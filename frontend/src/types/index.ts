export interface Greenhouse {
  id: number;
  code: string;
  name: string;
  location_name: string;
  latitude?: number;
  longitude?: number;
  area_sqm: number;
  crop_type: string;
  target_temp_min: number;
  target_temp_max: number;
  target_humidity_min: number;
  target_humidity_max: number;
  target_soil_moisture_min: number;
  target_soil_moisture_max: number;
  created_at: string;
  updated_at?: string;
}

export interface Device {
  id: number;
  device_id: string;
  name: string;
  device_type: string;
  greenhouse_id: string;
  status: 'online' | 'offline' | 'warning';
  battery_level: number;
  firmware_version: string;
  last_seen?: string;
  created_at: string;
}

export interface SensorReading {
  id: number;
  reading_id: string;
  greenhouse_id: string;
  device_id: string;
  timestamp: string;
  temperature?: number;
  humidity?: number;
  soil_moisture?: number;
  light_intensity?: number;
  soil_ph?: number;
  ec?: number;
  is_anomaly: boolean;
  anomaly_notes?: string;
  created_at: string;
}

export interface Alert {
  id: number;
  alert_id: string;
  greenhouse_id: string;
  device_id?: string;
  parameter: string;
  current_value: number;
  threshold_value: number;
  condition: string;
  severity: 'INFO' | 'WARNING' | 'CRITICAL';
  status: 'ACTIVE' | 'RESOLVED' | 'ACKNOWLEDGED';
  message: string;
  resolved_at?: string;
  resolved_by?: string;
  created_at: string;
}

export interface Recommendation {
  id: number;
  recommendation_id: string;
  greenhouse_id: string;
  category: 'IRRIGATION' | 'VENTILATION' | 'CLIMATE' | 'SOIL_MANAGEMENT';
  title: string;
  detected_condition: string;
  relevant_readings: string;
  suggested_action: string;
  severity: 'INFO' | 'WARNING' | 'CRITICAL';
  priority: 'LOW' | 'MEDIUM' | 'HIGH' | 'CRITICAL';
  is_applied: boolean;
  created_at: string;
}

export interface MetricSummary {
  min: number | null;
  max: number | null;
  avg: number | null;
  latest: number | null;
}

export interface TelemetryStatistics {
  greenhouse_id: string;
  period_hours: number;
  readings_count: number;
  temperature: MetricSummary;
  humidity: MetricSummary;
  soil_moisture: MetricSummary;
  soil_ph: MetricSummary;
  ec: MetricSummary;
  light_intensity: MetricSummary;
}

export interface SystemStatus {
  status: string;
  version: string;
  environment: string;
  ingestion_mode: string;
  database_status: string;
  total_greenhouses: number;
  total_devices: number;
  online_devices: number;
  active_alerts: number;
  total_readings: number;
}

export interface GreenhouseSummary {
  code: string;
  name: string;
  crop_type: string;
  area_sqm: number;
  status: 'optimal' | 'warning' | 'critical';
  devices_count: number;
  latest_temperature?: number;
  latest_humidity?: number;
  latest_soil_moisture?: number;
  active_alerts_count: number;
}

export interface TimeseriesPoint {
  timestamp: string;
  temperature?: number;
  humidity?: number;
  soil_moisture?: number;
  light_intensity?: number;
  soil_ph?: number;
  ec?: number;
}

export interface Actuator {
  id: string;
  name: string;
  type: string;
  state: 'ON' | 'OFF' | 'OPEN' | 'CLOSED' | 'DEPLOYED' | 'RETRACTED';
  auto_rule: string;
  last_switched: string;
}

export interface ActuatorSystem {
  mode: 'AUTO' | 'MANUAL';
  actuators: Actuator[];
}

export interface VpdInfo {
  vpd_kpa: number | null;
  status: string;
  label: string;
  transpiration_rate: string;
  vp_sat?: number;
  vp_air?: number;
}

export interface DiseaseRisks {
  botrytis_risk: number;
  powdery_mildew_risk: number;
  heat_stress_risk: number;
  root_rot_risk: number;
  overall_health_score: number;
}

export interface CropGrowthForecast {
  crop_type: string;
  accumulated_gdd: number;
  target_cycle_gdd: number;
  cycle_progress_percent: number;
  phenological_stage: string;
  estimated_days_to_harvest: number;
  projected_yield_kg_sqm: number;
  projected_yield_tonnes: number;
  water_use_efficiency: string;
}

export interface DiagnosticsResponse {
  greenhouse_id: string;
  latest_observation: {
    temperature?: number;
    humidity?: number;
    soil_moisture?: number;
    timestamp?: string;
  };
  vpd: VpdInfo;
  disease_risks: DiseaseRisks;
  crop_growth_and_yield?: CropGrowthForecast;
}
