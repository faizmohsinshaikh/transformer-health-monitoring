# Wiring Notes – Transformer Health Monitoring Prototype

## 1. Purpose

This document describes the intended low-voltage connections for the ESP32-based educational monitoring prototype.

The system uses:

- ESP32 development board
- DS18B20 temperature sensor
- SCT-013 AC current sensor
- Signal-conditioning circuit
- USB-connected computer

The exact wiring must be finalized against the datasheets for the selected ESP32 board, sensor variants and conditioning components.

## 2. DS18B20 Temperature Sensor

The DS18B20 uses a OneWire digital communication interface.

### Typical three-wire connection

| DS18B20 terminal | ESP32 connection |
| --- | --- |
| VDD | 3.3 V |
| GND | GND |
| DATA | Selected OneWire GPIO |

### Pull-up resistor

Connect a 4.7 kΩ resistor between the DATA line and 3.3 V.

### Important notes

- Confirm the sensor lead colours using its manufacturer documentation; do not rely on colour alone.
- Check the selected ESP32 board's GPIO pin mapping.
- Use a waterproof probe only if its construction and cable are suitable for the test environment.
- Detect disconnected or invalid sensor readings in firmware.
- The sensor measures the temperature at its installed sensing point, not the transformer's actual winding hot spot.

## 3. SCT-013 AC Current Sensor

The project uses the SCT-013-030 example, specified as a 30 A / 1 V voltage-output current transformer.

### Measurement principle

The sensor is positioned around one insulated AC conductor. It produces a signal proportional to AC current.

The signal must pass through an appropriate conditioning stage before reaching the ESP32 ADC.

### Signal-conditioning requirements

The conditioning circuit must be designed for the selected sensor and ESP32 board. It may require:

- Correct signal biasing for the ADC input.
- Appropriate input scaling.
- Filtering.
- Input protection.
- A defined reference and return path.
- Verification of ADC input limits.

The 30 A / 1 V output model is a voltage-output version. Do not add a burden resistor intended for a current-output model.

### Important notes

- Verify the exact sensor model and output specification.
- Do not connect the sensor output directly to an ADC without verifying its voltage range.
- Account for the ESP32 ADC characteristics and calibration.
- Calibrate the measured RMS current against an appropriate reference instrument.
- Do not open a live electrical panel to install the sensor.
- Do not place the sensor around both the outgoing and return conductors together, as their magnetic fields may cancel.

## 4. ESP32 Connections

The ESP32 is responsible for sensor acquisition and data transmission.

| Function | Connection |
| --- | --- |
| Temperature data | Selected OneWire GPIO |
| Current signal | Selected ADC-compatible GPIO through conditioning |
| Sensor supply | 3.3 V where appropriate |
| Sensor reference | GND where required by the conditioning design |
| Computer communication | USB |

GPIO selections are project design choices. Confirm ADC-capable pins, boot restrictions, board layout and voltage limits for the exact ESP32 model.

## 5. USB Serial Communication

Connect the ESP32 to the computer through its USB interface.

The firmware should transmit structured readings using a consistent data format.

Example:

```text
timestamp,temperature_c,current_a
2026-12-15 10:00:00,31.5,2.10
2026-12-15 10:00:02,31.7,2.15
```

The Python application should:

1. Open the correct serial port.
2. Use the configured baud rate.
3. Read complete data lines.
4. Validate each field.
5. Handle invalid or incomplete records.
6. Save valid readings to CSV.

## 6. Prototype Grounding and Isolation

- Follow the manufacturer's wiring instructions for the exact sensor and board.
- Keep the USB-connected computer outside any hazardous electrical test area.
- Use suitable galvanic isolation where required by the complete test setup.
- Never assume that USB power or a low-voltage label makes a circuit safe.
- Do not connect the ESP32 ground to an uncontrolled mains reference.
- Use enclosed, isolated test equipment and competent supervision for AC current measurements.

## 7. Pre-Power Checks

Before powering the prototype:

- Verify all component pinouts.
- Check polarity and supply voltage.
- Verify the 4.7 kΩ pull-up resistor.
- Confirm that the ADC input cannot exceed its specified voltage.
- Inspect for short circuits.
- Verify the current sensor model.
- Confirm the conditioning circuit design.
- Keep all live conductors enclosed.
- Confirm the test circuit is isolated and appropriately protected.

## 8. Calibration and Validation

### Temperature

Compare the DS18B20 reading with a suitable reference thermometer at multiple stable temperatures.

### Current

Compare RMS current readings with a suitable calibrated reference meter across the intended test range.

### Data communication

Check that:

- Timestamps are valid.
- Units are consistent.
- Missing readings are detected.
- Invalid values are not silently stored as valid measurements.
- The dashboard indicates loss of communication.

## 9. Safety Disclaimer

This document is for an educational low-voltage prototype only. It is not an installation procedure for a distribution transformer.

Do not connect this prototype directly to 415 V or 11 kV transformer terminals. Do not use it to replace protection relays, industrial monitoring instruments or certified transformer protection systems.

Any real-world electrical installation must be designed, reviewed and commissioned by competent personnel in accordance with applicable standards, manufacturer instructions and local regulations.
