# Sample Transformer Temperature Readings

## Overview

`sample_transformer_readings.csv` contains simulated example records for the ESP32 Transformer Health Monitoring project. It can be used to test the Python logger and dashboard without connecting physical hardware.

**Important:** These are illustrative values, not measurements from a real transformer.

## CSV columns

| Column | Description |
|---|---|
| `timestamp` | ISO-8601 date and time with UTC offset |
| `temperature_c` | Temperature in degrees Celsius; blank for a sensor fault |
| `condition` | `NORMAL`, `WARNING`, `CRITICAL`, or `SENSOR_FAULT` |
| `raw_message` | Example serial text received from the ESP32 |

## Included scenarios

- Normal temperature readings.
- Temperature increasing into warning and critical ranges.
- A DS18B20 sensor fault.
- Temperature decreasing after the critical event.

The sample classifications use the illustrative firmware thresholds of 60 °C (warning) and 75 °C (critical). These values are **not universal transformer limits**. Set thresholds using the transformer's manufacturer documentation and site engineering requirements.

## Using the sample file

1. Keep this file in the same folder as `dashboard.py`, or note its full path.
2. If the dashboard expects `transformer_readings.csv` by default, either copy this file under that name or configure the dashboard to read this filename.
3. Install the dashboard packages:

   ```bash
   pip install streamlit pandas
   ```

4. Run the dashboard:

   ```bash
   streamlit run dashboard.py
   ```

If `dashboard.py` accepts a CSV path argument, use:

```bash
streamlit run dashboard.py -- --csv sample_transformer_readings.csv
```

## Data logger compatibility

The header is compatible with the project's expected logger format:

```text
timestamp,temperature_c,condition,raw_message
```

Use a separate live log (for example, `transformer_readings.csv`) for actual ESP32 data. Preserve this sample file as a test dataset.

## Engineering limitations

- A DS18B20 mounted on the transformer tank or enclosure measures surface temperature, not internal oil temperature or winding hot-spot temperature.
- Temperature-only monitoring cannot diagnose every transformer fault.
- This sample is not suitable for protection settings, certification, or operational decisions.
- Real deployments require appropriate sensor installation, validated alarm limits, and competent engineering review.
