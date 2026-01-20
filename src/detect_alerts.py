from __future__ import annotations

import os
from datetime import datetime, timezone
import psycopg2

DB_HOST = os.getenv("DB_HOST", "127.0.0.1")
DB_PORT = int(os.getenv("DB_PORT", "5433"))
DB_NAME = os.getenv("DB_NAME", "etldb")
DB_USER = os.getenv("DB_USER", "etl")
DB_PASSWORD = os.getenv("DB_PASSWORD", "etlpass")

# Simple rule-based thresholds (easy to explain in interviews)
TEMP_HIGH = 60.0  # Celsius
VIBRATION_HIGH = 1.5  # arbitrary units
PRESSURE_LOW = 95.0  # kPa
PRESSURE_HIGH = 110.0  # kPa


def main() -> None:
    with psycopg2.connect(
        host=DB_HOST, port=DB_PORT, dbname=DB_NAME, user=DB_USER, password=DB_PASSWORD
    ) as conn:
        with conn.cursor() as cur:
            # Find readings that violate thresholds
            cur.execute(
                """
                SELECT sensor_id, ts, temperature_c, vibration, pressure_kpa
                FROM sensor_readings
                WHERE (temperature_c IS NOT NULL AND temperature_c >= %s)
                   OR (vibration IS NOT NULL AND vibration >= %s)
                   OR (pressure_kpa IS NOT NULL AND (pressure_kpa <= %s OR pressure_kpa >= %s))
                ORDER BY ts ASC;
                """,
                (TEMP_HIGH, VIBRATION_HIGH, PRESSURE_LOW, PRESSURE_HIGH),
            )
            rows = cur.fetchall()

            inserted = 0
            for sensor_id, ts, temp, vib, pres in rows:
                alert_type = None
                severity = "medium"
                value = None

                if temp is not None and temp >= TEMP_HIGH:
                    alert_type = "TEMP_HIGH"
                    severity = "high"
                    value = float(temp)
                elif vib is not None and vib >= VIBRATION_HIGH:
                    alert_type = "VIBRATION_HIGH"
                    severity = "high"
                    value = float(vib)
                elif pres is not None and (
                    pres <= PRESSURE_LOW or pres >= PRESSURE_HIGH
                ):
                    alert_type = "PRESSURE_OUT_OF_RANGE"
                    severity = "medium"
                    value = float(pres)

                if alert_type is None:
                    continue

                # Insert alert (we allow duplicates for now; later we can de-dup by unique constraint if you want)
                cur.execute(
                    """
                    INSERT INTO alerts (sensor_id, ts, alert_type, severity, value, details)
                    VALUES (%s, %s, %s, %s, %s, %s::jsonb);
                    """,
                    (
                        sensor_id,
                        ts,
                        alert_type,
                        severity,
                        value,
                        '{"source":"rule_based","note":"threshold breach"}',
                    ),
                )
                inserted += 1

    print(f"Inserted {inserted} alerts at {datetime.now(timezone.utc).isoformat()}")


if __name__ == "__main__":
    main()
