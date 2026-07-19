export type ForecastHorizon = "15 mins" | "30 mins" | "1 hour" | "24 hours";
export type Severity = "low" | "moderate" | "high" | "critical";
export type IncidentType =
  | "accident"
  | "pothole"
  | "flooding"
  | "broken_signal"
  | "congestion"
  | "wrong_side_driving"
  | "red_light_jump"
  | "helmet_violation"
  | "seatbelt_violation";

export type ExecutiveRole =
  | "minister"
  | "commissioner"
  | "district_collector"
  | "traffic_police"
  | "emergency_services";

export type AgentStatus = "active" | "watching" | "escalated" | "degraded";

export interface GeoPoint {
  lat: number;
  lng: number;
  label?: string;
}

export interface DistrictTrafficSnapshot {
  district: string;
  congestion_index: number;
  average_travel_time_min: number;
  road_risk_score: number;
  incident_count: number;
  fatality_risk_score: number;
  emergency_response_time_min: number;
  signal_efficiency: number;
  rain_impact_score: number;
  enforcement_detections: number;
  coordinates: GeoPoint;
}

export interface TrafficIncident {
  incident_id: string;
  incident_type: IncidentType;
  district: string;
  road: string;
  severity: Severity;
  status: "new" | "assigned" | "responding" | "cleared";
  reported_at: string;
  location: GeoPoint;
  estimated_clearance_min: number;
  casualties_risk: number;
}

export interface CitizenReport {
  report_type: IncidentType;
  district: string;
  road: string;
  severity: Severity;
  description: string;
  reporter_role: "citizen" | "traffic_police" | "hospital" | "control_room";
  created_at: string;
}

export interface CongestionPrediction {
  district: string;
  horizon: ForecastHorizon;
  predicted_congestion_index: number;
  probability: number;
  risk_score: number;
  likely_roads: string[];
  explanation: string[];
  recommended_actions: string[];
  confidence: number;
}

export interface AccidentHotspot {
  junction: string;
  district: string;
  road: string;
  accident_probability: number;
  fatality_risk_score: number;
  drivers: string[];
  interventions: string[];
}

export interface SmartSignalPlan {
  corridor: string;
  district: string;
  current_cycle_sec: number;
  recommended_cycle_sec: number;
  green_wave_offset_sec: number;
  expected_delay_reduction_pct: number;
  explanation: string;
}

export interface EmergencyRoute {
  request_id: string;
  incident_location: string;
  hospital: string;
  police_unit: string;
  recommended_route: string[];
  eta_min: number;
  time_saved_min: number;
  actions: string[];
}

export interface EnforcementMetric {
  label: string;
  detections: number;
  change_pct: number;
  priority_roads: string[];
}

export interface WeatherImpact {
  district: string;
  rain_risk: number;
  flood_risk: number;
  affected_routes: string[];
  recommendation: string;
}

export interface EvidenceItem {
  claim: string;
  source: string;
  detail: string;
  confidence: number;
}

export interface AgentRecommendation {
  agent: string;
  status: AgentStatus;
  confidence: number;
  severity: Severity;
  recommendation: string;
  explainability: string[];
  evidence: EvidenceItem[];
}

export interface AgentRun {
  agent_name: string;
  status: AgentStatus;
  confidence: number;
  output: Record<string, any>;
  recommendations: AgentRecommendation[];
}

export interface AnalyticsSummary {
  statewide_congestion_index: number;
  average_travel_time_min: number;
  road_risk_score: number;
  incident_count: number;
  fatality_risk_score: number;
  emergency_response_time_min: number;
  top_districts_by_congestion: DistrictTrafficSnapshot[];
  monthly_trend: Array<{
    month: string;
    congestion: number;
    incidents: number;
    fatality_risk: number;
  }>;
  ai_recommendations: string[];
}

export interface ExecutiveKPI {
  role: ExecutiveRole;
  headline: string;
  metrics: Record<string, any>;
  decisions_needed: string[];
}

export interface CommandCenterState {
  generated_at: string;
  selected_district: string;
  horizon: ForecastHorizon;
  scenario: "normal" | "evening_peak" | "heavy_rain" | "festival_event";
  districts: DistrictTrafficSnapshot[];
  incidents: TrafficIncident[];
  congestion_prediction: CongestionPrediction;
  accident_hotspots: AccidentHotspot[];
  signal_plans: SmartSignalPlan[];
  emergency_route: EmergencyRoute;
  enforcement_metrics: EnforcementMetric[];
  weather_impact: WeatherImpact;
  analytics: AnalyticsSummary;
  agent_runs: AgentRun[];
  executive_kpis: ExecutiveKPI[];
  citizen_acknowledgement: string;
}
