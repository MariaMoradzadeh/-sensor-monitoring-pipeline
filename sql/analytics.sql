-- KPI 1) Row count per sensor
SELECT sensor_id, COUNT(*) AS rows
FROM sensor_readings
GROUP BY sensor_id
ORDER BY sensor_id;

-- KPI 2) Time range per sensor
SELECT
  sensor_id,
  MIN(ts) AS first_ts,
  MAX(ts) AS last_ts
FROM sensor_readings
GROUP BY sensor_id
ORDER BY sensor_id;

-- KPI 3) Alerts summary
SELECT alert_type, severity, COUNT(*) AS alert_count
FROM alerts
GROUP BY alert_type, severity
ORDER BY alert_count DESC;

-- KPI 4) Latest alerts (last 10)
SELECT sensor_id, ts, alert_type, severity, value
FROM alerts
ORDER BY ts DESC
LIMIT 10;
