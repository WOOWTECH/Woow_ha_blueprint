> **[⬆ Back to Overview](../../README.md)** | **YAML**: [`config/blueprints/automation/woowtech/binary_sensor_trigger_things.yaml`](../../config/blueprints/automation/woowtech/binary_sensor_trigger_things.yaml) | **Standalone Repo**: [WOOWTECH/HA_blueprint_binary_sensor_trigger_things](https://github.com/WOOWTECH/HA_blueprint_binary_sensor_trigger_things)

---

# Binary Sensor Trigger Scenes / Scripts (Unified)

Home Assistant automation blueprint that triggers multiple Scenes and/or Scripts when a binary sensor is activated.

## Features

- **Dual Trigger Modes (Can Be Enabled Simultaneously)**:
  - Off → On: Execute when detected (with optional duration)
  - On → Off: Delayed execution after leaving (Off sustained for X seconds)
- **Independent Target Settings**: Each trigger mode can have different targets
- **Unified Selector**: Scene and Script in the same entity selector
- **Batch Execution**: Uses `homeassistant.turn_on` to trigger multiple targets
- **Time Conditions**: Set execution time ranges and active weekdays
- **Error Notification**: Displays persistent notification when an enabled mode has no targets configured

## Requirements

- Home Assistant 2024.6.0 or newer

## Installation

### Option 1: Direct Import

1. Go to **Settings** > **Automations & Scenes** > **Blueprints**
2. Click **Import Blueprint**
3. Enter the blueprint URL: https://github.com/WOOWTECH/HA_blueprint_binary_sensor_trigger_things/blob/main/binary_sensor_trigger_things.yaml

### Option 2: Manual Installation

1. Copy `binary_sensor_trigger_things.yaml` to your Home Assistant `/config/blueprints/automation/` directory
2. Reload automations or restart Home Assistant

## Configuration

### Sensor Settings

| Setting | Description |
|---------|-------------|
| Sensor | Select the Binary Sensor to monitor |

### Execute When Detected (Off → On)

| Setting | Description |
|---------|-------------|
| Enable this trigger mode | Toggle: Trigger when sensor changes from Off to On |
| On Duration | How long the sensor must remain On before triggering (0 = immediate) |
| Target Scene / Script | Scenes and/or Scripts to execute when this mode triggers (multiple selection) |

### Delayed Execution After Leaving (On → Off)

| Setting | Description |
|---------|-------------|
| Enable this trigger mode | Toggle: Trigger after sensor remains Off for specified time |
| Off Duration | How long the sensor must remain Off before triggering |
| Target Scene / Script | Scenes and/or Scripts to execute when this mode triggers (multiple selection) |

### Execution Time (Optional)

| Setting | Description |
|---------|-------------|
| Start Time | Automation active start time (default 00:00:00) |
| End Time | Automation active end time (default 23:59:59) |
| Active Weekdays | Select which days of the week the automation is active (default: all) |

## Trigger Mode Details

### Execute When Detected (Off → On)

Triggers when the sensor changes from `off` to `on`. Duration can be configured:
- **On Duration = 0**: Triggers immediately
- **On Duration > 0**: Must remain On for specified seconds before triggering

Use cases:
- Turn on lights when presence detected (immediate)
- Confirm someone is staying before executing (delayed)

### Delayed Execution After Leaving (On → Off)

Triggers after the sensor has remained in `off` state for the specified duration.

Use cases:
- Turn off lights after person leaves
- Activate power-saving mode when no presence detected

## Examples

### Example 1: Lights On When Motion Detected

- Sensor: `binary_sensor.living_room_motion`
- **Off → On Settings:**
  - Enable this trigger mode: ✓
  - On Duration: `0` (immediate)
  - Target Scene / Script: `scene.living_room_bright`

### Example 2: Lights On When Arrive + Lights Off When Leave

- Sensor: `binary_sensor.living_room_motion`
- **Off → On Settings:**
  - Enable this trigger mode: ✓
  - On Duration: `0`
  - Target Scene / Script: `scene.living_room_bright`
- **On → Off Settings:**
  - Enable this trigger mode: ✓
  - Off Duration: `300` (5 minutes)
  - Target Scene / Script: `scene.living_room_off`

### Example 3: Mixed Scene and Script

- Sensor: `binary_sensor.entrance_motion`
- **Off → On Settings:**
  - Enable this trigger mode: ✓
  - On Duration: `0`
  - Target Scene / Script:
    - `scene.entrance_light_on`
    - `script.announce_welcome`

### Example 4: Night Mode + Auto Off When Leave

- Sensor: `binary_sensor.bedroom_motion`
- **Off → On Settings:**
  - Enable this trigger mode: ✓
  - On Duration: `0`
  - Target Scene / Script: `scene.night_light`
- **On → Off Settings:**
  - Enable this trigger mode: ✓
  - Off Duration: `120` (2 minutes)
  - Target Scene / Script: `script.bedroom_lights_off`
- **Execution Time:**
  - Start Time: `22:00:00`
  - End Time: `06:00:00`

## Technical Details

### homeassistant.turn_on Service

This blueprint uses the `homeassistant.turn_on` service to execute targets. This service:
1. Automatically groups entities by domain (scene, script)
2. Calls each domain's turn_on service (scene.turn_on, script.turn_on)
3. Executes all domain calls in parallel for efficiency

This means you can mix Scenes and Scripts in the same selector, and the system will handle them correctly.

## Notes

1. **Duration Settings**: On/Off duration settings are always visible in the UI (Home Assistant does not support hiding input fields based on selections), but only take effect when the corresponding trigger mode is enabled.

2. **Independent Target Settings**: Each trigger mode has its own target settings, allowing different actions for different trigger conditions.

3. **Single Execution Mode**: This blueprint uses `mode: single` to prevent issues from rapid repeated triggering. If a trigger occurs while already executing, the new trigger will be ignored.

4. **Minimum Version Requirement**: Requires Home Assistant 2024.6.0 or newer to support the `trigger_variables` feature.

5. **Error Checking**: When an enabled trigger mode has no targets configured, a persistent notification will be displayed.

## Author

WOOW TECH CO., LTD. - Matt

## License

MIT License
