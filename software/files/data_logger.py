"""
CSV data logging utilities for the ESP32 Transformer Health Monitor.

Standard library only, so it runs on a plain PC or Raspberry Pi.
"""

from __future__ import annotations

import csv
import math
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

CSV_FIELDS = ("timestamp", "temperature_c", "condition", "raw_message")
VALID_CONDITIONS = {"NORMAL", "WARNING", "CRITICAL", "SENSOR_FAULT"}
DS18B20_MIN_C = -55.0
DS18B20_MAX_C = 125.0


def make_record(
    temperature_c: Optional[float],
    condition: str,
    raw_message: str = "",
    timestamp: Optional[str] = None,
) -> dict:
    """Validate and normalize one sensor record."""
    normalized_condition = str(condition).strip().upper()
    if normalized_condition not in VALID_CONDITIONS:
        raise ValueError(f"Unsupported condition: {condition!r}")

    if temperature_c is None:
        if normalized_condition != "SENSOR_FAULT":
            raise ValueError("A temperature is required unless condition is SENSOR_FAULT.")
        normalized_temperature: float | str = ""
    else:
        if normalized_condition == "SENSOR_FAULT":
            raise ValueError("A SENSOR_FAULT record must not contain a valid temperature.")
        normalized_temperature = float(temperature_c)
        if not math.isfinite(normalized_temperature):
            raise ValueError("Temperature must be a finite number.")
        if not DS18B20_MIN_C <= normalized_temperature <= DS18B20_MAX_C:
            raise ValueError("Temperature is outside the DS18B20 range (-55 to 125 C).")

    record_timestamp = timestamp or datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")
    # Caller-supplied timestamps must be parseable ISO-8601 strings.
    try:
        datetime.fromisoformat(record_timestamp.replace("Z", "+00:00"))
    except (AttributeError, TypeError, ValueError) as exc:
        raise ValueError("timestamp must be a valid ISO-8601 datetime string.") from exc

    return {
        "timestamp": record_timestamp,
        "temperature_c": normalized_temperature,
        "condition": normalized_condition,
        "raw_message": str(raw_message).strip(),
    }


def append_record(record: dict, csv_path: str | Path = "transformer_readings.csv") -> Path:
    """Append a validated record, writing the CSV header when needed."""
    temperature = record.get("temperature_c")
    validated = make_record(
        None if temperature in (None, "") else temperature,
        record.get("condition", ""),
        record.get("raw_message", ""),
        record.get("timestamp"),
    )

    path = Path(csv_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    write_header = not path.exists() or path.stat().st_size == 0

    with path.open("a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=CSV_FIELDS)
        if write_header:
            writer.writeheader()
        writer.writerow(validated)

    return path


def load_records(csv_path: str | Path = "transformer_readings.csv") -> list[dict]:
    """Read records from CSV; return [] if the file is absent or empty.

    Rows that are malformed (for example a half-written last line while the
    logger is still writing) are skipped instead of crashing the reader.
    A header with missing columns still raises ValueError.
    """
    path = Path(csv_path)
    if not path.exists() or path.stat().st_size == 0:
        return []

    records = []
    with path.open("r", newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        missing = set(CSV_FIELDS) - set(reader.fieldnames or [])
        if missing:
            raise ValueError(f"CSV is missing required columns: {', '.join(sorted(missing))}")

        for row in reader:
            try:
                temperature_text = (row.get("temperature_c") or "").strip()
                temperature = float(temperature_text) if temperature_text else None
                condition = (row.get("condition") or "").strip().upper()
                timestamp = (row.get("timestamp") or "").strip()
                if condition not in VALID_CONDITIONS or not timestamp:
                    continue
                records.append({
                    "timestamp": timestamp,
                    "temperature_c": temperature,
                    "condition": condition,
                    "raw_message": row.get("raw_message") or "",
                })
            except (TypeError, ValueError):
                continue
    return records
