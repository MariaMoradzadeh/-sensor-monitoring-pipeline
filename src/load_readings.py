from __future__ import annotations

import json
import os
import sys
from datetime import datetime
import psycopg2

DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = int(os.getenv("DB_PORT", "5432"))
DB_NAME = os.getenv("DB_NAME", "etldb")
DB_USER = os.getenv("DB_USER", "etl")
DB_PASSWORD = os.getenv("DB_PASSWORD", "etlpass")


def load(json_path: str) -> int:
    with open(json_path, "r", encoding="utf-8") as f:
        payload = json.load(f)

    rows = []
    for s in payload["sensors"]:
        for r in s["readings"]:
            rows.append(
                (
                    r["sensor_id"],
                    r["ts"],
                    r.get("temperature_c"),
                    r.get("vibration"),
                    r.get("pressure_kpa"),
                )
            )

    sql = """
    INSERT INTO sensor_readings (sensor_id, ts, temperature_c, vibration, pressure_kpa)
    VALUES (%s, %s, %s, %s, %s)
    ON CONFLICT (sensor_id, ts) DO UPDATE SET
      temperature_c = EXCLUDED.temperature_c,
      vibration = EXCLUDED.vibration,
      pressure_kpa = EXCLUDED.pressure_kpa;
    """

    with psycopg2.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD
    ) as conn:
        with conn.cursor() as cur:
            cur.executemany(sql, rows)

    return len(rows)


def main():
    if len(sys.argv) < 2:
        print("Usage: python src/load_readings.py <path-to-json>")
        raise SystemExit(2)

    path = sys.argv[1]
    count = load(path)
    print(
        f"Loaded {count} rows from {os.path.basename(path)} at {datetime.utcnow().isoformat()}Z"
    )


if __name__ == "__main__":
    main()
