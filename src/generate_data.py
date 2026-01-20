from __future__ import annotations

import json
import os
from datetime import datetime, timezone, timedelta
from random import random

OUT_DIR = "data/raw"
os.makedirs(OUT_DIR, exist_ok=True)


def gen_series(sensor_id: str, hours: int = 48) -> list[dict]:
    now = datetime.now(timezone.utc).replace(minute=0, second=0, microsecond=0)
    rows = []
    for i in range(hours):
        ts = now - timedelta(hours=(hours - 1 - i))
        # base signals
        temperature = 20 + (random() - 0.5) * 4
        vibration = 0.2 + random() * 0.3
        pressure = 101 + (random() - 0.5) * 3

        # inject occasional anomaly
        if random() < 0.03:
            vibration = 2.5 + random() * 1.0  # spike
        if random() < 0.02:
            temperature = 80 + random() * 10  # extreme

        rows.append(
            {
                "sensor_id": sensor_id,
                "ts": ts.isoformat(),
                "temperature_c": round(temperature, 2),
                "vibration": round(vibration, 3),
                "pressure_kpa": round(pressure, 2),
            }
        )
    return rows


def main() -> str:
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "sensors": [
            {"sensor_id": "SENSOR_A", "readings": gen_series("SENSOR_A", 72)},
            {"sensor_id": "SENSOR_B", "readings": gen_series("SENSOR_B", 72)},
        ],
    }
    fname = (
        f"sensor_readings_{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}.json"
    )
    path = os.path.join(OUT_DIR, fname)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(path)
    return path


if __name__ == "__main__":
    main()
