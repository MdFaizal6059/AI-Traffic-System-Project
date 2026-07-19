"""Traffic intelligence tools, scoring engines, and architecture text."""

from __future__ import annotations

import json
import math
import re
from statistics import mean
from typing import Any

from pydantic import ValidationError

from app.config import Settings
from app.demo_data import DISTRICT_SNAPSHOTS, ENFORCEMENT_METRICS, HOTSPOTS, INCIDENTS, MONTHLY_TREND
from app.models import (
    AgentRecommendation,
    AnalyticsSummary,
    CitizenReport,
    CommandCenterState,
    CongestionPrediction,
    DistrictTrafficSnapshot,
    EmergencyRoute,
    EvidenceItem,
    ExecutiveKPI,
    ForecastHorizon,
    SmartSignalPlan,
    TrafficIncident,
    WeatherImpact,
)
from app.safety import redact_text


HORIZON_FACTORS: dict[ForecastHorizon, float] = {
    "15 mins": 1.04,
    "30 mins": 1.09,
    "1 hour": 1.14,
    "24 hours": 0.96,
}

SCENARIO_FACTORS = {
    "normal": 0,
    "evening_peak": 9,
    "heavy_rain": 13,
    "festival_event": 16,
}

DISTRICT_ROADS = {
    "Chennai": ["GST Road", "OMR", "Anna Salai", "Inner Ring Road", "ECR"],
    "Kancheepuram": ["NH48", "Sriperumbudur corridor", "Oragadam Road"],
    "Coimbatore": ["Avinashi Road", "Mettupalayam Road", "Trichy Road"],
    "Tiruchirappalli": ["Thanjavur Road", "Cantonment", "NH38"],
    "Madurai": ["Periyar junction", "Madurai Bypass", "Alagar Kovil Road"],
    "Salem": ["NH544", "Five Roads", "Omalur Road"],
    "Tirunelveli": ["Palayamkottai Road", "NH44", "Vannarpettai"],
    "Vellore": ["NH48 bypass", "Katpadi road", "Green Circle"],
    "Thanjavur": ["Trichy road", "Karanthai bypass", "Marys corner"],
    "Thoothukudi": ["Port road", "Palayamkottai highway", "VVD signal"],
}


def clamp(value: float, low: int = 0, high: int = 100) -> int:
    return max(low, min(high, int(round(value))))


def find_district(district: str) -> DistrictTrafficSnapshot:
    return next((item for item in DISTRICT_SNAPSHOTS if item.district == district), DISTRICT_SNAPSHOTS[0])


def scenario_adjusted_snapshot(snapshot: DistrictTrafficSnapshot, scenario: str) -> DistrictTrafficSnapshot:
    bump = SCENARIO_FACTORS.get(scenario, 0)
    rain_bump = 18 if scenario == "heavy_rain" else 4 if scenario == "festival_event" else 0
    event_bump = 12 if scenario == "festival_event" else 0
    return snapshot.model_copy(
        update={
            "congestion_index": clamp(snapshot.congestion_index + bump + event_bump / 2),
            "average_travel_time_min": round(snapshot.average_travel_time_min + (bump * 0.42) + (event_bump * 0.3), 1),
            "road_risk_score": clamp(snapshot.road_risk_score + bump * 0.35 + rain_bump * 0.25),
            "incident_count": int(snapshot.incident_count + bump * 1.8 + event_bump),
            "fatality_risk_score": clamp(snapshot.fatality_risk_score + bump * 0.3 + rain_bump * 0.25),
            "emergency_response_time_min": round(snapshot.emergency_response_time_min + bump * 0.16 + rain_bump * 0.05, 1),
            "rain_impact_score": clamp(snapshot.rain_impact_score + rain_bump),
        }
    )


def adjusted_districts(scenario: str) -> list[DistrictTrafficSnapshot]:
    return [scenario_adjusted_snapshot(item, scenario) for item in DISTRICT_SNAPSHOTS]


def forecast_congestion(snapshot: DistrictTrafficSnapshot, horizon: ForecastHorizon, scenario: str) -> CongestionPrediction:
    factor = HORIZON_FACTORS[horizon]
    weather_pressure = 0.18 * snapshot.rain_impact_score if scenario == "heavy_rain" else 0.06 * snapshot.rain_impact_score
    predicted = clamp(snapshot.congestion_index * factor + weather_pressure + snapshot.incident_count * 0.05)
    probability = min(0.98, max(0.2, predicted / 100 + snapshot.road_risk_score / 500))
    risk_score = clamp(predicted * 0.55 + snapshot.road_risk_score * 0.2 + snapshot.fatality_risk_score * 0.15 + weather_pressure)
    roads = DISTRICT_ROADS.get(snapshot.district, ["arterial corridors"])
    explanation = [
        f"{snapshot.district} base congestion is {snapshot.congestion_index}/100.",
        f"{horizon} forecast applies live volume, incident load, signal efficiency, and scenario pressure.",
        f"Rain impact {snapshot.rain_impact_score}/100 and road risk {snapshot.road_risk_score}/100 influence confidence.",
    ]
    actions = [
        f"Prioritize adaptive signal timing on {roads[0]}.",
        f"Publish congestion advisory for {roads[1] if len(roads) > 1 else roads[0]}.",
        "Keep one patrol and one tow resource staged near the highest-risk junction.",
    ]
    return CongestionPrediction(
        district=snapshot.district,
        horizon=horizon,
        predicted_congestion_index=predicted,
        probability=round(probability, 2),
        risk_score=risk_score,
        likely_roads=roads[:4],
        explanation=explanation,
        recommended_actions=actions,
        confidence=round(min(0.94, 0.68 + risk_score / 400), 2),
    )


def select_incidents(district: str, citizen_report: CitizenReport | None = None) -> list[TrafficIncident]:
    selected = [item for item in INCIDENTS if item.district == district] or INCIDENTS[:3]
    if citizen_report:
        selected = [
            TrafficIncident(
                incident_id=f"CIT-{len(INCIDENTS) + 1:04d}",
                incident_type=citizen_report.report_type,
                district=citizen_report.district,
                road=citizen_report.road,
                severity=citizen_report.severity,
                status="new",
                location=find_district(citizen_report.district).coordinates,
                estimated_clearance_min=18 if citizen_report.severity in {"low", "moderate"} else 36,
                casualties_risk=72 if citizen_report.report_type == "accident" else 24,
            )
        ] + selected
    return selected[:6]


def rank_hotspots(district: str, scenario: str) -> list[Any]:
    rain_bonus = 0.07 if scenario == "heavy_rain" else 0
    event_bonus = 0.04 if scenario == "festival_event" else 0
    district_hotspots = [item for item in HOTSPOTS if item.district == district] or HOTSPOTS
    ranked = []
    for item in district_hotspots:
        probability = min(0.96, item.accident_probability + rain_bonus + event_bonus)
        ranked.append(
            item.model_copy(
                update={
                    "accident_probability": round(probability, 2),
                    "fatality_risk_score": clamp(item.fatality_risk_score + rain_bonus * 100 + event_bonus * 70),
                }
            )
        )
    return sorted(ranked, key=lambda item: item.accident_probability, reverse=True)[:5]


def optimize_signals(snapshot: DistrictTrafficSnapshot, prediction: CongestionPrediction) -> list[SmartSignalPlan]:
    roads = prediction.likely_roads or DISTRICT_ROADS.get(snapshot.district, ["Main corridor"])
    congestion_pressure = max(0, prediction.predicted_congestion_index - 50)
    current_cycle = 120 if snapshot.district == "Chennai" else 105
    plans = []
    for index, road in enumerate(roads[:3]):
        recommended = int(current_cycle + congestion_pressure * 0.45 - index * 6)
        plans.append(
            SmartSignalPlan(
                corridor=road,
                district=snapshot.district,
                current_cycle_sec=current_cycle - index * 5,
                recommended_cycle_sec=max(75, recommended),
                green_wave_offset_sec=18 + index * 9,
                expected_delay_reduction_pct=clamp(10 + congestion_pressure * 0.42 - index * 2, 4, 32),
                explanation=f"Shift green time toward {road} while preserving pedestrian clearance and emergency preemption.",
            )
        )
    return plans


def build_emergency_route(district: str, incidents: list[TrafficIncident], scenario: str) -> EmergencyRoute:
    incident = next((item for item in incidents if item.severity in {"critical", "high"}), incidents[0])
    route_bank = {
        "Chennai": ["Tambaram", "GST Road", "Kathipara", "Guindy", "Rajiv Gandhi Government Hospital"],
        "Kancheepuram": ["Sriperumbudur", "NH48 service road", "Poonamallee", "Saveetha Medical College"],
        "Coimbatore": ["Avinashi Road", "Lakshmi Mills", "GKNM Hospital"],
        "Madurai": ["Periyar", "Goripalayam", "Government Rajaji Hospital"],
        "Vellore": ["Green Circle", "Katpadi road", "CMC Hospital"],
        "Thanjavur": ["Marys corner", "Trichy road", "Thanjavur Medical College Hospital"],
        "Thoothukudi": ["VVD signal", "Port road", "Thoothukudi Government Medical College Hospital"],
    }
    route = route_bank.get(district, [incident.location.label or incident.road, "arterial bypass", "nearest trauma care center"])
    delay = 3.5 if scenario == "heavy_rain" else 1.5 if scenario == "evening_peak" else 0
    eta = max(6.0, find_district(district).emergency_response_time_min - 5.2 + delay)
    return EmergencyRoute(
        request_id=f"ER-{district[:3].upper()}-2035",
        incident_location=incident.road,
        hospital=route[-1],
        police_unit=f"{district} Traffic Patrol Alpha",
        recommended_route=route,
        eta_min=round(eta, 1),
        time_saved_min=round(max(2.4, find_district(district).emergency_response_time_min - eta), 1),
        actions=[
            "Open signal preemption along the blue corridor.",
            "Notify receiving hospital and nearest police unit.",
            "Publish temporary diversion to citizen channels.",
        ],
    )


def summarize_weather(snapshot: DistrictTrafficSnapshot, scenario: str) -> WeatherImpact:
    flood_risk = clamp(snapshot.rain_impact_score * (1.18 if scenario == "heavy_rain" else 0.62))
    roads = DISTRICT_ROADS.get(snapshot.district, ["low-lying corridors"])
    recommendation = (
        f"Route heavy vehicles away from {roads[0]} and pre-stage pumps near low-lying underpasses."
        if flood_risk >= 55
        else f"Monitor rain-sensitive points on {roads[0]} and keep diversion templates ready."
    )
    return WeatherImpact(
        district=snapshot.district,
        rain_risk=snapshot.rain_impact_score,
        flood_risk=flood_risk,
        affected_routes=roads[:3],
        recommendation=recommendation,
    )


def aggregate_analytics(districts: list[DistrictTrafficSnapshot]) -> AnalyticsSummary:
    top = sorted(districts, key=lambda item: item.congestion_index, reverse=True)[:5]
    incident_count = sum(item.incident_count for item in districts)
    congestion = clamp(mean(item.congestion_index for item in districts))
    road_risk = clamp(mean(item.road_risk_score for item in districts))
    fatality = clamp(mean(item.fatality_risk_score for item in districts))
    response = round(mean(item.emergency_response_time_min for item in districts), 1)
    return AnalyticsSummary(
        statewide_congestion_index=congestion,
        average_travel_time_min=round(mean(item.average_travel_time_min for item in districts), 1),
        road_risk_score=road_risk,
        incident_count=incident_count,
        fatality_risk_score=fatality,
        emergency_response_time_min=response,
        top_districts_by_congestion=top,
        monthly_trend=MONTHLY_TREND,
        ai_recommendations=[
            "Synchronize Chennai GST Road, OMR, and Anna Salai timing plans during evening peak.",
            "Deploy accident-prevention patrols to NH48 and Kathipara before high-risk windows.",
            "Pre-stage ambulances at Tambaram, Sriperumbudur, and Avinashi Road for faster response.",
            "Use weather-aware diversion messages when rain risk crosses 55/100.",
        ],
    )


def build_executive_kpis(analytics: AnalyticsSummary, district: str) -> list[ExecutiveKPI]:
    return [
        ExecutiveKPI(
            role="minister",
            headline="Statewide mobility health",
            metrics={
                "congestion_index": analytics.statewide_congestion_index,
                "incident_count": analytics.incident_count,
                "fatality_risk_score": analytics.fatality_risk_score,
            },
            decisions_needed=["Approve high-risk corridor intervention plan", "Fund AI signal expansion to 500 junctions"],
        ),
        ExecutiveKPI(
            role="commissioner",
            headline="City control-room priorities",
            metrics={"response_time_min": analytics.emergency_response_time_min, "road_risk": analytics.road_risk_score},
            decisions_needed=["Rebalance patrol roster", "Escalate top accident hotspots"],
        ),
        ExecutiveKPI(
            role="district_collector",
            headline=f"{district} district action board",
            metrics={"district": district, "rank": next((i + 1 for i, d in enumerate(analytics.top_districts_by_congestion) if d.district == district), "watch")},
            decisions_needed=["Coordinate road works, police, health, and disaster response desks"],
        ),
    ]


def build_agent_recommendations(
    snapshot: DistrictTrafficSnapshot,
    prediction: CongestionPrediction,
    hotspots: list[Any],
    emergency_route: EmergencyRoute,
    weather: WeatherImpact,
) -> list[AgentRecommendation]:
    hotspot = hotspots[0]
    return [
        AgentRecommendation(
            agent="AI Congestion Prediction Agent",
            confidence=prediction.confidence,
            severity="high" if prediction.risk_score >= 70 else "moderate",
            recommendation=f"{prediction.horizon} congestion likely on {', '.join(prediction.likely_roads[:2])}. Risk score {prediction.risk_score}/100.",
            explainability=prediction.explanation,
            evidence=[EvidenceItem(claim="Forecast blends live volume, incidents, weather, and signal efficiency.", confidence=prediction.confidence)],
        ),
        AgentRecommendation(
            agent="AI Accident Prediction Agent",
            confidence=round(min(0.94, hotspot.accident_probability + 0.12), 2),
            severity="critical" if hotspot.fatality_risk_score >= 70 else "high",
            recommendation=f"Accident hotspot detected at {hotspot.junction}; fatality risk {hotspot.fatality_risk_score}/100.",
            explainability=hotspot.drivers,
            evidence=[EvidenceItem(claim="Hotspot ranking from historic collisions, speed variance, weather, and approach geometry.")],
        ),
        AgentRecommendation(
            agent="AI Smart Signal Agent",
            confidence=0.91,
            severity="moderate",
            recommendation=f"Adaptive timing can reduce delay around {prediction.likely_roads[0]} by 10-32%.",
            explainability=["Green-wave offsets prioritize arterial throughput.", "Emergency preemption remains enabled."],
        ),
        AgentRecommendation(
            agent="AI Emergency Response Agent",
            confidence=0.93,
            severity="critical",
            recommendation=f"Route ambulance via {' -> '.join(emergency_route.recommended_route[:3])}; ETA {emergency_route.eta_min} min.",
            explainability=emergency_route.actions,
        ),
        AgentRecommendation(
            agent="AI Enforcement Agent",
            confidence=0.88,
            severity="moderate",
            recommendation=f"{snapshot.enforcement_detections} detections require targeted enforcement in {snapshot.district}.",
            explainability=["Helmet, seatbelt, wrong-side driving, and red-light violations are prioritized by collision risk."],
        ),
        AgentRecommendation(
            agent="AI Weather Impact Agent",
            confidence=0.8,
            severity="high" if weather.flood_risk >= 55 else "moderate",
            recommendation=weather.recommendation,
            explainability=[f"Rain risk {weather.rain_risk}/100.", f"Flood risk {weather.flood_risk}/100."],
        ),
        AgentRecommendation(
            agent="Citizen Traffic Agent",
            confidence=0.86,
            severity="moderate",
            recommendation="Cluster citizen reports with police incidents to validate pothole, flooding, and congestion complaints.",
            explainability=["Duplicate reports raise confidence.", "Reports near hotspots are escalated first."],
        ),
    ]


def build_state(
    district: str,
    horizon: ForecastHorizon,
    scenario: str,
    citizen_report: CitizenReport | None = None,
) -> CommandCenterState:
    districts = adjusted_districts(scenario)
    selected = next((item for item in districts if item.district == district), districts[0])
    incidents = select_incidents(selected.district, citizen_report)
    prediction = forecast_congestion(selected, horizon, scenario)
    hotspots = rank_hotspots(selected.district, scenario)
    signals = optimize_signals(selected, prediction)
    emergency = build_emergency_route(selected.district, incidents, scenario)
    weather = summarize_weather(selected, scenario)
    analytics = aggregate_analytics(districts)
    recommendations = build_agent_recommendations(selected, prediction, hotspots, emergency, weather)
    agent_runs = [
        {
            "agent_name": rec.agent,
            "status": "escalated" if rec.severity == "critical" else "active",
            "confidence": rec.confidence,
            "output": {"recommendation": rec.recommendation, "severity": rec.severity},
            "recommendations": [rec],
        }
        for rec in recommendations
    ]
    acknowledgement = ""
    if citizen_report:
        acknowledgement = (
            f"Citizen report accepted for {citizen_report.road}, {citizen_report.district}. "
            "It has been fused into incident ranking and dispatched to the Citizen Traffic Agent."
        )
    return CommandCenterState(
        selected_district=selected.district,
        horizon=horizon,
        scenario=scenario,
        districts=districts,
        incidents=incidents,
        congestion_prediction=prediction,
        accident_hotspots=hotspots,
        signal_plans=signals,
        emergency_route=emergency,
        enforcement_metrics=ENFORCEMENT_METRICS,
        weather_impact=weather,
        analytics=analytics,
        agent_runs=agent_runs,
        executive_kpis=build_executive_kpis(analytics, selected.district),
        citizen_acknowledgement=acknowledgement,
    )


class GeminiTrafficClient:
    """Optional Gemini reasoning layer with deterministic fallback."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.model = settings.validate_model()
        self.client = None
        if settings.api_key:
            try:
                from google import genai

                self.client = genai.Client(api_key=settings.api_key)
            except Exception:
                self.client = None

    def ask(self, prompt: str) -> str:
        if not self.client:
            return ""
        try:
            response = self.client.models.generate_content(model=self.model, contents=prompt)
            return getattr(response, "text", "") or ""
        except Exception:
            return ""


def answer_traffic_query(message: str, state: CommandCenterState, settings: Settings) -> str:
    clean = redact_text(message.strip())
    prompt = f"""
You are TN Traffic AI, a Gemini-powered traffic intelligence assistant for Tamil Nadu.
Answer with operational recommendations, concise reasoning, and safety caveats.
Never claim live camera or dispatch integration unless provided by the state JSON.

Question: {clean}
State JSON: {state.model_dump_json()[:9000]}
"""
    llm_answer = GeminiTrafficClient(settings).ask(prompt)
    if llm_answer:
        return redact_text(llm_answer)

    prediction = state.congestion_prediction
    hotspot = state.accident_hotspots[0]
    emergency = state.emergency_route
    if re.search(r"ambulance|emergency|hospital|eta|route", clean, re.I):
        return (
            f"Recommended emergency route: {' -> '.join(emergency.recommended_route)}. "
            f"ETA is {emergency.eta_min} minutes, saving about {emergency.time_saved_min} minutes. "
            "Keep signal preemption active and notify the receiving hospital."
        )
    if re.search(r"accident|fatal|hotspot|risk", clean, re.I):
        return (
            f"Highest accident risk is {hotspot.junction} on {hotspot.road}. "
            f"Probability is {math.floor(hotspot.accident_probability * 100)}% with fatality risk {hotspot.fatality_risk_score}/100. "
            f"Drivers: {', '.join(hotspot.drivers)}."
        )
    if re.search(r"rain|flood|weather", clean, re.I):
        weather = state.weather_impact
        return (
            f"{weather.district} rain risk is {weather.rain_risk}/100 and flood risk is {weather.flood_risk}/100. "
            f"Affected routes: {', '.join(weather.affected_routes)}. {weather.recommendation}"
        )
    return (
        f"For {prediction.district}, {prediction.horizon} predicted congestion is "
        f"{prediction.predicted_congestion_index}/100 with risk score {prediction.risk_score}/100. "
        f"Likely roads: {', '.join(prediction.likely_roads)}. "
        f"Recommended action: {prediction.recommended_actions[0]}"
    )


def parse_citizen_report_json_or_text(text: str) -> CitizenReport | None:
    if not text.strip():
        return None
    try:
        payload = json.loads(text)
        return CitizenReport.model_validate(payload)
    except (json.JSONDecodeError, ValidationError):
        return None


def architecture_markdown() -> str:
    return """## Full Backend Architecture

```text
Traffic cameras, loop sensors, GPS fleets, citizen reports, weather, hospitals
        |
Ingestion Gateway -> Pub/Sub event bus -> Dataflow validation/enrichment
        |
Operational Stores: Firestore + Cloud SQL/PostGIS + BigQuery + object storage
        |
AI Agent Layer: Gemini reasoning + prediction services + policy guardrails
        |
API Gateway: REST, WebSocket live telemetry, role-based dashboards
        |
Command Center, Executive Dashboards, Citizen Mobile App, Emergency Console
```

Production services:
- Identity: Firebase Auth / Identity Platform with role-based access control.
- Data: Firestore for live operational state, Cloud SQL/PostGIS for geospatial records, BigQuery for analytics, Cloud Storage for CCTV evidence.
- AI: Gemini 2.5 Flash for low-latency summaries, Gemini 2.5 Pro for executive reasoning, deterministic scoring services for safety-critical fallback.
- Maps: Google Maps live layers, heatmaps, routes, geofences, and district overlays.
- Reliability: Pub/Sub, Cloud Run, Cloud Functions, Cloud Tasks, audit logs, SLO dashboards, disaster recovery.
- Governance: human approval for dispatch-affecting actions, explainability logs, data retention policies, PII redaction, model confidence thresholds.
"""


def database_schema_markdown() -> str:
    return """## Database Schema

```sql
CREATE TABLE users (
  user_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  email TEXT UNIQUE,
  role TEXT NOT NULL,
  district TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE traffic_reports (
  report_id TEXT PRIMARY KEY,
  district TEXT NOT NULL,
  road TEXT NOT NULL,
  type TEXT NOT NULL,
  severity TEXT NOT NULL,
  status TEXT NOT NULL,
  lat DOUBLE PRECISION,
  lng DOUBLE PRECISION,
  timestamp TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE accident_records (
  accident_id TEXT PRIMARY KEY,
  district TEXT NOT NULL,
  road TEXT NOT NULL,
  fatalities INT DEFAULT 0,
  injuries INT DEFAULT 0,
  weather TEXT,
  event_time TIMESTAMPTZ NOT NULL
);

CREATE TABLE congestion_predictions (
  prediction_id TEXT PRIMARY KEY,
  district TEXT NOT NULL,
  road TEXT NOT NULL,
  horizon TEXT NOT NULL,
  risk_score INT NOT NULL,
  probability NUMERIC(4,3),
  explanation JSONB,
  forecast_time TIMESTAMPTZ NOT NULL
);

CREATE TABLE signal_plans (
  plan_id TEXT PRIMARY KEY,
  district TEXT NOT NULL,
  junction TEXT NOT NULL,
  current_cycle_sec INT,
  recommended_cycle_sec INT,
  green_wave_offset_sec INT,
  expected_delay_reduction_pct INT,
  approved_by TEXT,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE emergency_requests (
  request_id TEXT PRIMARY KEY,
  incident_location TEXT NOT NULL,
  hospital TEXT NOT NULL,
  police_unit TEXT,
  recommended_route JSONB,
  eta_min NUMERIC(5,2),
  status TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);
```
"""


def api_markdown() -> str:
    return """## API Structure

```http
GET    /api/traffic?district=Chennai
GET    /api/predictions?district=Chennai&horizon=30m
GET    /api/accidents/hotspots?district=Chennai
POST   /api/signals/optimize
POST   /api/emergency-route
POST   /api/reports
GET    /api/analytics/monthly?district=all
GET    /api/executive/kpis?role=minister
POST   /api/assistant/query
WS     /api/live/traffic-stream
```

Core response contract:
- `confidence`: agent confidence from 0 to 1.
- `riskScore`: normalized 0-100 operational score.
- `explanation`: feature-level factors used by the agent.
- `recommendations`: safe actions with owner and urgency.
- `requiresHumanApproval`: true for dispatch, enforcement, or signal-control actions.
"""


def workflows_markdown() -> str:
    return """## Agent Workflows

1. Traffic Command Center Agent: ingest traffic, weather, reports, and road network data; produce district status and live alerts.
2. Congestion Prediction Agent: forecast 15 min, 30 min, 1 hour, and 24 hour congestion with risk scores and likely corridors.
3. Accident Prediction Agent: rank hotspots by probability, fatality risk, road geometry, time, weather, and enforcement signals.
4. Smart Signal Agent: recommend adaptive cycle length, green-wave offsets, pedestrian safety windows, and emergency preemption.
5. Emergency Response Agent: select fastest hospital route, preempt signals, alert police, and notify hospitals.
6. Enforcement Agent: prioritize helmet, seatbelt, wrong-side, and red-light detections by crash prevention value.
7. Weather Impact Agent: convert rain and flood signals into route risk and diversion plans.
8. Citizen Traffic Agent: triage accident, pothole, flooding, and congestion reports; deduplicate and escalate reports near hotspots.
9. Analytics Agent: compute trends, district rankings, fatality analytics, and executive recommendations.
10. Executive Dashboard Agent: tailor KPIs for minister, commissioner, and district collector decisions.
"""
