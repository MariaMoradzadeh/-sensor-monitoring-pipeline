[![CI](https://github.com/MariaMoradzadeh/-sensor-monitoring-pipeline/actions/workflows/ci.yml/badge.svg)](https://github.com/MariaMoradzadeh/-sensor-monitoring-pipeline/actions/workflows/ci.yml)

# Sensor Monitoring Pipeline (IoT-style) → PostgreSQL Alerts

Mini project for **Automation + Data Engineering**:
- Generate synthetic time-series sensor readings (temperature / vibration / pressure)
- Load into PostgreSQL with **UPSERT** (idempotent)
- Detect anomalies with simple **threshold rules** and write to an `alerts` table
- Provide SQL analytics to summarize sensors and alert counts

## Quickstart
```bash
docker compose up -d
docker compose exec -T db psql -U etl -d etldb < sql/schema.sql

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

JSON_PATH=$(python src/generate_data.py)
DB_PORT=5433 python src/load_readings.py "$JSON_PATH"
DB_PORT=5433 python src/detect_alerts.py
md
