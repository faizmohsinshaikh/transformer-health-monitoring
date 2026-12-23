"""
Streamlit dashboard for ESP32 Transformer Health Monitoring.

Run from this folder:
    streamlit run dashboard.py
    streamlit run dashboard.py -- --csv demo_readings.csv

Reads transformer_readings.csv, created by main.py.
Requires: streamlit>=1.50, pandas
"""

from __future__ import annotations

import argparse
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from data_logger import load_records

DEFAULT_CSV = Path("transformer_readings.csv")
COLUMNS = ["timestamp", "temperature_c", "condition", "raw_message"]


def load_dashboard_data(csv_path: str | Path) -> pd.DataFrame:
    """Load and clean CSV data for dashboard display (timestamps in local time)."""
    frame = pd.DataFrame(load_records(csv_path), columns=COLUMNS)
    if frame.empty:
        return frame

    # utc=True avoids "Mixed timezones" errors when the UTC offset changes (DST).
    frame["timestamp"] = pd.to_datetime(frame["timestamp"], errors="coerce", utc=True)
    frame["temperature_c"] = pd.to_numeric(frame["temperature_c"], errors="coerce")
    frame["condition"] = frame["condition"].astype(str).str.upper()
    frame = frame.dropna(subset=["timestamp"])
    frame["timestamp"] = frame["timestamp"].dt.tz_convert(datetime.now().astimezone().tzinfo)
    # Stable sort keeps arrival order for rows with identical timestamps.
    return frame.sort_values("timestamp", kind="stable").reset_index(drop=True)


def render_dashboard(csv_path: str | Path = DEFAULT_CSV) -> None:
    st.set_page_config(page_title="Transformer Health Monitor", page_icon="🌡️", layout="wide")
    st.title("Transformer Health Monitoring")
    st.caption("ESP32 + DS18B20 | Temperature-based condition monitoring prototype")

    if st.button("Refresh data"):
        st.rerun()

    try:
        data = load_dashboard_data(csv_path)
    except (OSError, ValueError, pd.errors.ParserError) as exc:
        st.error(f"Could not read monitoring data: {exc}")
        return

    if data.empty:
        st.info(
            f"No readings found at `{csv_path}`. Start `main.py` with your ESP32, "
            "or run `python main.py --demo` then `streamlit run dashboard.py -- --csv demo_readings.csv`."
        )
        return

    valid_temperatures = data.dropna(subset=["temperature_c"])
    latest = data.iloc[-1]
    latest_condition = str(latest["condition"])
    latest_temp = latest["temperature_c"]

    col1, col2, col3 = st.columns(3)
    with col1:
        if pd.notna(latest_temp):
            st.metric("Latest temperature", f"{latest_temp:.2f} °C")
        else:
            st.metric("Latest temperature", "Unavailable")
    with col2:
        st.metric("Latest condition", latest_condition)
    with col3:
        st.metric("Total logged records", f"{len(data):,}")

    if latest_condition == "CRITICAL":
        st.error("CRITICAL CONDITION — investigate the transformer and verify the sensor.")
    elif latest_condition == "WARNING":
        st.warning("WARNING CONDITION — temperature is above the configured warning threshold.")
    elif latest_condition == "SENSOR_FAULT":
        st.error("SENSOR FAULT — temperature data is not currently reliable.")
    else:
        st.success("NORMAL CONDITION — latest recorded state is within configured limits.")

    st.subheader("Temperature trend")
    if valid_temperatures.empty:
        st.info("No valid temperature measurements are available yet.")
    else:
        chart_data = valid_temperatures.set_index("timestamp")[["temperature_c"]]
        st.line_chart(chart_data, y="temperature_c")
        st.caption(
            "Plots recorded sensor temperature. Warning/critical thresholds are set in the "
            "ESP32 firmware and are not recalculated here."
        )

    st.subheader("Condition history")
    counts = data["condition"].value_counts().rename_axis("condition").reset_index(name="records")
    st.bar_chart(counts.set_index("condition"))

    st.subheader("Recent records")
    display = data.tail(50).copy()
    display["timestamp"] = display["timestamp"].dt.strftime("%Y-%m-%d %H:%M:%S %z")
    st.dataframe(display.iloc[::-1], width="stretch", hide_index=True)

    st.caption(
        "Engineering limitation: a DS18B20 on the transformer tank/enclosure measures surface "
        "temperature, not winding hot-spot or internal oil temperature. "
        "This dashboard is not a protection or trip system."
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument("--csv", default=str(DEFAULT_CSV))
    known_args, _ = parser.parse_known_args()
    render_dashboard(known_args.csv)
