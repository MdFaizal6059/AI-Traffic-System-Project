"""Autonomous AI agent layer for TN Traffic AI."""

from __future__ import annotations

from app.config import Settings
from app.models import CitizenReport, CommandCenterState, ForecastHorizon
from app.tools import (
    adjusted_districts,
    aggregate_analytics,
    build_emergency_route,
    build_state,
    forecast_congestion,
    optimize_signals,
    rank_hotspots,
    summarize_weather,
)


class TrafficCommandCenterAgent:
    role = "Builds the live state-wide traffic dashboard and district overview."

    def run(self, scenario: str):
        districts = adjusted_districts(scenario)
        return districts, aggregate_analytics(districts)


class CongestionPredictionAgent:
    role = "Predicts congestion 15 mins, 30 mins, 1 hour, and 24 hours ahead."

    def run(self, district_snapshot, horizon: ForecastHorizon, scenario: str):
        return forecast_congestion(district_snapshot, horizon, scenario)


class AccidentPredictionAgent:
    role = "Detects accident hotspots, fatality risk, and junction risk drivers."

    def run(self, district: str, scenario: str):
        return rank_hotspots(district, scenario)


class SmartSignalAgent:
    role = "Recommends adaptive timing, green-wave offsets, and emergency preemption."

    def run(self, district_snapshot, prediction):
        return optimize_signals(district_snapshot, prediction)


class EmergencyResponseAgent:
    role = "Routes ambulances, alerts police units, and notifies hospitals."

    def run(self, district: str, incidents, scenario: str):
        return build_emergency_route(district, incidents, scenario)


class WeatherImpactAgent:
    role = "Scores rain and flood impact on road operations."

    def run(self, district_snapshot, scenario: str):
        return summarize_weather(district_snapshot, scenario)


class ChiefTrafficIntelligenceAgent:
    """Coordinates all domain agents into one operational state."""

    def __init__(self, settings: Settings):
        self.settings = settings
        self.command_center_agent = TrafficCommandCenterAgent()
        self.congestion_agent = CongestionPredictionAgent()
        self.accident_agent = AccidentPredictionAgent()
        self.signal_agent = SmartSignalAgent()
        self.emergency_agent = EmergencyResponseAgent()
        self.weather_agent = WeatherImpactAgent()

    def run(
        self,
        district: str = "Chennai",
        horizon: ForecastHorizon = "30 mins",
        scenario: str = "evening_peak",
        citizen_report: CitizenReport | None = None,
    ) -> CommandCenterState:
        return build_state(district=district, horizon=horizon, scenario=scenario, citizen_report=citizen_report)
