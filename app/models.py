"""Typed schemas for TN Traffic AI."""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field


ForecastHorizon = Literal["15 mins", "30 mins", "1 hour", "24 hours"]
Severity = Literal["low", "moderate", "high", "critical"]
IncidentType = Literal[
    "accident",
    "pothole",
    "flooding",
    "broken_signal",
    "congestion",
    "wrong_side_driving",
    "red_light_jump",
    "helmet_violation",
    "seatbelt_violation",
]
ExecutiveRole = Literal["minister", "commissioner", "district_collector", "traffic_police", "emergency_services"]
AgentStatus = Literal["active", "watching", "escalated", "degraded"]


class GeoPoint(BaseModel):
    lat: float
    lng: float
    label: str = ""


class EvidenceItem(BaseModel):
    claim: str
    source: str = "deterministic_simulation"
    detail: str = ""
    confidence: float = Field(default=0.72, ge=0, le=1)


class DistrictTrafficSnapshot(BaseModel):
    district: str
    congestion_index: int = Field(ge=0, le=100)
    average_travel_time_min: float = Field(ge=0)
    road_risk_score: int = Field(ge=0, le=100)
    incident_count: int = Field(ge=0)
    fatality_risk_score: int = Field(ge=0, le=100)
    emergency_response_time_min: float = Field(ge=0)
    signal_efficiency: int = Field(ge=0, le=100)
    rain_impact_score: int = Field(ge=0, le=100)
    enforcement_detections: int = Field(ge=0)
    coordinates: GeoPoint


class TrafficIncident(BaseModel):
    incident_id: str
    incident_type: IncidentType
    district: str
    road: str
    severity: Severity
    status: Literal["new", "assigned", "responding", "cleared"] = "new"
    reported_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    location: GeoPoint
    estimated_clearance_min: int = Field(ge=0)
    casualties_risk: int = Field(default=0, ge=0, le=100)


class CitizenReport(BaseModel):
    report_type: IncidentType
    district: str
    road: str
    severity: Severity = "moderate"
    description: str = ""
    reporter_role: Literal["citizen", "traffic_police", "hospital", "control_room"] = "citizen"
    created_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())


class CongestionPrediction(BaseModel):
    district: str
    horizon: ForecastHorizon
    predicted_congestion_index: int = Field(ge=0, le=100)
    probability: float = Field(ge=0, le=1)
    risk_score: int = Field(ge=0, le=100)
    likely_roads: list[str] = Field(default_factory=list)
    explanation: list[str] = Field(default_factory=list)
    recommended_actions: list[str] = Field(default_factory=list)
    confidence: float = Field(default=0.78, ge=0, le=1)


class AccidentHotspot(BaseModel):
    junction: str
    district: str
    road: str
    accident_probability: float = Field(ge=0, le=1)
    fatality_risk_score: int = Field(ge=0, le=100)
    drivers: list[str] = Field(default_factory=list)
    interventions: list[str] = Field(default_factory=list)


class SmartSignalPlan(BaseModel):
    corridor: str
    district: str
    current_cycle_sec: int = Field(ge=0)
    recommended_cycle_sec: int = Field(ge=0)
    green_wave_offset_sec: int = Field(ge=0)
    expected_delay_reduction_pct: int = Field(ge=0, le=100)
    explanation: str


class EmergencyRoute(BaseModel):
    request_id: str
    incident_location: str
    hospital: str
    police_unit: str
    recommended_route: list[str]
    eta_min: float = Field(ge=0)
    time_saved_min: float = Field(ge=0)
    actions: list[str] = Field(default_factory=list)


class EnforcementMetric(BaseModel):
    label: str
    detections: int = Field(ge=0)
    change_pct: float
    priority_roads: list[str] = Field(default_factory=list)


class WeatherImpact(BaseModel):
    district: str
    rain_risk: int = Field(ge=0, le=100)
    flood_risk: int = Field(ge=0, le=100)
    affected_routes: list[str] = Field(default_factory=list)
    recommendation: str


class AgentRecommendation(BaseModel):
    agent: str
    status: AgentStatus = "active"
    confidence: float = Field(ge=0, le=1)
    severity: Severity = "moderate"
    recommendation: str
    explainability: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)


class AgentRun(BaseModel):
    agent_name: str
    status: AgentStatus
    confidence: float = Field(ge=0, le=1)
    output: dict[str, Any] = Field(default_factory=dict)
    recommendations: list[AgentRecommendation] = Field(default_factory=list)


class AnalyticsSummary(BaseModel):
    statewide_congestion_index: int = Field(ge=0, le=100)
    average_travel_time_min: float = Field(ge=0)
    road_risk_score: int = Field(ge=0, le=100)
    incident_count: int = Field(ge=0)
    fatality_risk_score: int = Field(ge=0, le=100)
    emergency_response_time_min: float = Field(ge=0)
    top_districts_by_congestion: list[DistrictTrafficSnapshot] = Field(default_factory=list)
    monthly_trend: list[dict[str, Any]] = Field(default_factory=list)
    ai_recommendations: list[str] = Field(default_factory=list)


class ExecutiveKPI(BaseModel):
    role: ExecutiveRole
    headline: str
    metrics: dict[str, Any] = Field(default_factory=dict)
    decisions_needed: list[str] = Field(default_factory=list)


class CommandCenterState(BaseModel):
    generated_at: str = Field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    selected_district: str = "Chennai"
    horizon: ForecastHorizon = "30 mins"
    scenario: Literal["normal", "evening_peak", "heavy_rain", "festival_event"] = "evening_peak"
    districts: list[DistrictTrafficSnapshot] = Field(default_factory=list)
    incidents: list[TrafficIncident] = Field(default_factory=list)
    congestion_prediction: CongestionPrediction
    accident_hotspots: list[AccidentHotspot] = Field(default_factory=list)
    signal_plans: list[SmartSignalPlan] = Field(default_factory=list)
    emergency_route: EmergencyRoute
    enforcement_metrics: list[EnforcementMetric] = Field(default_factory=list)
    weather_impact: WeatherImpact
    analytics: AnalyticsSummary
    agent_runs: list[AgentRun] = Field(default_factory=list)
    executive_kpis: list[ExecutiveKPI] = Field(default_factory=list)
    citizen_acknowledgement: str = ""
