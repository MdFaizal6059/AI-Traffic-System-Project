"""Responsive Gradio command center for TN Traffic AI."""

from __future__ import annotations

from html import escape

import gradio as gr

from app.config import ALLOWED_MODELS, DEFAULT_MODEL, get_settings
from app.demo_data import DISTRICT_SNAPSHOTS
from app.models import CitizenReport, CommandCenterState
from app.orchestrator import run_traffic_workflow
from app.runtime_info import version_report
from app.theme import CUSTOM_CSS, hero_html
from app.tools import answer_traffic_query, api_markdown, architecture_markdown, database_schema_markdown, workflows_markdown


DISTRICT_CHOICES = [item.district for item in DISTRICT_SNAPSHOTS]
HORIZON_CHOICES = ["15 mins", "30 mins", "1 hour", "24 hours"]
SCENARIO_CHOICES = ["normal", "evening_peak", "heavy_rain", "festival_event"]
REPORT_TYPES = [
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
SEVERITIES = ["low", "moderate", "high", "critical"]
AGENT_COLORS = ["#4285F4", "#EA4335", "#34A853", "#1a73e8", "#FBBC05", "#0f9d58", "#f97316", "#7c3aed"]


def _score_color(score: int) -> str:
    if score >= 75:
        return "#EA4335"
    if score >= 55:
        return "#FBBC05"
    return "#34A853"


def _selected_snapshot(state: CommandCenterState):
    return next((item for item in state.districts if item.district == state.selected_district), state.districts[0])


def _kpi_card(label: str, value: str, sub: str, color: str) -> str:
    return f"""
    <div class="tn-card tn-kpi">
      <label>{escape(label)}</label>
      <strong style="color:{color}">{escape(value)}</strong>
      <span>{escape(sub)}</span>
    </div>
    """


def _render_map(state: CommandCenterState) -> str:
    selected = _selected_snapshot(state)
    hotspot_color = _score_color(state.congestion_prediction.risk_score)
    return f"""
    <div class="tn-panel tn-map-wrap">
      <div class="tn-map-head">
        <span>Live traffic, heatmap, accident zones, congestion zones, emergency routes</span>
        <span>Selected: {escape(selected.district)} | {escape(state.horizon)}</span>
      </div>
      <div class="tn-map">
        <svg viewBox="0 0 920 430" role="img" aria-label="Tamil Nadu traffic intelligence map">
          <defs>
            <linearGradient id="sea" x1="0" x2="1">
              <stop offset="0" stop-color="#eaf4ff"/>
              <stop offset="1" stop-color="#bfe4ff"/>
            </linearGradient>
            <filter id="softShadow" x="-20%" y="-20%" width="140%" height="140%">
              <feDropShadow dx="0" dy="8" stdDeviation="10" flood-color="#4285F4" flood-opacity=".18"/>
            </filter>
          </defs>
          <rect width="920" height="430" fill="#f8fbff"/>
          <path d="M665 0 L920 0 L920 430 L710 430 C705 365 735 316 712 260 C691 209 723 166 690 122 C669 94 677 52 665 0Z" fill="url(#sea)"/>
          <path d="M284 34 C390 10 508 30 615 92 C682 131 715 219 684 298 C653 377 566 416 451 405 C325 392 209 348 155 255 C102 165 167 61 284 34Z" fill="#f7fff9" stroke="#bfd8cc" stroke-width="2"/>
          <path d="M170 270 C260 230 359 218 455 195 C556 170 610 130 684 92" fill="none" stroke="#34A853" stroke-width="7" stroke-linecap="round" opacity=".82"/>
          <path d="M190 250 C301 246 392 260 503 254 C594 249 642 232 700 210" fill="none" stroke="#FBBC05" stroke-width="6" stroke-linecap="round"/>
          <path d="M260 86 C311 146 342 199 378 260 C417 327 478 363 552 396" fill="none" stroke="#34A853" stroke-width="6" stroke-linecap="round"/>
          <path d="M610 88 C590 151 582 203 594 263 C605 319 633 359 673 393" fill="none" stroke="#EA4335" stroke-width="7" stroke-linecap="round"/>
          <path d="M242 126 C318 158 387 176 476 188 C554 199 617 208 700 240" fill="none" stroke="#EA4335" stroke-width="5" stroke-linecap="round" opacity=".84"/>
          <path d="M310 390 C352 328 407 285 455 241 C502 198 552 147 604 70" fill="none" stroke="#4285F4" stroke-width="4" stroke-linecap="round" stroke-dasharray="10 8"/>
          <g font-family="Inter, Arial" font-size="13" fill="#334155" font-weight="700">
            <text x="640" y="82">Chennai</text>
            <text x="566" y="134">Kancheepuram</text>
            <text x="210" y="156">Coimbatore</text>
            <text x="428" y="222">Tiruchirappalli</text>
            <text x="340" y="304">Madurai</text>
            <text x="356" y="152">Salem</text>
            <text x="362" y="384">Tirunelveli</text>
            <text x="470" y="110">Vellore</text>
            <text x="510" y="220">Thanjavur</text>
            <text x="430" y="360">Thoothukudi</text>
          </g>
          <g filter="url(#softShadow)">
            <circle cx="640" cy="98" r="17" fill="#fff" stroke="{hotspot_color}" stroke-width="5"/>
            <circle cx="594" cy="263" r="14" fill="#fff" stroke="#EA4335" stroke-width="5"/>
            <circle cx="242" cy="126" r="13" fill="#fff" stroke="#EA4335" stroke-width="5"/>
            <circle cx="453" cy="241" r="14" fill="#fff" stroke="#4285F4" stroke-width="5"/>
            <circle cx="340" cy="304" r="12" fill="#fff" stroke="#FBBC05" stroke-width="5"/>
            <circle cx="470" cy="125" r="12" fill="#fff" stroke="#EA4335" stroke-width="5"/>
            <circle cx="510" cy="235" r="12" fill="#fff" stroke="#34A853" stroke-width="5"/>
            <circle cx="430" cy="375" r="12" fill="#fff" stroke="#FBBC05" stroke-width="5"/>
          </g>
          <g fill="#fff" stroke="#0b57d0" stroke-width="3">
            <circle cx="604" cy="70" r="10"/>
            <circle cx="310" cy="390" r="10"/>
          </g>
          <g transform="translate(24 24)">
            <rect width="190" height="152" rx="8" fill="rgba(255,255,255,.92)" stroke="#dbe3ef"/>
            <text x="14" y="28" font-size="14" font-weight="800" fill="#172033">Congestion Index</text>
            <text x="14" y="66" font-size="34" font-weight="900" fill="{_score_color(selected.congestion_index)}">{selected.congestion_index}</text>
            <text x="72" y="65" font-size="15" fill="#5f6f85">/ 100</text>
            <path d="M16 112 C34 84 48 128 66 104 C84 80 106 116 126 94 C144 76 160 96 176 86" fill="none" stroke="#FBBC05" stroke-width="4" stroke-linecap="round"/>
          </g>
          <g transform="translate(24 194)">
            <rect width="205" height="156" rx="8" fill="rgba(255,255,255,.92)" stroke="#dbe3ef"/>
            <text x="14" y="28" font-size="14" font-weight="800" fill="#172033">Layer Legend</text>
            <rect x="16" y="46" width="26" height="6" rx="3" fill="#34A853"/><text x="52" y="53" font-size="12" fill="#536579">Low flow impact</text>
            <rect x="16" y="72" width="26" height="6" rx="3" fill="#FBBC05"/><text x="52" y="79" font-size="12" fill="#536579">Moderate congestion</text>
            <rect x="16" y="98" width="26" height="6" rx="3" fill="#EA4335"/><text x="52" y="105" font-size="12" fill="#536579">Severe congestion</text>
            <path d="M16 128 L44 128" stroke="#4285F4" stroke-width="4" stroke-dasharray="8 6"/><text x="52" y="132" font-size="12" fill="#536579">Emergency route</text>
          </g>
        </svg>
      </div>
    </div>
    """


def _render_agents(state: CommandCenterState) -> str:
    rows = []
    for index, run in enumerate(state.agent_runs):
        rec = run.recommendations[0]
        color = AGENT_COLORS[index % len(AGENT_COLORS)]
        rows.append(
            f"""
            <div class="tn-agent">
              <div class="tn-agent-icon" style="background:{color}">{index + 1}</div>
              <div>
                <b>{escape(run.agent_name)}</b>
                <p>{escape(rec.recommendation)}</p>
              </div>
              <div class="tn-confidence">{int(run.confidence * 100)}%</div>
            </div>
            """
        )
    return f"""
    <aside class="tn-side">
      <h3>AI Agent Orchestration</h3>
      <div class="tn-alert">Gemini reasoning layer is ready; deterministic safety fallback is active when no key is configured.</div>
      {''.join(rows)}
    </aside>
    """


def _render_rankings(state: CommandCenterState) -> str:
    rows = []
    for district in state.analytics.top_districts_by_congestion:
        rows.append(
            f"""
            <div class="tn-bar">
              <span>{escape(district.district)}</span>
              <div class="tn-track"><div class="tn-fill" style="width:{district.congestion_index}%"></div></div>
              <b>{district.congestion_index}</b>
            </div>
            """
        )
    return "".join(rows)


def _render_incidents(state: CommandCenterState) -> str:
    rows = []
    for incident in state.incidents[:4]:
        rows.append(
            f"""
            <div class="tn-list-row">
              <span>{escape(incident.road)}<small>{escape(incident.incident_type.replace('_', ' ').title())} - {escape(incident.status.title())}</small></span>
              <b style="color:{_score_color(incident.casualties_risk)}">{escape(incident.severity.title())}</b>
            </div>
            """
        )
    return "".join(rows)


def render_command_center(state: CommandCenterState) -> str:
    selected = _selected_snapshot(state)
    kpis = [
        ("Congestion Index", f"{state.analytics.statewide_congestion_index}/100", f"{selected.district}: {selected.congestion_index}/100", _score_color(state.analytics.statewide_congestion_index)),
        ("Average Travel Time", f"{state.analytics.average_travel_time_min} min", f"{selected.district}: {selected.average_travel_time_min} min", "#172033"),
        ("Road Risk Score", f"{state.analytics.road_risk_score}/100", "accident and geometry weighted", _score_color(state.analytics.road_risk_score)),
        ("Incident Count", str(state.analytics.incident_count), "statewide active reports", "#EA4335"),
        ("Fatality Risk Score", f"{state.analytics.fatality_risk_score}/100", "hotspot normalized", _score_color(state.analytics.fatality_risk_score)),
        ("Emergency Response Time", f"{state.analytics.emergency_response_time_min} min", f"route ETA {state.emergency_route.eta_min} min", "#4285F4"),
    ]
    nav_items = [
        "Command Center",
        "AI Agents",
        "Analytics Center",
        "Executive Dashboard",
        "Live Traffic",
        "Incidents",
        "Smart Signals",
        "Enforcement",
        "Emergency Response",
        "Weather Impact",
        "Citizen Traffic",
        "Reports",
    ]
    nav = "".join(
        f'<div class="tn-nav-item {"active" if i == 0 else ""}"><span class="tn-dot"></span>{escape(item)}</div>'
        for i, item in enumerate(nav_items)
    )
    trend_rows = "".join(
        f"""
        <div class="tn-list-row">
          <span>{escape(str(item['month']))}<small>Congestion {item['congestion']} - Incidents {item['incidents']}</small></span>
          <b>{item['fatality_risk']}</b>
        </div>
        """
        for item in state.analytics.monthly_trend[-4:]
    )
    acknowledgement = f'<div class="tn-alert">{escape(state.citizen_acknowledgement)}</div>' if state.citizen_acknowledgement else ""
    return f"""
    <div class="tn-shell">
      <nav class="tn-nav">{nav}</nav>
      <main class="tn-main">
        <section class="tn-panel tn-command">
          <div>
            <h2>AI Traffic Command Center</h2>
            <small>Real-time network overview with AI insights for {escape(state.selected_district)}</small>
          </div>
          <div class="tn-search">Ask Gemini traffic intelligence: "Which roads need signal priority?"</div>
        </section>
        {acknowledgement}
        <section class="tn-grid-kpis">{''.join(_kpi_card(*item) for item in kpis)}</section>
        {_render_map(state)}
        <section class="tn-bottom-grid">
          <div class="tn-card" style="padding:14px">
            <h3 class="tn-section-title">District Rankings</h3>
            <div class="tn-bars">{_render_rankings(state)}</div>
          </div>
          <div class="tn-card" style="padding:14px">
            <h3 class="tn-section-title">Active Incidents</h3>
            {_render_incidents(state)}
          </div>
          <div class="tn-card" style="padding:14px">
            <h3 class="tn-section-title">Emergency Response</h3>
            <div class="tn-list-row"><span>Recommended route<small>{escape(' -> '.join(state.emergency_route.recommended_route))}</small></span><b>{state.emergency_route.eta_min} min</b></div>
            <div class="tn-list-row"><span>Hospital<small>{escape(state.emergency_route.hospital)}</small></span><b>{state.emergency_route.time_saved_min} min saved</b></div>
          </div>
        </section>
        <section class="tn-bottom-grid">
          <div class="tn-card" style="padding:14px">
            <h3 class="tn-section-title">Monthly Trends</h3>
            {trend_rows}
          </div>
          <div class="tn-card" style="padding:14px">
            <h3 class="tn-section-title">Smart Signal Optimization</h3>
            {''.join(f'<div class="tn-list-row"><span>{escape(plan.corridor)}<small>{escape(plan.explanation)}</small></span><b>{plan.expected_delay_reduction_pct}%</b></div>' for plan in state.signal_plans[:3])}
          </div>
          <div class="tn-card" style="padding:14px">
            <h3 class="tn-section-title">Weather and Enforcement</h3>
            <div class="tn-list-row"><span>Rain impact<small>{escape(state.weather_impact.recommendation)}</small></span><b>{state.weather_impact.rain_risk}/100</b></div>
            {''.join(f'<div class="tn-list-row"><span>{escape(metric.label)}<small>{escape(", ".join(metric.priority_roads[:2]))}</small></span><b>{metric.detections}</b></div>' for metric in state.enforcement_metrics[:2])}
          </div>
        </section>
      </main>
      {_render_agents(state)}
    </div>
    """


def render_agent_workflows(state: CommandCenterState) -> str:
    cards = []
    for run in state.agent_runs:
        rec = run.recommendations[0]
        factors = "".join(f"<li>{escape(item)}</li>" for item in rec.explainability[:4])
        cards.append(
            f"""
            <div class="tn-doc-card">
              <h3>{escape(run.agent_name)}</h3>
              <p><b>Status:</b> {escape(run.status.title())} | <b>Confidence:</b> {int(run.confidence * 100)}%</p>
              <p>{escape(rec.recommendation)}</p>
              <ul>{factors}</ul>
            </div>
            """
        )
    return f'<div class="tn-arch-grid">{"".join(cards)}</div>'


def render_analytics(state: CommandCenterState) -> str:
    kpis = state.executive_kpis
    executive_cards = []
    for item in kpis:
        decisions = "".join(f"<li>{escape(decision)}</li>" for decision in item.decisions_needed)
        executive_cards.append(
            f"""
            <div class="tn-doc-card">
              <h3>{escape(item.role.replace('_', ' ').title())}</h3>
              <p>{escape(item.headline)}</p>
              <pre>{escape(str(item.metrics))}</pre>
              <ul>{decisions}</ul>
            </div>
            """
        )
    recommendations = "".join(f"<li>{escape(item)}</li>" for item in state.analytics.ai_recommendations)
    return f"""
    <div class="tn-arch-grid">{''.join(executive_cards)}</div>
    <div class="tn-doc-card" style="margin-top:12px">
      <h3>AI Recommendations</h3>
      <ul>{recommendations}</ul>
    </div>
    """


def run_dashboard(district: str, horizon: str, scenario: str, model_name: str, api_key: str | None = None):
    state = run_traffic_workflow(district=district, horizon=horizon, scenario=scenario, model_name=model_name, api_key=api_key)
    analytics_html = render_analytics(state)
    return (
        render_command_center(state),
        render_agent_workflows(state),
        analytics_html,
        analytics_html,
        state.model_dump(mode="json"),
    )


def submit_citizen_report(report_type, district, road, severity, description, horizon, scenario, model_name, api_key: str | None = None):
    report = CitizenReport(
        report_type=report_type,
        district=district,
        road=road or "Location pending GPS confirmation",
        severity=severity,
        description=description or "",
    )
    state = run_traffic_workflow(district=district, horizon=horizon, scenario=scenario, citizen_report=report, model_name=model_name, api_key=api_key)
    ack = f"""
    <div class="tn-alert">
      Report accepted for {escape(report.road)}. The Citizen Traffic Agent fused it into incident triage, accident risk, and dispatch recommendations.
    </div>
    """
    analytics_html = render_analytics(state)
    return ack, render_command_center(state), render_agent_workflows(state), analytics_html, analytics_html, state.model_dump(mode="json")


def chat_with_traffic_ai(message: str, history: list[dict[str, str]], model_name: str, district: str, horizon: str, scenario: str, api_key: str | None = None):
    history = history or []
    if not message.strip():
        return history, ""
    state = run_traffic_workflow(district=district, horizon=horizon, scenario=scenario, model_name=model_name, api_key=api_key)
    answer = answer_traffic_query(message, state, get_settings(model_name, custom_api_key=api_key))
    history.append({"role": "user", "content": message})
    history.append({"role": "assistant", "content": answer})
    return history, ""


def build_app() -> gr.Blocks:
    settings = get_settings()
    report = version_report()
    with gr.Blocks(theme=gr.themes.Soft(primary_hue="blue", neutral_hue="slate"), css=CUSTOM_CSS, title=settings.app_name) as demo:
        gr.HTML(hero_html(settings.secret_status()["message"]))
        gr.Markdown(
            f"Runtime: `{report['runtime']}` | Python `{report['python']}` | Models: `{report['allowed_models']}` | Mission: `{report['mission']}`"
        )
        with gr.Row():
            district = gr.Dropdown(DISTRICT_CHOICES, value="Chennai", label="District")
            horizon = gr.Dropdown(HORIZON_CHOICES, value="30 mins", label="Prediction Horizon")
            scenario = gr.Dropdown(SCENARIO_CHOICES, value="evening_peak", label="Scenario")
            model_name = gr.Dropdown(list(ALLOWED_MODELS), value=DEFAULT_MODEL, label="Gemini Model")
            run_btn = gr.Button("Run AI Agents", variant="primary")

        with gr.Accordion("API Settings (Optional)", open=False):
            api_key_input = gr.Textbox(type="password", label="Gemini API Key", placeholder="Enter AIzaSy... (Overrides environment key)")

        with gr.Tab("Command Center"):
            dashboard = gr.HTML()
        with gr.Tab("AI Agent Workflows"):
            agent_workflows = gr.HTML()
        with gr.Tab("Citizen Traffic Agent"):
            gr.Markdown("### Report an issue")
            with gr.Row():
                report_type = gr.Dropdown(REPORT_TYPES, value="accident", label="Issue Type")
                report_district = gr.Dropdown(DISTRICT_CHOICES, value="Chennai", label="District")
                severity = gr.Dropdown(SEVERITIES, value="high", label="Severity")
            road = gr.Textbox(label="Road or junction", value="GST Road near Tambaram")
            description = gr.Textbox(label="Description", value="Two-wheeler crash with lane blockage near signal.", lines=3)
            submit_report_btn = gr.Button("Submit Citizen Report", variant="primary")
            citizen_ack = gr.HTML()
        with gr.Tab("Analytics Center"):
            analytics = gr.HTML()
        with gr.Tab("Executive Dashboard"):
            gr.Markdown("### State-wide KPIs, minister dashboard, commissioner dashboard, and district collector dashboard")
            executive = gr.HTML()
        with gr.Tab("Architecture"):
            gr.Markdown(architecture_markdown())
            gr.Markdown(workflows_markdown())
            gr.Markdown(database_schema_markdown())
            gr.Markdown(api_markdown())
        with gr.Tab("Traffic Assistant"):
            chat = gr.Chatbot(label="TN Traffic AI Assistant", height=500, type="messages", show_copy_button=True)
            chat_message = gr.Textbox(
                label="Ask Gemini traffic intelligence",
                placeholder="Which Chennai roads will likely be congested after 5 PM today?",
                lines=3,
            )
            with gr.Row():
                chat_send = gr.Button("Send", variant="primary")
                chat_clear = gr.Button("Clear")
        with gr.Tab("State JSON"):
            raw_state = gr.JSON(label="CommandCenterState")

        control_inputs = [district, horizon, scenario, model_name, api_key_input]
        core_outputs = [dashboard, agent_workflows, analytics, executive, raw_state]
        run_btn.click(run_dashboard, inputs=control_inputs, outputs=core_outputs)
        demo.load(run_dashboard, inputs=control_inputs, outputs=core_outputs)
        for control in [district, horizon, scenario, model_name]:
            control.change(run_dashboard, inputs=control_inputs, outputs=core_outputs)
        submit_report_btn.click(
            submit_citizen_report,
            inputs=[report_type, report_district, road, severity, description, horizon, scenario, model_name, api_key_input],
            outputs=[citizen_ack, dashboard, agent_workflows, analytics, executive, raw_state],
        )
        chat_send.click(chat_with_traffic_ai, inputs=[chat_message, chat, model_name, district, horizon, scenario, api_key_input], outputs=[chat, chat_message])
        chat_message.submit(chat_with_traffic_ai, inputs=[chat_message, chat, model_name, district, horizon, scenario, api_key_input], outputs=[chat, chat_message])
        chat_clear.click(lambda: [], inputs=[], outputs=[chat])
    return demo


if __name__ == "__main__":
    build_app().launch()
