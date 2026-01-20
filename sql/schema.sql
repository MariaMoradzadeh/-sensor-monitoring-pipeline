CREATE TABLE IF NOT EXISTS sensor_readings (
  id BIGSERIAL PRIMARY KEY,
  sensor_id TEXT NOT NULL,
  ts TIMESTAMPTZ NOT NULL,
  temperature_c DOUBLE PRECISION,
  vibration DOUBLE PRECISION,
  pressure_kpa DOUBLE PRECISION,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  UNIQUE (sensor_id, ts)
);

CREATE TABLE IF NOT EXISTS alerts (
  id BIGSERIAL PRIMARY KEY,
  sensor_id TEXT NOT NULL,
  ts TIMESTAMPTZ NOT NULL,
  alert_type TEXT NOT NULL,
  severity TEXT NOT NULL,
  value DOUBLE PRECISION,
  details JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX IF NOT EXISTS idx_sensor_readings_ts ON sensor_readings (ts);
CREATE INDEX IF NOT EXISTS idx_alerts_ts ON alerts (ts);
