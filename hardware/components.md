# Components List – Transformer Health Monitoring System

## 1. Overview

This document lists the hardware and software components required to build the educational transformer health monitoring prototype.

The design is based on temperature monitoring, AC current measurement, ESP32 data acquisition and Python-based visualization.

## 2. Hardware Components

| No. | Component | Recommended specification | Quantity | Purpose |
|---:|---|---|---:|---|
| 1 | ESP32 Development Board | ESP32 DevKit; exact board variant to be selected | 1 | Main controller |
| 2 | Temperature Sensor | DS18B20 digital sensor | 1 | Temperature measurement |
| 3 | AC Current Sensor | SCT-013-030, 30 A / 1 V voltage-output example | 1 | AC current measurement |
| 4 | Pull-up Resistor | 4.7 kΩ | 1 | DS18B20 data-line pull-up |
| 5 | Signal Conditioning Components | Selected according to the ADC and sensor design | 1 set | Current-signal interfacing |
| 6 | Breadboard | Standard prototyping breadboard | 1 | Circuit assembly |
| 7 | Jumper Wires | Male-to-male and other required types | 1 set | Connections |
| 8 | USB Cable | Compatible with selected ESP32 board | 1 | Programming and communication |
| 9 | Computer | Windows, Linux or macOS | 1 | Firmware development and dashboard |
| 10 | Isolated AC Test Setup | Enclosed, low-voltage and suitably protected | 1 | Current-sensor demonstration |

## 3. Optional Components

| No. | Component | Purpose |
|---:|---|---|
| 1 | 0.96-inch I²C OLED Display | Local measurement display |
| 2 | Isolated Voltage Measurement Module | Optional voltage measurement |
| 3 | Buzzer or Indicator LED | Local prototype alert indication |
| 4 | Enclosure | Mechanical protection for the prototype |
| 5 | Reference Thermometer | Temperature validation |
| 6 | Reference Current Meter | Current sensor calibration |
| 7 | External Power Supply | Powering the prototype where appropriate |

## 4. Software Components

| No. | Software or library | Purpose |
|---:|---|---|
| 1 | Arduino IDE | Firmware development |
| 2 | ESP32 Arduino Core | ESP32 board support |
| 3 | Python 3 | Data processing |
| 4 | PySerial | USB serial communication |
| 5 | Pandas | Data management |
| 6 | Matplotlib | Trend visualization |
| 7 | Streamlit | Monitoring dashboard |
| 8 | Visual Studio Code | Source-code editing |
| 9 | GitHub Desktop | Repository management |

## 5. Component Selection Notes

### ESP32 Development Board

Select a genuine or well-documented ESP32 development board. Confirm the USB interface, GPIO mapping, ADC capability and supported operating voltage before preparing the circuit.

### DS18B20

The DS18B20 is a digital temperature sensor using the OneWire protocol. A suitable pull-up resistor is required for normal bus operation.

### SCT-013

The selected SCT-013-030 example is a 30 A / 1 V voltage-output model. Other SCT-013 models may have current outputs and different electrical requirements. Verify the exact model before designing its conditioning circuit.

### Signal Conditioning Circuit

The ESP32 ADC requires an input signal within its permitted range. Design the current-sensing interface for the sensor output, ADC characteristics, biasing and protection requirements.

### Isolated Test Setup

Use an enclosed, isolated low-voltage AC test setup. The test equipment and wiring must be suitable for the demonstration and supervised by a competent person.

## 6. Measurement and Test Equipment

Recommended equipment for validation:

- Reference digital thermometer.
- Suitable AC current meter.
- Digital multimeter for low-voltage checks.
- USB cable and computer.
- Appropriate isolated AC demonstration source and test load.

## 7. Procurement Checklist

- [ ] ESP32 board
- [ ] DS18B20 sensor
- [ ] SCT-013 sensor with verified model specification
- [ ] 4.7 kΩ resistor
- [ ] Current-sensor conditioning components
- [ ] Breadboard and jumper wires
- [ ] USB cable
- [ ] Isolated low-voltage AC test arrangement
- [ ] Reference measurement instruments
- [ ] Optional display and enclosure

## 8. Safety and Design Limitations

This bill of materials is intended for an educational prototype. It does not represent the components required for a certified transformer monitoring or protection installation.

Industrial deployment would require appropriately rated sensors and transmitters, isolation, electrical enclosures, EMC considerations, calibration, environmental qualification and engineering approval.