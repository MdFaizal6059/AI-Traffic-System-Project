"""Dashboard styling for TN Traffic AI."""


CUSTOM_CSS = """
:root {
  --tn-blue: #4285F4;
  --tn-green: #34A853;
  --tn-yellow: #FBBC05;
  --tn-red: #EA4335;
  --tn-ink: #172033;
  --tn-muted: #5f6f85;
  --tn-line: #dbe3ef;
  --tn-bg: #ffffff;
  --tn-soft: #f7faff;
}

.gradio-container {
  max-width: 1520px !important;
  margin: auto;
  font-family: Inter, "Google Sans", ui-sans-serif, system-ui, -apple-system, Segoe UI, sans-serif;
  background: #ffffff;
}

.tn-top {
  border: 1px solid var(--tn-line);
  border-radius: 8px;
  background: linear-gradient(135deg, rgba(255,255,255,.96), rgba(245,249,255,.9));
  box-shadow: 0 18px 50px rgba(66, 133, 244, .10);
  padding: 18px 20px;
  margin-bottom: 14px;
}

.tn-brand {
  display: flex;
  gap: 14px;
  align-items: center;
}

.tn-logo-img {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  object-fit: cover;
  border: 2px solid var(--tn-blue);
  box-shadow: 0 4px 12px rgba(66, 133, 244, 0.2);
  transition: transform 0.3s ease;
}
.tn-logo-img:hover {
  transform: scale(1.05);
}

.tn-mark {
  width: 46px;
  height: 46px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  color: #fff;
  background:
    linear-gradient(135deg, var(--tn-blue), #6aa5ff 45%, var(--tn-green));
  box-shadow: 0 10px 24px rgba(66, 133, 244, .25);
  font-weight: 800;
  letter-spacing: 0;
}

.tn-brand h1 {
  margin: 0;
  color: #0b2f78;
  font-size: 30px;
  line-height: 1.05;
  letter-spacing: 0;
}

.tn-brand p {
  margin: 4px 0 0;
  color: var(--tn-muted);
  font-size: 13px;
}

.tn-status-row {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
  margin-top: 16px;
}

.tn-chip {
  border: 1px solid #dbeafe;
  color: #174ea6;
  background: #f5f9ff;
  border-radius: 8px;
  padding: 7px 10px;
  font-size: 12px;
  font-weight: 700;
}

.tn-shell {
  display: grid;
  grid-template-columns: 192px minmax(0, 1fr) 360px;
  gap: 14px;
  align-items: start;
}

.tn-nav,
.tn-panel,
.tn-card,
.tn-side {
  border: 1px solid var(--tn-line);
  border-radius: 8px;
  background: rgba(255,255,255,.86);
  box-shadow: 0 16px 42px rgba(15, 23, 42, .07);
  backdrop-filter: blur(12px);
}

.tn-nav {
  padding: 10px;
  position: sticky;
  top: 12px;
}

.tn-nav-item {
  display: flex;
  align-items: center;
  gap: 9px;
  color: #344054;
  padding: 10px 9px;
  border-radius: 8px;
  font-size: 13px;
  font-weight: 650;
  margin-bottom: 4px;
}

.tn-nav-item.active {
  color: #0b57d0;
  background: #eaf2ff;
}

.tn-dot {
  width: 10px;
  height: 10px;
  border-radius: 99px;
  background: currentColor;
}

.tn-main {
  display: grid;
  gap: 14px;
  min-width: 0;
}

.tn-command {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  padding: 12px 14px;
}

.tn-command h2 {
  margin: 0;
  color: #0b2f78;
  font-size: 22px;
  letter-spacing: 0;
}

.tn-command small {
  color: var(--tn-muted);
  font-size: 12px;
}

.tn-search {
  border: 1px solid #cfe0ff;
  border-radius: 8px;
  background: #fff;
  color: #536579;
  min-width: 280px;
  padding: 10px 12px;
  font-size: 13px;
  box-shadow: inset 0 0 0 1px rgba(66,133,244,.04);
}

.tn-grid-kpis {
  display: grid;
  grid-template-columns: repeat(6, minmax(120px, 1fr));
  gap: 10px;
}

.tn-kpi {
  padding: 13px;
  min-height: 96px;
}

.tn-kpi label,
.tn-mini-label {
  display: block;
  color: var(--tn-muted);
  font-size: 11px;
  font-weight: 800;
  text-transform: uppercase;
  letter-spacing: .02em;
}

.tn-kpi strong {
  display: block;
  color: var(--tn-ink);
  font-size: 28px;
  line-height: 1;
  margin-top: 10px;
}

.tn-kpi span {
  color: var(--tn-muted);
  font-size: 12px;
}

.tn-map-wrap {
  overflow: hidden;
}

.tn-map-head {
  padding: 12px 14px 0;
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: var(--tn-muted);
  font-size: 12px;
}

.tn-map {
  height: 430px;
  background:
    linear-gradient(90deg, rgba(255,255,255,.1), rgba(210,232,255,.78)),
    radial-gradient(circle at 78% 35%, rgba(66,133,244,.20), transparent 38%),
    #f8fbff;
}

.tn-map svg {
  display: block;
  width: 100%;
  height: 100%;
}

.tn-side {
  padding: 12px;
  position: sticky;
  top: 12px;
}

.tn-side h3,
.tn-section-title {
  margin: 0 0 10px;
  color: var(--tn-ink);
  font-size: 16px;
  letter-spacing: 0;
}

.tn-agent {
  display: grid;
  grid-template-columns: 38px 1fr auto;
  gap: 10px;
  align-items: start;
  border-top: 1px solid #eef2f7;
  padding: 12px 0;
}

.tn-agent:first-of-type {
  border-top: 0;
}

.tn-agent-icon {
  width: 38px;
  height: 38px;
  border-radius: 8px;
  color: #fff;
  display: grid;
  place-items: center;
  font-weight: 900;
}

.tn-agent b {
  display: block;
  color: var(--tn-ink);
  font-size: 13px;
  margin-bottom: 4px;
}

.tn-agent p {
  margin: 0;
  color: var(--tn-muted);
  font-size: 12px;
  line-height: 1.35;
}

.tn-confidence {
  text-align: right;
  color: #0f9d58;
  font-size: 12px;
  font-weight: 800;
}

.tn-bottom-grid {
  display: grid;
  grid-template-columns: 1.1fr 1fr 1fr;
  gap: 12px;
}

.tn-list-row {
  display: grid;
  grid-template-columns: 1fr auto;
  gap: 12px;
  border-top: 1px solid #edf2f7;
  padding: 10px 0;
  color: var(--tn-ink);
  font-size: 13px;
}

.tn-list-row:first-child {
  border-top: 0;
}

.tn-list-row small {
  display: block;
  color: var(--tn-muted);
  margin-top: 2px;
}

.tn-bars {
  display: grid;
  gap: 8px;
}

.tn-bar {
  display: grid;
  grid-template-columns: 110px 1fr 36px;
  gap: 9px;
  align-items: center;
  font-size: 12px;
  color: var(--tn-muted);
}

.tn-track {
  height: 7px;
  border-radius: 99px;
  background: #edf2f7;
  overflow: hidden;
}

.tn-fill {
  height: 100%;
  border-radius: 99px;
  background: linear-gradient(90deg, var(--tn-green), var(--tn-yellow), var(--tn-red));
}

.tn-alert {
  border-left: 4px solid var(--tn-blue);
  background: #f5f9ff;
  padding: 10px 12px;
  border-radius: 8px;
  color: #174ea6;
  font-size: 13px;
}

.tn-arch-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 12px;
}

.tn-doc-card {
  border: 1px solid var(--tn-line);
  border-radius: 8px;
  background: #fff;
  padding: 14px;
}

.tn-doc-card h3 {
  margin: 0 0 8px;
  color: #0b2f78;
}

button,
textarea,
input,
select {
  border-radius: 8px !important;
}

@media (max-width: 1180px) {
  .tn-shell {
    grid-template-columns: 1fr;
  }
  .tn-nav,
  .tn-side {
    position: static;
  }
  .tn-nav {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  .tn-grid-kpis {
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }
  .tn-bottom-grid,
  .tn-arch-grid {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 720px) {
  .tn-top {
    padding: 14px;
  }
  .tn-brand h1 {
    font-size: 24px;
  }
  .tn-command {
    display: grid;
  }
  .tn-search {
    min-width: 0;
  }
  .tn-nav {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .tn-grid-kpis {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .tn-map {
    height: 360px;
  }
  .tn-bar {
    grid-template-columns: 92px 1fr 32px;
  }
}

/* Dark Mode support */
.dark {
  --tn-blue: #60a5fa;
  --tn-green: #4ade80;
  --tn-yellow: #facc15;
  --tn-red: #f87171;
  --tn-ink: #f8fafc;
  --tn-muted: #94a3b8;
  --tn-line: #334155;
  --tn-bg: #0f172a;
  --tn-soft: #1e293b;
}

.dark .gradio-container {
  background: #0f172a !important;
}

.dark .tn-top {
  border-color: #1e293b;
  background: linear-gradient(135deg, #1e293b, #0f172a);
  box-shadow: 0 18px 50px rgba(0, 0, 0, .4);
}

.dark .tn-brand h1 {
  color: #60a5fa;
}

.dark .tn-brand p {
  color: #94a3b8;
}

.dark .tn-chip {
  border-color: #1e3a8a;
  color: #93c5fd;
  background: #172554;
}

.dark .tn-nav,
.dark .tn-panel,
.dark .tn-card,
.dark .tn-side {
  border-color: #334155;
  background: rgba(30, 41, 59, 0.9);
  box-shadow: 0 16px 42px rgba(0, 0, 0, .4);
}

.dark .tn-nav-item {
  color: #cbd5e1;
}

.dark .tn-nav-item.active {
  color: #3b82f6;
  background: #1e3a8a;
}

.dark .tn-command h2 {
  color: #60a5fa;
}

.dark .tn-command small {
  color: #94a3b8;
}

.dark .tn-search {
  border-color: #334155;
  background: #0f172a;
  color: #cbd5e1;
}

.dark .tn-agent {
  border-top-color: #334155;
}

.dark .tn-list-row {
  border-top-color: #334155;
  color: #cbd5e1;
}

.dark .tn-track {
  background: #334155;
}

.dark .tn-alert {
  background: #172554;
  color: #93c5fd;
  border-left-color: #3b82f6;
}

.dark .tn-doc-card {
  background: #1e293b;
  border-color: #334155;
}

.dark .tn-doc-card h3 {
  color: #60a5fa;
}

.dark .tn-doc-card p,
.dark .tn-doc-card li,
.dark .tn-doc-card b {
  color: #cbd5e1;
}

.dark .tn-doc-card pre {
  background: #0f172a;
  color: #38bdf8;
  border: 1px solid #334155;
}

/* Responsive SVG Map Dark Mode overrides */
.dark .tn-map {
  background: linear-gradient(90deg, rgba(15,23,42,.1), rgba(15,23,42,.78)),
              radial-gradient(circle at 78% 35%, rgba(96,165,250,.15), transparent 38%),
              #0f172a !important;
}

.dark .tn-map svg > rect:first-of-type,
.dark .tn-map svg rect[fill="#f8fbff"] {
  fill: #0f172a !important;
}

.dark #sea stop:first-child {
  stop-color: #1e293b !important;
}

.dark #sea stop:last-child {
  stop-color: #0f172a !important;
}

.dark .tn-map svg path[fill="#f7fff9"] {
  fill: #1e293b !important;
  stroke: #334155 !important;
}

.dark .tn-map svg g[fill="#334155"],
.dark .tn-map svg g[fill="#334155"] text {
  fill: #cbd5e1 !important;
}

.dark .tn-map svg g rect[fill*="255,255,255"],
.dark .tn-map svg g rect[fill^="rgba(255,255,255"] {
  fill: rgba(30, 41, 59, 0.95) !important;
  stroke: #334155 !important;
}

.dark .tn-map svg g text[fill="#172033"] {
  fill: #f8fafc !important;
}

.dark .tn-map svg g text[fill="#536579"] {
  fill: #94a3b8 !important;
}

.dark .tn-map svg g text[fill="#5f6f85"] {
  fill: #cbd5e1 !important;
}

.dark .tn-map svg g circle[fill="#fff"],
.dark .tn-map svg g circle[fill="#ffffff"] {
  fill: #1e293b !important;
}

/* Premium Data Visualizations */
.tn-svg-chart {
  display: block;
  width: 100%;
  height: 100%;
  overflow: visible;
}
.tn-chart-grid {
  stroke: var(--tn-line);
  stroke-width: 1;
  stroke-dasharray: 4 4;
}
.tn-chart-axis {
  stroke: var(--tn-line);
  stroke-width: 1.5;
}
.tn-chart-line {
  stroke: var(--tn-blue);
  stroke-width: 3.5;
  fill: none;
  stroke-linecap: round;
}
.tn-chart-area {
  fill: url(#chartAreaGradient);
  opacity: 0.15;
}
.tn-chart-point {
  fill: var(--tn-bg);
  stroke: var(--tn-blue);
  stroke-width: 3;
  transition: all 0.2s ease-in-out;
}
.tn-chart-point:hover {
  r: 6;
  stroke-width: 4.5;
  cursor: pointer;
}
.tn-chart-point-peak {
  fill: var(--tn-bg);
  stroke: var(--tn-red);
  stroke-width: 3.5;
}
.tn-chart-text {
  fill: var(--tn-ink);
  font-family: Inter, "Google Sans", sans-serif;
  font-size: 11px;
}
.tn-chart-muted-text {
  fill: var(--tn-muted);
  font-family: Inter, "Google Sans", sans-serif;
  font-size: 10px;
}
.tn-chart-legend-text {
  fill: var(--tn-ink);
  font-family: Inter, "Google Sans", sans-serif;
  font-size: 11px;
}
/* Donut Chart styling */
.tn-donut-sector {
  transition: stroke-width 0.2s ease;
  cursor: pointer;
}
.tn-donut-sector:hover {
  stroke-width: 22px;
}
/* Horizontal bar chart styling */
.tn-hbar-track {
  fill: var(--tn-soft);
}
.tn-hbar-fill {
  transition: width 0.6s ease;
}

/* Ensure readability of headers, text and list elements in custom containers in dark mode */
.dark .tn-card h3,
.dark .tn-panel h3,
.dark .tn-side h3,
.dark .tn-section-title,
.dark .tn-doc-card h3 {
  color: #60a5fa !important;
}

.dark .tn-card p,
.dark .tn-panel p,
.dark .tn-side p,
.dark .tn-doc-card p,
.dark .tn-agent p {
  color: #cbd5e1 !important;
}

.dark .tn-card label,
.dark .tn-kpi label,
.dark .tn-mini-label {
  color: #94a3b8 !important;
}

.dark .tn-card strong,
.dark .tn-kpi strong {
  color: #f8fafc !important;
}

.dark .tn-card span,
.dark .tn-kpi span,
.dark .tn-top span,
.dark .tn-agent b,
.dark .tn-list-row {
  color: #f8fafc !important;
}

.dark .tn-list-row small,
.dark .tn-command small,
.dark .tn-bar small {
  color: #cbd5e1 !important;
}

.dark .tn-top h1,
.dark .tn-brand h1 {
  color: #60a5fa !important;
}

.dark .tn-top p,
.dark .tn-brand p {
  color: #cbd5e1 !important;
}

.dark .tn-command h2 {
  color: #60a5fa !important;
}

.dark .tn-doc-card li,
.dark .tn-doc-card b,
.dark .tn-doc-card ul {
  color: #cbd5e1 !important;
}
"""


import os

def _load_base64_logo() -> str:
    try:
        possible_paths = [
            os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "base64_logo.txt"),
            r"c:\Users\acer\OneDrive\문서\New project\base64_logo.txt"
        ]
        for path in possible_paths:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    return f.read().strip()
    except Exception:
        pass
    return ""

BASE64_STRING = _load_base64_logo()


def hero_html(secret_message: str = "Deterministic traffic AI simulation mode") -> str:
    return f"""
    <div class="tn-top">
      <div class="tn-brand">
        <img src="data:image/png;base64,{BASE64_STRING}" class="tn-logo-img" alt="TN Traffic AI Logo" />
        <div>
          <h1>TN Traffic AI</h1>
          <p>Tamil Nadu Smart Mobility Mission 2035 - AI Traffic Intelligence and Congestion Management Platform</p>
        </div>
      </div>
      <div class="tn-status-row">
        <span class="tn-chip">Live command center</span>
        <span class="tn-chip">Gemini-ready multi-agent reasoning</span>
        <span class="tn-chip">Google Maps layer model</span>
        <span class="tn-chip">Executive dashboards</span>
        <span class="tn-chip">{secret_message}</span>
      </div>
    </div>
    """
