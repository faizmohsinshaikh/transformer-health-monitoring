/*
  File: esp32_transformer_monitor.ino
  Purpose: Educational transformer surface-temperature monitoring prototype.

  Hardware:
    ESP32 GPIO 4  -> DS18B20 DATA
    ESP32 3V3     -> DS18B20 VDD
    ESP32 GND     -> DS18B20 GND
    4.7 kOhm resistor between DATA and 3V3

  Libraries: OneWire (Paul Stoffregen), DallasTemperature (Miles Burton)

  NOTE: Monitoring demo, NOT a protection relay. Thresholds are examples;
  set them from the transformer manufacturer limits. A tank-surface probe
  does not measure winding hot-spot or internal oil temperature.
*/

#include <OneWire.h>
#include <DallasTemperature.h>
#include <math.h>

// --------------------------- User settings --------------------------------
constexpr uint8_t SENSOR_PIN = 4;
constexpr float WARNING_TEMP_C = 60.0f;   // Example: configure for your asset
constexpr float CRITICAL_TEMP_C = 75.0f;  // Example: configure for your asset
constexpr float HYSTERESIS_C = 2.0f;
constexpr uint32_t SAMPLE_INTERVAL_MS = 2000UL;
constexpr uint8_t SENSOR_RESOLUTION_BITS = 12;
constexpr uint8_t FAULT_LIMIT = 3;        // consecutive bad reads before SENSOR_FAULT

// --------------------------- Sensor objects -------------------------------
OneWire oneWire(SENSOR_PIN);
DallasTemperature ds18b20(&oneWire);

enum class Condition : uint8_t { SENSOR_FAULT, NORMAL, WARNING, CRITICAL };

Condition condition = Condition::SENSOR_FAULT;
uint32_t lastSampleMs = 0;
bool firstSample = true;
float lastValidC = NAN;
uint8_t badReads = 0;

// --------------------------- Helper functions -----------------------------
const char* conditionName(Condition value) {
  switch (value) {
    case Condition::NORMAL:       return "NORMAL";
    case Condition::WARNING:      return "WARNING";
    case Condition::CRITICAL:     return "CRITICAL";
    case Condition::SENSOR_FAULT: return "SENSOR_FAULT";
    default:                      return "UNKNOWN";
  }
}

bool validTemperature(float value) {
  if (!isfinite(value) || value == DEVICE_DISCONNECTED_C) return false;
  if (value < -55.0f || value > 125.0f) return false;

  // 85.0 C is the DS18B20 power-on/failed-conversion value. Accept it only
  // if the previous valid reading was already close (real heating trend).
  if (value == 85.0f && !(isfinite(lastValidC) && lastValidC >= 80.0f)) return false;

  return true;
}

Condition evaluateCondition(float temperatureC, Condition previous) {
  if (previous == Condition::CRITICAL) {
    if (temperatureC >= CRITICAL_TEMP_C - HYSTERESIS_C) return Condition::CRITICAL;
  } else if (temperatureC >= CRITICAL_TEMP_C) {
    return Condition::CRITICAL;
  }

  if (previous == Condition::WARNING || previous == Condition::CRITICAL) {
    if (temperatureC >= WARNING_TEMP_C - HYSTERESIS_C) return Condition::WARNING;
  } else if (temperatureC >= WARNING_TEMP_C) {
    return Condition::WARNING;
  }

  return Condition::NORMAL;
}

void reportFault() {
  if (badReads < 255) badReads++;

  if (badReads < FAULT_LIMIT) {
    // Transient glitch: keep last condition, do not drop an active alarm.
    Serial.println(F("Bad DS18B20 read, retrying."));
    return;
  }

  condition = Condition::SENSOR_FAULT;
  Serial.println(F("FAULT: DS18B20 reading unavailable."));
  Serial.println(F("Check DATA wiring, 3.3 V, GND and the 4.7k pull-up resistor."));
}

void reportReading(float temperatureC) {
  badReads = 0;
  lastValidC = temperatureC;
  condition = evaluateCondition(temperatureC, condition);

  Serial.print(F("Temperature: "));
  Serial.print(temperatureC, 2);
  Serial.print(F(" C | Condition: "));
  Serial.println(conditionName(condition));

  switch (condition) {
    case Condition::NORMAL:
      Serial.println(F("Temperature is within the configured normal range."));
      break;
    case Condition::WARNING:
      Serial.println(F("WARNING: Temperature has exceeded the warning threshold."));
      break;
    case Condition::CRITICAL:
      Serial.println(F("CRITICAL: Temperature has exceeded the critical threshold."));
      break;
    default:
      break;
  }
}

// -------------------------------- Setup -----------------------------------
void setup() {
  Serial.begin(115200);
  delay(500);

  Serial.println();
  Serial.println(F("=============================================="));
  Serial.println(F("     ESP32 TRANSFORMER TEMPERATURE MONITOR"));
  Serial.println(F("=============================================="));
  Serial.print(F("DS18B20 data pin: GPIO "));
  Serial.println(SENSOR_PIN);
  Serial.print(F("Warning threshold: "));
  Serial.print(WARNING_TEMP_C, 1);
  Serial.println(F(" C"));
  Serial.print(F("Critical threshold: "));
  Serial.print(CRITICAL_TEMP_C, 1);
  Serial.println(F(" C"));

  ds18b20.begin();
  ds18b20.setResolution(SENSOR_RESOLUTION_BITS);
  ds18b20.setWaitForConversion(true);

  const int deviceCount = ds18b20.getDeviceCount();
  Serial.print(F("DS18B20 devices found: "));
  Serial.println(deviceCount);

  if (deviceCount == 0) {
    badReads = FAULT_LIMIT - 1;  // setup-time absence reports fault immediately
    reportFault();
  } else {
    Serial.println(F("Sensor initialized. Monitoring started."));
  }
}

// -------------------------------- Loop ------------------------------------
void loop() {
  const uint32_t now = millis();

  if (firstSample || (uint32_t)(now - lastSampleMs) >= SAMPLE_INTERVAL_MS) {
    firstSample = false;
    lastSampleMs = now;

    ds18b20.requestTemperatures();
    const float temperatureC = ds18b20.getTempCByIndex(0);

    if (validTemperature(temperatureC)) {
      reportReading(temperatureC);
    } else {
      reportFault();
    }
  }
}
