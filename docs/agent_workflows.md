# Agent Workflows

## AI Traffic Command Center

1. Ingest traffic sensor, incident, citizen, weather, event, and road-work signals.
2. Normalize to district, road, junction, severity, and confidence.
3. Build command-center KPIs and map layers.
4. Escalate high-risk states to the relevant specialist agent.

## AI Congestion Prediction Agent

1. Read live traffic volume, historical patterns, rain, event, and incident features.
2. Forecast 15 mins, 30 mins, 1 hour, and 24 hours ahead.
3. Emit congestion probability, risk score, likely roads, explanation, and actions.

## AI Accident Prediction Agent

1. Score junctions using historical accidents, speed variance, road geometry, lighting, rain, and enforcement signals.
2. Rank hotspots and estimate fatality risk.
3. Recommend patrol, signage, speed calming, signal, and ambulance staging interventions.

## AI Smart Signal Agent

1. Compare live queue pressure with pedestrian and emergency constraints.
2. Recommend signal cycle length, protected turns, green-wave offsets, and preemption windows.
3. Require human or policy approval before controller write-back.

## AI Emergency Response Agent

1. Locate incident, nearest suitable hospital, ambulance, and police unit.
2. Compute fastest traffic-aware route and diversions.
3. Trigger hospital alert, police dispatch, and temporary signal preemption recommendations.

## AI Enforcement Agent

1. Ingest detection streams for helmet, seatbelt, wrong-side driving, and red-light jumping.
2. Prioritize enforcement by crash risk, corridor severity, and repeat violation clusters.
3. Provide privacy-preserving summaries and review queues.

## AI Weather Impact Agent

1. Fuse rainfall, flood warnings, underpass history, drainage risk, and traffic demand.
2. Recommend rain-aware diversions, heavy-vehicle restrictions, and pump staging.

## Citizen Traffic Agent

1. Accept accident, pothole, flooding, broken signal, and congestion reports.
2. Deduplicate reports and fuse them with police incidents and map telemetry.
3. Escalate high-confidence reports near hotspots.

## Analytics And Executive Agents

1. Compute monthly accident, fatality, congestion, district ranking, and response-time trends.
2. Summarize decisions for minister, commissioner, and district collector dashboards.
3. Generate explainable recommendations with owner, urgency, and expected impact.
