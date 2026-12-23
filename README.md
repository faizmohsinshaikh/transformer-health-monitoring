# IoT-Based Transformer Health Monitoring System

An ESP32-based educational prototype for monitoring selected transformer operating parameters using temperature and AC current sensors, Python data acquisition, CSV logging and a Streamlit dashboard.

## 1. Project Overview

Transformers are important assets in electrical power distribution and industrial facilities. Monitoring operating parameters can help engineers identify abnormal operating conditions and support maintenance decisions.

This project demonstrates a low-cost monitoring prototype using an ESP32 microcontroller, DS18B20 temperature sensor and SCT-013 AC current sensor. Sensor readings are processed and transmitted to a computer, where Python handles data acquisition, logging and visualization.

The project is intended for electrical engineering learning, embedded-system development and portfolio demonstration.

## 2. Objectives

- Monitor temperature using a DS18B20 sensor.
- Measure AC load current using an SCT-013 sensor and suitable signal conditioning.
- Calculate RMS current from sampled AC measurements.
- Transmit readings from ESP32 to a computer through USB serial communication.
- Store timestamped measurements in CSV format.
- Develop a Streamlit dashboard for monitoring and visualization.
- Display normal, warning, critical and sensor-error states.
- Document engineering calculations, hardware connections and test results.

## 3. System Architecture

The prototype consists of six main layers:

1. **Hardware:** Temperature sensor, current sensor and signal-conditioning circuit.
2. **Embedded firmware:** ESP32 sensor acquisition and data processing.
3. **Communication:** USB serial data transfer.
4. **Python application:** Data reception, validation and threshold comparison.
5. **Storage:** CSV measurement and event records.
6. **Presentation:** Streamlit dashboard and trend charts.

### Data Flow

Sensors → ESP32 → USB Serial → Python Application → CSV Storage → Streamlit Dashboard

## 4. Hardware Components

| Component                          | Purpose                              |
| ---------------------------------- | ------------------------------------ |
| ESP32 Development Board            | Main microcontroller                 |
| DS18B20 Temperature Sensor         | Temperature measurement              |
| SCT-013-030 (30 A / 1 V example)   | AC current measurement               |
| &#x20;                             | Safe ADC signal interfacing          |
| 4.7 kΩ Pull-up Resistor            | DS18B20 data-line pull-up            |
| Breadboard and Jumper Wires        | Prototype connections                |
| USB Cable                          | Programming and serial communication |
| Isolated Low-Voltage AC Test Setup | Current-sensing demonstration        |

Refer to `components.md` for further details.

## 5. Software Requirements

- Arduino IDE
- ESP32 Arduino Core
- Python 3
- Visual Studio Code (recommended)
- PySerial
- Pandas
- Matplotlib
- Streamlit
- GitHub Desktop (optional)

## 6. Repository Structure

```text
transformer-health-monitoring/
│
├── README.md
├── requirements.txt
│
├── hardware/
│   ├── circuit_diagram.png
│   ├── components.md
│   └── wiring_notes.md
│
├── firmware/
│   └── esp32_transformer_monitor.ino
│
├── software/
│   ├── main.py
│   ├── dashboard.py
│   └── data_logger.py
│
├── data/
│   ├── sample_data.csv
│   └── README.md
│
├── calculations/
│   └── transformer_calculations.xlsx
│
├── reports/
│   └── transformer_health_monitoring_report.pdf
│
├── test_results/
│   └── validation_report.md
│
├── screenshots/
│   └── dashboard_preview.png
│
└── docs/
    └── project_architecture.png
```

## 7. Installation

### Step 1: Clone the repository

```bash
git clone https://github.com/faizmohsinshaikh/transformer-health-monitoring.git
cd transformer-health-monitoring
```

### Step 2: Create a Python virtual environment

Windows:

```bash
python -m venv .venv
.venv\Scripts\activate
```

### Step 3: Install Python dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### Step 4: Install ESP32 support

Install Arduino IDE and the ESP32 board package using Espressif's official Arduino-ESP32 installation instructions:

[https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html](https://docs.espressif.com/projects/arduino-esp32/en/latest/installing.html)

### Step 5: Upload firmware

1. Open the `.ino` file in Arduino IDE.
2. Select the correct ESP32 board.
3. Select the appropriate serial port.
4. Verify the selected GPIO pins and sensor configuration.
5. Upload the firmware.
6. Open Serial Monitor and check the transmitted data.

## 8. Measurement Parameters

| Parameter           | Sensor or method                             | Unit      |
| ------------------- | -------------------------------------------- | --------- |
| Temperature         | DS18B20                                      | °C        |
| AC Current          | SCT-013 and signal conditioning              | A RMS     |
| Voltage             | Optional isolated voltage-measurement module | V RMS     |
| Apparent Power      | Calculated from voltage and current          | VA or kVA |
| Transformer Loading | Calculated against rated capacity            | %         |

A current measurement alone does not determine real power or power factor.

## 9. Engineering Calculations

### Three-phase rated current

[
I\_{rated}=\frac{S\_{rated}}{\sqrt{3}V_L}
]

### Three-phase apparent power

[
S=\sqrt{3}V_LI_L
]

### Transformer loading

[
Loading(%)=\frac{S\_{measured}}{S\_{rated}}\times100
]

### Three-phase real power

[
P=\sqrt{3}V_LI_LPF
]

### RMS current

[
I\_{RMS}=\sqrt{\frac{1}{N}\sum\_{n=1}^{N}i_n^2}
]

All three-phase calculations assume appropriate RMS measurements and balanced loading unless otherwise stated. For unbalanced systems, calculate each phase separately and use a suitable total-power method.

## 10. Monitoring Logic

The application uses configurable demonstration thresholds to classify readings:

- NORMAL: Measurement is within the configured demonstration range.
- WARNING: A measurement reaches the warning threshold.
- CRITICAL: A measurement reaches the critical threshold.
- SENSOR ERROR: Measurement is missing, invalid or disconnected.

These are software monitoring states, not transformer protection settings.

## 11. Testing and Validation

The project should be tested for:

- Temperature sensor accuracy against a reference thermometer.
- Current measurement accuracy against a suitable reference meter.
- Serial communication reliability.
- Correct CSV logging.
- Dashboard data updates.
- Warning and critical status transitions.
- Sensor disconnection and invalid-data handling.

Record actual measurements and test conditions. Do not replace missing experimental results with fabricated values.

## 12. Limitations

- The prototype does not directly measure transformer winding hot-spot temperature.
- It does not perform dissolved gas analysis.
- It does not implement transformer differential, Buchholz or overcurrent protection.
- It is not a certified SCADA system.
- It does not predict transformer failure.
- Demonstration thresholds are not universal operating limits.
- Field deployment requires appropriately rated industrial instrumentation, isolation, enclosure design, calibration and engineering approval.

## 13. Future Scope

- Wi-Fi or MQTT communication.
- Remote monitoring interface.
- Database-based historical storage.
- Phase-wise current measurement.
- Isolated voltage measurement and power analysis.
- Integration of industrial temperature transmitters.
- Oil temperature and dissolved gas analysis concepts.
- Advanced condition monitoring using validated operational datasets.

## 14. References

1. IEC 60076 – Power Transformers.
2. IEC 60599 – Mineral oil-filled electrical equipment in service: guidance on the interpretation of dissolved and free gases analysis.
3. Espressif Systems – ESP32 Documentation: [https://docs.espressif.com/projects/esp-idf/en/latest/esp32/](https://docs.espressif.com/projects/esp-idf/en/latest/esp32/)
4. Arduino Documentation: [https://docs.arduino.cc/](https://docs.arduino.cc/)
5. Python Documentation: [https://docs.python.org/3/](https://docs.python.org/3/)
6. Streamlit Documentation: [https://docs.streamlit.io/](https://docs.streamlit.io/)

## 15. Project Information

**Project:** IoT-Based Transformer Health Monitoring System
**Domain:** Electrical Engineering, Embedded Systems and Condition Monitoring
**Controller:** ESP32
**Programming:** C/C++ and Python
**Dashboard:** Streamlit
**Data Storage:** CSV

**Developer:** Faiz Mohsin Shaikh

---

*Educational engineering prototype. Not intended for direct connection to live distribution transformers; use as a protection device or for deployment in an industrial electrical installation.*
