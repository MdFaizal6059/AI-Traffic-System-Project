# API Structure

## Traffic

```http
GET /api/traffic?district=Chennai
```

Returns live district KPIs, incidents, heatmap layers, and map annotations.

## Predictions

```http
GET /api/predictions?district=Chennai&horizon=30m
```

Returns congestion index, probability, risk score, likely roads, explanations, and recommended actions.

## Accident Hotspots

```http
GET /api/accidents/hotspots?district=Chennai
```

Returns junction probability, fatality risk, driver factors, and interventions.

## Smart Signals

```http
POST /api/signals/optimize
Content-Type: application/json

{
  "district": "Chennai",
  "corridor": "GST Road",
  "constraints": ["pedestrian_clearance", "emergency_preemption"]
}
```

Returns recommended cycle length, green-wave offset, delay reduction, and approval requirement.

## Emergency Route

```http
POST /api/emergency-route
Content-Type: application/json

{
  "incidentLocation": "GST Road near Tambaram",
  "district": "Chennai",
  "vehicleType": "ambulance"
}
```

Returns hospital, police unit, route, ETA, time saved, and dispatch actions.

## Citizen Reports

```http
POST /api/reports
Content-Type: application/json

{
  "type": "accident",
  "district": "Chennai",
  "road": "GST Road near Tambaram",
  "severity": "critical",
  "description": "Two-wheeler crash with lane blockage"
}
```

Returns report ID, triage status, fused incident score, and next action.

## Analytics

```http
GET /api/analytics/monthly?district=all
GET /api/executive/kpis?role=minister
```

Returns monthly trends, district rankings, fatality analytics, and executive recommendations.

## Assistant

```http
POST /api/assistant/query
Content-Type: application/json

{
  "query": "Which Chennai roads need signal priority in the next 30 minutes?",
  "district": "Chennai"
}
```

Returns Gemini or deterministic fallback answer with evidence and confidence.

## Live Stream

```http
WS /api/live/traffic-stream
```

Streams map layer deltas, incidents, risk alerts, and agent recommendations.
