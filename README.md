# TN Traffic AI

Tamil Nadu Smart Traffic Intelligence and Congestion Management Platform.

TN Traffic AI is a production-oriented smart city command center prototype for the **Tamil Nadu Smart Mobility Mission 2035**. It simulates Gemini-powered multi-agent reasoning for congestion prediction, accident risk, smart signals, emergency routing, enforcement, weather impact, citizen reporting, analytics, and executive dashboards.

## What It Includes

- AI Traffic Command Center with live-style district KPIs and traffic map visualization.
- AI Congestion Prediction Agent for 15 min, 30 min, 1 hour, and 24 hour forecasts.
- AI Accident Prediction Agent with hotspot and fatality-risk analysis.
- AI Smart Signal Agent for adaptive timing and green-wave recommendations.
- AI Emergency Response Agent for ambulance routing, police dispatch, and hospital alerts.
- AI Enforcement Agent for helmet, seatbelt, wrong-side driving, and red-light detections.
- AI Weather Impact Agent for rain and flood-aware route recommendations.
- Citizen Traffic Agent for accident, pothole, flooding, and congestion reports.
- Analytics Center, Executive Dashboard, architecture docs, database schema, and API structure.

## Run Locally

```bash
pip install -r requirements.txt
python -m app.main
```

Open the local Gradio URL shown in the terminal, usually `http://127.0.0.1:7860`.

The app runs without secrets in deterministic simulation mode. To enable Gemini responses, set `GEMINI_API_KEY` or `GOOGLE_API_KEY` in your environment.

## Smoke Test

```bash
python -m app.evaluation
```

## Project Structure

```text
app/config.py        secret-safe Gemini settings
app/models.py        Pydantic traffic, agent, incident, analytics schemas
app/demo_data.py     Tamil Nadu demo telemetry and incidents
app/tools.py         scoring engines, predictions, APIs/docs text, chat fallback
app/agents.py        autonomous traffic-agent orchestration
app/orchestrator.py  workflow facade
app/theme.py         Material-inspired responsive design system
app/ui.py            Gradio command center and dashboards
app/evaluation.py    smoke-test scenarios
docs/                production architecture, APIs, schema, workflows
```

## Production Path

The prototype is structured so the deterministic engines can be swapped for live production services:

- Google Maps Platform for live traffic layers, heatmaps, accident zones, and emergency routes.
- Firebase Auth / Identity Platform for role-based access.
- Firestore, Cloud SQL/PostGIS, BigQuery, and Cloud Storage for operational and analytical data.
- Pub/Sub, Dataflow, Cloud Run, Cloud Functions, and Cloud Tasks for real-time ingestion and orchestration.
- Gemini 2.5 Flash for low-latency operational summaries and Gemini 2.5 Pro for deeper executive reasoning.

See `docs/production_blueprint.md`, `docs/agent_workflows.md`, `docs/database_schema.sql`, and `docs/api_structure.md`.
