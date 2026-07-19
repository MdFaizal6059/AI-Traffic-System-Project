"""Smoke-test scenarios for TN Traffic AI."""

from __future__ import annotations

import pandas as pd

from app.models import CitizenReport
from app.orchestrator import run_traffic_workflow


def run_scenarios() -> pd.DataFrame:
    scenarios = [
        ("chennai_evening_peak", "Chennai", "30 mins", "evening_peak", None),
        ("kancheepuram_heavy_rain", "Kancheepuram", "1 hour", "heavy_rain", None),
        (
            "citizen_report_fusion",
            "Chennai",
            "15 mins",
            "evening_peak",
            CitizenReport(report_type="accident", district="Chennai", road="GST Road near Tambaram", severity="critical"),
        ),
        ("vellore_normal", "Vellore", "30 mins", "normal", None),
        ("thanjavur_festival", "Thanjavur", "1 hour", "festival_event", None),
        ("thoothukudi_heavy_rain", "Thoothukudi", "15 mins", "heavy_rain", None),
    ]
    rows = []
    for name, district, horizon, scenario, report in scenarios:
        state = run_traffic_workflow(district=district, horizon=horizon, scenario=scenario, citizen_report=report)
        rows.append(
            {
                "scenario": name,
                "district": state.selected_district,
                "horizon": state.horizon,
                "congestion_prediction": state.congestion_prediction.predicted_congestion_index,
                "risk_score": state.congestion_prediction.risk_score,
                "incident_count": len(state.incidents),
                "agents": len(state.agent_runs),
                "emergency_eta": state.emergency_route.eta_min,
                "acknowledged_report": bool(state.citizen_acknowledgement),
            }
        )
    return pd.DataFrame(rows)


if __name__ == "__main__":
    print(run_scenarios().to_string(index=False))
