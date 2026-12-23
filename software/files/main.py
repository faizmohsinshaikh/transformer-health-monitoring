"""
ESP32 serial reader for the Transformer Health Monitoring project.

Expected firmware messages:
  Temperature: 31.25 C | Condition: NORMAL
  FAULT: DS18B20 reading unavailable.

Run:
  python main.py --port COM3
  python main.py --port /dev/ttyUSB0
  python main.py --demo
"""

from __future__ import annotations

import argparse
import re
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from data_logger import append_record, make_record

DEFAULT_CSV = Path("transformer_readings.csv")
DEMO_CSV = Path("demo_readings.csv")  # kept apart so demo data never pollutes real logs

TEMPERATURE_PATTERN = re.compile(
    r"Temperature:\s*([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*C\s*\|\s*Condition:\s*(NORMAL|WARNING|CRITICAL)\b",
    re.IGNORECASE,
)
FAULT_MARKERS = (
    "FAULT: DS18B20 reading unavailable",
    "SENSOR_FAULT",
)


def parse_esp32_message(message: str, timestamp: Optional[str] = None) -> Optional[dict]:
    """Convert one ESP32 serial line into a normalized record, or return None.

    Raises ValueError if the line looks like a reading but the value is invalid
    (for example out of the DS18B20 range).
    """
    line = str(message).strip()
    if not line:
        return None

    match = TEMPERATURE_PATTERN.search(line)
    if match:
        return make_record(float(match.group(1)), match.group(2).upper(),
                           raw_message=line, timestamp=timestamp)

    lowered = line.lower()
    if any(marker.lower() in lowered for marker in FAULT_MARKERS):
        return make_record(None, "SENSOR_FAULT", raw_message=line, timestamp=timestamp)

    # Ignore banners, threshold descriptions, retry notices and other serial text.
    return None


def run_serial(port: str, baud: int, output: Path) -> None:
    """Read ESP32 lines and append recognized readings to CSV."""
    try:
        import serial
        from serial import SerialException
    except ImportError as exc:
        raise RuntimeError("pyserial is not installed. Run: pip install pyserial") from exc

    try:
        with serial.Serial(port=port, baudrate=baud, timeout=1) as connection:
            # ESP32 boards often reset when the port opens; wait, then drop boot noise.
            time.sleep(2)
            connection.reset_input_buffer()
            print(f"Connected to {port} at {baud} baud. Logging to {output}")
            while True:
                raw = connection.readline()
                if not raw:
                    continue

                line = raw.decode("utf-8", errors="replace").strip()
                try:
                    record = parse_esp32_message(line)
                except ValueError as exc:
                    # Corrupted/out-of-range line: skip it, keep logging.
                    print(f"Skipped invalid line {line!r}: {exc}", file=sys.stderr)
                    continue
                if record is None:
                    continue

                try:
                    append_record(record, output)
                except OSError as exc:
                    # e.g. file open in Excel on Windows; do not stop the logger.
                    print(f"Could not write to {output}: {exc}", file=sys.stderr)
                    continue

                temperature = record["temperature_c"]
                temperature_text = "N/A" if temperature == "" else f"{temperature:.2f} C"
                print(f'{record["timestamp"]} | {temperature_text} | {record["condition"]}')
    except SerialException as exc:
        raise RuntimeError(f"Serial connection failed on {port}: {exc}") from exc


def run_demo(output: Path) -> None:
    """Write sample records (2 s apart) to test the pipeline without hardware."""
    samples = [
        "Temperature: 32.50 C | Condition: NORMAL",
        "Temperature: 62.10 C | Condition: WARNING",
        "Temperature: 76.30 C | Condition: CRITICAL",
        "FAULT: DS18B20 reading unavailable.",
        "Temperature: 55.00 C | Condition: NORMAL",
    ]
    start = datetime.now(timezone.utc).astimezone() - timedelta(seconds=2 * len(samples))
    for index, sample in enumerate(samples):
        stamp = (start + timedelta(seconds=2 * index)).isoformat(timespec="seconds")
        record = parse_esp32_message(sample, timestamp=stamp)
        if record is not None:
            append_record(record, output)
            print(f'DEMO | {record["condition"]} | {record["temperature_c"]}')
    print(f"Demo records saved to {output}")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="ESP32 transformer temperature serial logger")
    parser.add_argument("--port", help="ESP32 serial port, e.g. COM3 or /dev/ttyUSB0")
    parser.add_argument("--baud", type=int, default=115200, help="Serial baud rate (default: 115200)")
    parser.add_argument("--output", type=Path, default=None,
                        help=f"CSV output path (default: {DEFAULT_CSV}, or {DEMO_CSV} with --demo)")
    parser.add_argument("--demo", action="store_true",
                        help="Write sample records without connecting to an ESP32")
    return parser


def main() -> int:
    args = build_parser().parse_args()

    if args.baud <= 0:
        print("Error: baud rate must be positive.", file=sys.stderr)
        return 2

    if args.demo:
        run_demo(args.output or DEMO_CSV)
        return 0

    if not args.port:
        print("Error: specify --port or use --demo.", file=sys.stderr)
        return 2

    try:
        run_serial(args.port, args.baud, args.output or DEFAULT_CSV)
    except KeyboardInterrupt:
        print("\nStopped by user.")
        return 0
    except RuntimeError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
