# Validation Report

## Transformer Health Monitoring System Using ESP32 and DS18B20

**Project Type:** Embedded System and IoT-Based Condition Monitoring Prototype
**Controller:** ESP32
**Temperature Sensor:** DS18B20
**Communication:** Serial Communication (USB)
**Software:** Arduino IDE, Python, Streamlit
**Report Status:** Preliminary Validation

---

## 1. Objective

The purpose of this validation report is to document the verification approach, expected system behaviour, test cases, and current validation status of the Transformer Health Monitoring System.

The prototype is designed to monitor the surface temperature of a transformer using a DS18B20 sensor connected to an ESP32. It classifies temperature readings into operating conditions and communicates the results to a computer for monitoring and data logging.

The validation process aims to check:

- Temperature sensor reading and communication.
- ESP32 temperature classification logic.
- Detection of sensor disconnection or invalid readings.
- Serial communication output.
- Data logging and CSV format.
- Dashboard data presentation.
- System reliability and safety limitations.

## 2. System Under Test

The prototype consists of the following components:

| Component       | Purpose                         |
| --------------- | ------------------------------- |
| ESP32           | Main controller                 |
| DS18B20         | Temperature measurement         |
| 4.7 kΩ resistor | Sensor data-line pull-up        |
| Arduino IDE     | Firmware development            |
| Python          | Data processing and logging     |
| CSV file        | Storage of temperature readings |
| Streamlit       | Monitoring dashboard            |

### 2.1 System Operating Parameters

| Parameter                |   Configuration |
| ------------------------ | --------------: |
| Temperature sensor       |         DS18B20 |
| Sensor data pin          |          GPIO 4 |
| ESP32 serial baud rate   |          115200 |
| Sampling interval        |       2 seconds |
| Warning threshold        |            60°C |
| Critical threshold       |            75°C |
| Hysteresis               |             2°C |
| Sensor measurement range | -55°C to +125°C |

**Note:** The warning and critical thresholds are illustrative prototype settings. They must not be treated as universal transformer operating limits. Actual alarm settings require manufacturer data and an appropriate engineering assessment.

## 3. Validation Methodology

The system is intended to be validated in four stages.

### Stage 1: Firmware Validation

Verify the ESP32 firmware structure, sensor initialization, temperature-reading logic, state classification, and fault handling.

### Stage 2: Sensor and Hardware Validation

Verify the physical connection between the ESP32 and the DS18B20, including the pull-up resistor, and confirm stable sensor readings.

### Stage 3: Software and Data Validation

Verify serial data parsing, CSV file creation, timestamp recording, data format, and invalid-reading handling.

### Stage 4: Dashboard Validation

Verify that the dashboard displays the latest temperature, operating condition, temperature history, and logged records correctly.

## 4. Test Cases

The following test cases define the expected behaviour of the system.

| Test ID | Test Description                       | Expected Result                                     |
| ------- | -------------------------------------- | --------------------------------------------------- |
| TC-01   | ESP32 initialization                   | Controller starts successfully                      |
| TC-02   | DS18B20 detection                      | Sensor is detected                                  |
| TC-03   | Normal temperature reading             | Valid temperature is displayed                      |
| TC-04   | Temperature below warning threshold    | NORMAL condition                                    |
| TC-05   | Temperature reaches warning threshold  | WARNING condition                                   |
| TC-06   | Temperature reaches critical threshold | CRITICAL condition                                  |
| TC-07   | Sensor disconnected                    | SENSOR_FAULT condition                              |
| TC-08   | Serial communication                   | Correct message format is transmitted               |
| TC-09   | CSV data logging                       | Valid records are stored                            |
| TC-10   | Invalid sensor reading                 | Invalid value is not treated as a valid temperature |
| TC-11   | Dashboard data loading                 | CSV records are displayed                           |
| TC-12   | Temperature trend display              | Recorded temperature history is plotted             |

## 5. Expected Functional Results

### 5.1 Temperature Classification

The firmware uses the following illustrative classification logic:

| Temperature Condition | Expected Status |
| --------------------- | --------------- |
| Below 60°C            | NORMAL          |
| 60°C to below 75°C    | WARNING         |
| 75°C and above        | CRITICAL        |
| Sensor unavailable    | SENSOR_FAULT    |

The firmware also uses hysteresis to reduce repeated switching around alarm boundaries.

The exact transition behaviour should be verified against the implemented firmware, particularly when the temperature decreases from a warning or critical condition.

### 5.2 Serial Communication Format

The ESP32 is expected to transmit temperature information in the following format:

```text
Temperature: 31.25 C | Condition: NORMAL
Temperature: 62.40 C | Condition: WARNING
Temperature: 76.20 C | Condition: CRITICAL
FAULT: DS18B20 reading unavailable.
```

The Python application should correctly interpret these messages and identify sensor faults.

### 5.3 CSV Data Validation

The sample dataset uses the following columns:

| Column        | Description                    |
| ------------- | ------------------------------ |
| timestamp     | Date and time of the reading   |
| temperature_c | Temperature in degrees Celsius |
| condition     | Operating condition            |
| raw_message   | Original serial message        |

A sensor fault record should have a blank temperature field rather than an invalid numeric value.

## 6. Sample Dataset Validation

The sample file is named:

`sample_transformer_readings.csv`

The dataset contains 12 simulated records.

The sample data includes:

- Normal temperature readings.
- Warning condition.
- Critical condition.
- Sensor fault condition.
- Return to normal operating condition.

### Validation Results

| Validation Item                             | Result |
| ------------------------------------------- | ------ |
| CSV file structure                          | PASS   |
| Required columns present                    | PASS   |
| 12 sample records present                   | PASS   |
| Critical condition included                 | PASS   |
| Sensor fault condition included             | PASS   |
| Blank temperature for sensor fault          | PASS   |
| Sample data clearly identified as simulated | PASS   |

**Important:** These results validate the sample dataset structure and content. They do not demonstrate that the physical ESP32 hardware has successfully generated the same readings.

## 7. Firmware Validation Status

The ESP32 source file is:

`esp32_transformer_monitor.ino`

The following source-level checks have been performed:

| Validation Item                          | Result     |
| ---------------------------------------- | ---------- |
| `setup()` function present               | PASS       |
| `loop()` function present                | PASS       |
| Braces balanced                          | PASS       |
| Sensor-disconnection handling present    | PASS       |
| Temperature classification logic present | PASS       |
| Warning and critical thresholds defined  | PASS       |
| ESP32 target compilation                 | NOT TESTED |
| Physical sensor operation                | NOT TESTED |

The source-level checks do not replace compilation using the ESP32 board package and the required Arduino libraries.

## 8. Python Application Validation Status

The intended Python application consists of three modules:

| File             | Responsibility                                 |
| ---------------- | ---------------------------------------------- |
| `main.py`        | Serial communication and application execution |
| `data_logger.py` | CSV data storage and retrieval                 |
| `dashboard.py`   | Data visualization and monitoring              |

The following tests should be completed once these files are implemented:

| Validation Item           | Expected Result                             | Status  |
| ------------------------- | ------------------------------------------- | ------- |
| Python syntax compilation | No syntax errors                            | PENDING |
| Serial port connection    | ESP32 connection established                | PENDING |
| Serial message parsing    | Correct temperature and condition extracted | PENDING |
| CSV file creation         | File created successfully                   | PENDING |
| CSV record append         | New readings stored correctly               | PENDING |
| Invalid data handling     | Invalid readings rejected or flagged        | PENDING |
| Dashboard execution       | Dashboard launches successfully             | PENDING |
| Dashboard data loading    | CSV data displayed correctly                | PENDING |
| Temperature trend chart   | Historical readings displayed               | PENDING |

These tests must be performed before declaring the complete Python application validated.

## 9. Hardware Validation Procedure

The following procedure should be performed using a low-voltage laboratory prototype.

1. Connect the DS18B20 VDD pin to the ESP32 3.3 V supply.
2. Connect the sensor GND pin to ESP32 GND.
3. Connect the sensor DATA pin to GPIO 4.
4. Install a 4.7 kΩ pull-up resistor between DATA and 3.3 V.
5. Upload the firmware to the ESP32.
6. Open the Arduino Serial Monitor at 115200 baud.
7. Verify that valid temperature readings are displayed.
8. Disconnect the sensor under controlled test conditions and check for a sensor fault message.
9. Reconnect the sensor and verify recovery.
10. Compare the measured temperature with a suitable reference thermometer.

Do not use a live transformer or exposed electrical equipment for beginner-level testing. Perform initial tests using a safe laboratory setup.

## 10. Performance Evaluation

The following parameters should be evaluated during practical testing:

| Parameter                 | Evaluation Method                                           |
| ------------------------- | ----------------------------------------------------------- |
| Measurement accuracy      | Compare with a reference thermometer                        |
| Response time             | Measure time between temperature change and updated reading |
| Communication reliability | Check for missing or malformed serial messages              |
| Data integrity            | Compare received readings with CSV records                  |
| Fault detection           | Disconnect the sensor and verify fault indication           |
| Dashboard refresh         | Check whether new records appear correctly                  |
| Long-duration stability   | Run the prototype continuously and inspect errors           |

Actual performance values should be entered only after measurements have been conducted.

## 11. Known Limitations

The current prototype has the following limitations:

1. **Surface temperature measurement:** The DS18B20 measures the temperature at its installation point. It does not directly measure transformer winding hot-spot or internal oil temperature.

2. **Limited monitoring parameters:** The basic prototype monitors temperature only. It does not independently measure voltage, current, power factor, loading, oil level, or dissolved gases.

3. **Illustrative thresholds:** The alarm thresholds are demonstration values and require engineering review before any practical application.

4. **No protective function:** The system is a monitoring prototype, not a transformer protection relay.

5. **Communication dependency:** USB serial communication requires a suitable connection between the ESP32 and computer.

6. **Environmental limitations:** Sensor placement, enclosure design, moisture, electrical noise, and ambient temperature can influence measurement quality.

7. **No industrial certification:** The prototype has not been demonstrated to meet industrial electrical safety, EMC, environmental, or reliability requirements.

## 12. Final Validation Summary

| System Module                    | Current Validation Status |
| -------------------------------- | ------------------------- |
| Sample CSV dataset               | PASS                      |
| CSV structure and sample records | PASS                      |
| ESP32 source-level checks        | PASS                      |
| ESP32 compilation                | NOT TESTED                |
| Physical sensor testing          | NOT TESTED                |
| Python application               | PENDING                   |
| Serial integration testing       | PENDING                   |
| Dashboard testing                | PENDING                   |
| Complete system integration      | PENDING                   |

### Conclusion

The preliminary validation confirms that the sample CSV dataset has the expected structure and includes the required operating scenarios. The ESP32 firmware has also passed basic source-level structural checks.

However, complete system validation has not yet been established. ESP32 compilation, physical sensor testing, Python application testing, and end-to-end integration remain necessary.

Once these tests are completed and their results are documented, the project can be presented as a validated educational transformer temperature-monitoring prototype.

---

**Document:** `validation_report.md`
**Project:** Transformer Health Monitoring System Using ESP32 and DS18B20
**Validation Classification:** Preliminary / Educational Prototype
**Revision:** 1.0
