"""Workflow facade for TN Traffic AI."""

from __future__ import annotations

from app.agents import ChiefTrafficIntelligenceAgent
from app.config import DEFAULT_MODEL, get_settings
from app.models import CitizenReport, CommandCenterState, ForecastHorizon


def run_traffic_workflow(
    district: str = "Chennai",
    horizon: ForecastHorizon = "30 mins",
    scenario: str = "evening_peak",
    citizen_report: CitizenReport | None = None,
    model_name: str = DEFAULT_MODEL,
    api_key: str | None = None,
) -> CommandCenterState:
    chief = ChiefTrafficIntelligenceAgent(get_settings(model_name, custom_api_key=api_key))
    return chief.run(district=district, horizon=horizon, scenario=scenario, citizen_report=citizen_report)
