> **[⬆ Back to Overview](../../README.md)** | **YAML**: [`config/blueprints/automation/woowtech/greenhouse.yaml`](../../config/blueprints/automation/woowtech/greenhouse.yaml) | **Standalone Repo**: [WOOWTECH/HA_blueprint_greenhouse](https://github.com/WOOWTECH/HA_blueprint_greenhouse)

---

# Environment Value Controller Blueprint

A universal numeric sensor controller for temperature, humidity, CO2, light, and any other numeric sensors. Automatically triggers corresponding actions when values are too high or too low, with 4-threshold hysteresis to prevent frequent device switching.

## Features

- **Bidirectional Range Control**: Activate "reduce value" devices when value is too high; activate "increase value" devices when value is too low
- **4-Threshold Hysteresis**: Independent on/off thresholds create buffer zones to prevent frequent device switching
- **Scene & Script Integration**: Each action can execute multiple Scenes and Scripts simultaneously
- **Time Condition Filtering**: Configure active time periods and weekdays
- **Additional Global Conditions**: Support for any condition type (state, numeric, template, device conditions, etc.)
- **Smart Execution**: Service calls only execute when entities are configured

## System Requirements

- Home Assistant 2024.6.0 or newer

## Installation

### Method 1: Manual Installation

1. Copy `greenhouse.yaml` to Home Assistant's blueprints directory:
   ```
   /config/blueprints/automation/woowtech/greenhouse.yaml
   ```

2. Restart Home Assistant or reload automations

### Method 2: Import via URL

1. Go to **Settings** > **Automations & Scenes** > **Blueprints**
2. Click **Import Blueprint**
3. Enter the blueprint URL: https://github.com/WOOWTECH/HA_blueprint_greenhouse/blob/main/greenhouse.yaml

## Usage Guide

The blueprint is organized into 5 configuration sections:

### 1️⃣ Monitoring Sensor

| Field | Description |
|-------|-------------|
| Numeric Sensor | Select the sensor entity to monitor (temperature, humidity, CO2, light, etc.) |

### 2️⃣ When Value Too High (Activate "Reduce Value" Devices)

Threshold settings and actions when sensor value is **too high**:

| Field | Description |
|-------|-------------|
| 🔴 High On Threshold | Activate "reduce value" devices when value reaches this threshold |
| 🟢 High Off Threshold | Stop "reduce value" devices when value drops to this threshold |
| Start Scene / Script | Scenes or scripts to execute when value is too high (multi-select) |
| Stop Scene / Script | Scenes or scripts to execute when value returns to normal (multi-select) |

### 3️⃣ When Value Too Low (Activate "Increase Value" Devices)

Threshold settings and actions when sensor value is **too low**:

| Field | Description |
|-------|-------------|
| 🔴 Low On Threshold | Activate "increase value" devices when value drops to this threshold |
| 🟢 Low Off Threshold | Stop "increase value" devices when value rises to this threshold |
| Start Scene / Script | Scenes or scripts to execute when value is too low (multi-select) |
| Stop Scene / Script | Scenes or scripts to execute when value returns to normal (multi-select) |

### 4️⃣ Execution Time (Optional)

| Field | Description |
|-------|-------------|
| Start Time | Automation active start time (default: 00:00:00) |
| End Time | Automation active end time (default: 23:59:59) |
| Active Weekdays | Select active weekdays (default: every day) |

### 5️⃣ Additional Conditions (Optional)

Add any condition type, such as:
- State conditions
- Numeric conditions
- Template conditions
- Device conditions

Leave empty to skip additional condition checks.

## 4-Threshold Hysteresis Explained

This blueprint uses 4 independent threshold values to create buffer zones, preventing devices from switching on/off rapidly when values fluctuate near thresholds:

```
┌─────────────────────────────────────────────────┐
│   Value Too High Zone → Activate "Reduce" Devices│
├─────────────────────────────────────────────────┤
│   ↑ 🔴 High On Threshold (e.g., 30°C)           │
│   ↓ 🟢 High Off Threshold (e.g., 28°C) ← Buffer │
├─────────────────────────────────────────────────┤
│              Ideal Zone (No Action)              │
├─────────────────────────────────────────────────┤
│   ↑ 🟢 Low Off Threshold (e.g., 20°C) ← Buffer  │
│   ↓ 🔴 Low On Threshold (e.g., 18°C)            │
├─────────────────────────────────────────────────┤
│   Value Too Low Zone → Activate "Increase" Devices│
└─────────────────────────────────────────────────┘
```

**Recommendation**: Maintain a 2-5 unit difference between on and off thresholds to effectively prevent frequent device switching.

## Trigger Logic

This blueprint has four trigger events:

| Trigger ID | Trigger Condition | Action Executed |
|------------|-------------------|-----------------|
| `high_on` | Value exceeds "High On Threshold" | Execute "reduce value" start scenes/scripts |
| `high_off` | Value drops below "High Off Threshold" | Execute "reduce value" stop scenes/scripts |
| `low_on` | Value falls below "Low On Threshold" | Execute "increase value" start scenes/scripts |
| `low_off` | Value rises above "Low Off Threshold" | Execute "increase value" stop scenes/scripts |

## Usage Examples

### Greenhouse Temperature Control

- **Sensor**: Temperature sensor
- **High On Threshold**: 30°C
- **High Off Threshold**: 28°C
- **Low On Threshold**: 18°C
- **Low Off Threshold**: 20°C
- **When Value Too High - Start**: Ventilation fan on scene
- **When Value Too High - Stop**: Ventilation fan off scene
- **When Value Too Low - Start**: Heater on scene
- **When Value Too Low - Stop**: Heater off scene

### Humidity Control

- **Sensor**: Humidity sensor
- **High On Threshold**: 75%
- **High Off Threshold**: 70%
- **Low On Threshold**: 40%
- **Low Off Threshold**: 45%
- **When Value Too High - Start**: Dehumidifier on script
- **When Value Too High - Stop**: Dehumidifier off script
- **When Value Too Low - Start**: Humidifier on script
- **When Value Too Low - Stop**: Humidifier off script

### CO2 Concentration Control

- **Sensor**: CO2 sensor
- **High On Threshold**: 1200 ppm
- **High Off Threshold**: 1000 ppm
- **Low On Threshold**: 400 ppm
- **Low Off Threshold**: 600 ppm
- **When Value Too High - Start**: Activate ventilation
- **When Value Too Low - Start**: Deactivate ventilation

### Light Level Control

- **Sensor**: Light sensor
- **High On Threshold**: 80000 lux
- **High Off Threshold**: 70000 lux
- **Low On Threshold**: 10000 lux
- **Low Off Threshold**: 20000 lux
- **When Value Too High - Start**: Close shade curtains
- **When Value Too Low - Start**: Turn on grow lights

## Important Notes

1. **Threshold Order**: Ensure High On > High Off > Low Off > Low On
2. **Buffer Zone Recommendation**: Maintain a 2-5 unit gap between on and off thresholds to prevent frequent switching
3. **Time Range**: If end time is earlier than start time, it indicates an overnight period
4. **Empty Values**: If no scenes or scripts are selected, no action will be executed for that trigger
5. **Execution Mode**: This automation uses `single` mode, only one instance runs at a time

## Author

WOOW TECH CO., LTD. 
