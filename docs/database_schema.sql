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
  description TEXT,
  timestamp TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX traffic_reports_district_status_idx
  ON traffic_reports (district, status, timestamp DESC);

CREATE TABLE accident_records (
  accident_id TEXT PRIMARY KEY,
  district TEXT NOT NULL,
  road TEXT NOT NULL,
  junction TEXT,
  fatalities INT DEFAULT 0,
  injuries INT DEFAULT 0,
  weather TEXT,
  lat DOUBLE PRECISION,
  lng DOUBLE PRECISION,
  event_time TIMESTAMPTZ NOT NULL
);

CREATE TABLE congestion_predictions (
  prediction_id TEXT PRIMARY KEY,
  district TEXT NOT NULL,
  road TEXT NOT NULL,
  horizon TEXT NOT NULL,
  risk_score INT NOT NULL,
  probability NUMERIC(4,3),
  predicted_congestion_index INT,
  explanation JSONB,
  recommendations JSONB,
  forecast_time TIMESTAMPTZ NOT NULL
);

CREATE TABLE signal_plans (
  plan_id TEXT PRIMARY KEY,
  district TEXT NOT NULL,
  junction TEXT NOT NULL,
  corridor TEXT NOT NULL,
  current_cycle_sec INT,
  recommended_cycle_sec INT,
  green_wave_offset_sec INT,
  expected_delay_reduction_pct INT,
  approval_status TEXT DEFAULT 'pending_review',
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
  time_saved_min NUMERIC(5,2),
  status TEXT NOT NULL,
  created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE enforcement_detections (
  detection_id TEXT PRIMARY KEY,
  district TEXT NOT NULL,
  road TEXT NOT NULL,
  type TEXT NOT NULL,
  count INT DEFAULT 0,
  confidence NUMERIC(4,3),
  window_start TIMESTAMPTZ NOT NULL,
  window_end TIMESTAMPTZ NOT NULL
);

CREATE TABLE agent_recommendations (
  recommendation_id TEXT PRIMARY KEY,
  agent_name TEXT NOT NULL,
  district TEXT,
  severity TEXT NOT NULL,
  confidence NUMERIC(4,3),
  recommendation TEXT NOT NULL,
  explainability JSONB,
  requires_human_approval BOOLEAN DEFAULT false,
  created_at TIMESTAMPTZ DEFAULT now(),
  expires_at TIMESTAMPTZ
);
