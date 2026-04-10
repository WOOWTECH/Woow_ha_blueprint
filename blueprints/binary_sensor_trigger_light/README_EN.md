> **[⬆ Back to Overview](../../README.md)** | **YAML**: [`config/blueprints/automation/woowtech/binary_sensor_trigger_light.yaml`](../../config/blueprints/automation/woowtech/binary_sensor_trigger_light.yaml)

---

# Motion-Activated Light Control

Home Assistant automation blueprint that uses a binary sensor (PIR / occupancy detector) to automatically turn lights and devices on and off.

## Features

- **Motion-Activated On**: Automatically turns on target devices when the binary_sensor detects presence (off -> on)
- **Timeout Auto-Off**: Automatically turns off devices after no presence is detected for a configurable duration (on -> off + delay)
- **Multi-Device Support**: Control multiple light, switch, and input_boolean entities simultaneously
- **Adjustable Timeout**: No-motion timeout configurable from 0 to 1800 seconds (up to 30 minutes)
- **Time Conditions**: Set an active time window (start time to end time)
- **Weekday Filter**: Restrict the automation to specific days of the week
- **Global Conditions**: Add extra conditions (e.g., only when it is dark or illuminance is below a threshold)

## Requirements

- Home Assistant 2024.6.0 or newer

## Installation

### Option 1: Direct Import

1. Go to **Settings** > **Automations & Scenes** > **Blueprints**
2. Click **Import Blueprint**
3. Enter the blueprint URL:
   `https://github.com/WOOWTECH/HA_blueprint_binary_sensor_trigger_light/blob/main/binary_sensor_trigger_light.yaml`

### Option 2: Manual Installation

1. Copy `binary_sensor_trigger_light.yaml` to your Home Assistant `/config/blueprints/automation/woowtech/` directory
2. Reload automations or restart Home Assistant

## Configuration

### Sensor Settings

| Setting | Description |
|---------|-------------|
| Sensor (Binary Sensor) | Select the binary sensor to monitor (required, domain: binary_sensor) |

### No-Motion Timeout

| Setting | Default | Description |
|---------|---------|-------------|
| No-Motion Duration (seconds) | 60 | How long the sensor must remain off before turning off devices (0 - 1800 seconds) |

### Target Devices

| Setting | Description |
|---------|-------------|
| Target Devices | Select devices to control (required, multiple selection, supports light / switch / input_boolean) |

### Execution Time (Optional)

| Setting | Default | Description |
|---------|---------|-------------|
| Start Time | 00:00:00 | Automation active start time |
| End Time | 23:59:59 | Automation active end time |
| Active Weekdays | Mon - Sun (all) | Choose which days of the week the automation is active |

### Extra Global Conditions (Optional)

| Setting | Description |
|---------|-------------|
| Extra Global Conditions | Add any condition types, such as state conditions, numeric conditions, template conditions, device conditions, etc. |

## Trigger Details

### Presence Detected (Off -> On)

When the binary_sensor changes from `off` to `on` (presence detected), all target devices are immediately turned on via `homeassistant.turn_on`.

### No-Motion Timeout (On -> Off + Delay)

When the binary_sensor changes from `on` to `off` and **remains off for the configured duration**, all target devices are turned off via `homeassistant.turn_off`.

If the sensor detects presence again (returns to on) during the waiting period, the turn-off action is cancelled.

## Examples

### Example 1: Hallway Motion Light

- Sensor: `binary_sensor.hallway_motion`
- Target Devices: `light.hallway_ceiling`
- No-Motion Duration: `60` seconds
- Effect: Light turns on automatically when someone passes by; turns off 60 seconds after they leave

### Example 2: Bathroom Light + Exhaust Fan

- Sensor: `binary_sensor.bathroom_occupancy`
- Target Devices: `light.bathroom`, `switch.bathroom_exhaust_fan`
- No-Motion Duration: `300` seconds (5 minutes)
- Effect: Light and fan turn on when someone enters; both turn off 5 minutes after the room is vacated

### Example 3: Night-Only Motion Light

- Sensor: `binary_sensor.front_door_motion`
- Target Devices: `light.porch`
- No-Motion Duration: `120` seconds
- Execution Time:
  - Start Time: `18:00:00`
  - End Time: `06:00:00`
- Effect: Motion-activated lighting only active between 18:00 and 06:00 the next morning

### Example 4: With Illuminance Condition

- Sensor: `binary_sensor.living_room_motion`
- Target Devices: `light.living_room`
- No-Motion Duration: `180` seconds
- Global Conditions: Illuminance below 100 lux
- Effect: Motion-activated lighting only triggers when ambient light is insufficient; does not trigger during bright daytime

## Notes

1. **Sensor Types**: Supports any entity with domain `binary_sensor`, including PIR motion sensors, occupancy detectors, door/window sensors, etc.

2. **Target Device Types**: Supports `light`, `switch`, and `input_boolean` domains. The blueprint uses `homeassistant.turn_on` / `homeassistant.turn_off` services, which automatically call the appropriate domain-specific service.

3. **Single Execution Mode**: This blueprint uses `mode: single` to prevent issues from rapid repeated triggering. If a trigger occurs while already executing, the new trigger will be ignored.

4. **No-Motion Duration**: When set to 0, devices turn off immediately once the sensor returns to off. It is recommended to set at least a few seconds to avoid false turn-offs caused by brief sensor signal interruptions.

5. **Overnight Time Range**: When the start time is later than the end time (e.g., 22:00 to 06:00), Home Assistant automatically treats this as an overnight time range.

6. **Global Conditions**: Conditions are skipped when empty. Can be combined with illuminance sensors, weather states, family member presence status, and other conditions.

## Author

WOOW TECH CO., LTD. - Matt

## License

MIT License
