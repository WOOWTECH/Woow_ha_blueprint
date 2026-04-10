> **[⬆ Back to Overview](../../README.md)** | **YAML**: [`config/blueprints/automation/woowtech/adalight.yaml`](../../config/blueprints/automation/woowtech/adalight.yaml)

---

# Adaptive Lighting

Home Assistant automation blueprint that automatically adjusts light brightness and color temperature across 6 daily time periods to follow natural circadian rhythm.

## Features

- **6-Period Circadian Lighting**: Morning, Daytime, Evening, Night, Before Sleep, Midnight -- each with independent color temperature and brightness settings
- **Auto Period Detection**: When a light turns on, it automatically applies the current period's settings
- **Smooth Transitions**: Lights already on smoothly transition to new settings when a period changes, with configurable transition duration per period
- **Multi-Light Support**: Select multiple light entities to manage them together
- **Flexible Color Temperature**: Supports 2000K to 6500K range
- **Weekday Filter**: Restrict the automation to specific days of the week
- **Global Conditions**: Add extra conditions (e.g., only when someone is home)

## Requirements

- Home Assistant 2024.6.0 or newer
- Light entities must support color temperature (color_temp_kelvin) and brightness (brightness_pct)

## Installation

### Option 1: Direct Import

1. Go to **Settings** > **Automations & Scenes** > **Blueprints**
2. Click **Import Blueprint**
3. Enter the blueprint URL:
   `https://github.com/WOOWTECH/HA_blueprint_adalight/blob/main/adalight.yaml`

### Option 2: Manual Installation

1. Copy `adalight.yaml` to your Home Assistant `/config/blueprints/automation/woowtech/` directory
2. Reload automations or restart Home Assistant

## Configuration

### Light Settings

| Setting | Description |
|---------|-------------|
| Lights (Multiple) | Select the light entities for adaptive control (multiple selection, domain: light) |

### Morning Mode

| Setting | Default | Description |
|---------|---------|-------------|
| Start Time | 07:00 | Morning mode activation time |
| Color Temperature | 6410K | High color temp simulating morning daylight |
| Brightness | 100% | Maximum brightness |
| Transition | 60s | Transition duration in seconds |

### Daytime Mode

| Setting | Default | Description |
|---------|---------|-------------|
| Start Time | 10:00 | Daytime mode activation time |
| Color Temperature | 4291K | Neutral white light |
| Brightness | 100% | Maximum brightness |
| Transition | 60s | Transition duration in seconds |

### Evening Mode

| Setting | Default | Description |
|---------|---------|-------------|
| Start Time | 18:00 | Evening mode activation time |
| Color Temperature | 2890K | Warm white light |
| Brightness | 100% | Maximum brightness |
| Transition | 60s | Transition duration in seconds |

### Night Mode

| Setting | Default | Description |
|---------|---------|-------------|
| Start Time | 20:00 | Night mode activation time |
| Color Temperature | 2237K | Warm yellow light |
| Brightness | 57% | Reduced brightness |
| Transition | 60s | Transition duration in seconds |

### Before Sleep Mode

| Setting | Default | Description |
|---------|---------|-------------|
| Start Time | 22:00 | Before-sleep mode activation time |
| Color Temperature | 2000K | Ultra-warm light for sleep |
| Brightness | 35% | Low brightness |
| Transition | 60s | Transition duration in seconds |

### Midnight Mode

| Setting | Default | Description |
|---------|---------|-------------|
| Start Time | 00:00 | Midnight mode activation time |
| Color Temperature | 2000K | Ultra-warm light |
| Brightness | 4% | Minimal brightness (night light) |
| Transition | 60s | Transition duration in seconds |

### Global Conditions (Optional)

| Setting | Description |
|---------|-------------|
| Extra Global Conditions | Add any condition types; skipped automatically when empty |

### Active Weekdays (Optional)

| Setting | Default | Description |
|---------|---------|-------------|
| Select Weekdays | Mon - Sun (all) | Choose which days of the week the automation is active |

## Trigger Details

### Light Turn-On Trigger

When a light changes from `off` to `on`, the blueprint detects the current time period and adjusts **that specific light** to the corresponding color temperature and brightness.

### Period Change Trigger

When a period's start time is reached, **all currently on lights** smoothly transition to the new period's settings. Lights that are off are not affected.

## Examples

### Example 1: Bedroom Full-Day Adaptive

- Lights: `light.bedroom_ceiling`
- Use default 6-period time and color temperature settings
- Effect: Light automatically matches the current period when turned on; brightness and color temperature gradually decrease in the evening to aid sleep

### Example 2: Office Weekday Adaptive

- Lights: `light.office_desk`, `light.office_ceiling`
- Increase morning color temperature to 6500K for alertness
- Active weekdays: Monday through Friday only
- Effect: Office lighting auto-adjusts on workdays, inactive on weekends

### Example 3: Combined with Motion Sensor

- Lights: `light.hallway`
- Paired with a separate motion sensor automation to turn on the light
- Effect: The instant the motion sensor turns on the light, it receives the correct period-appropriate color temperature and brightness

## Default Period Settings Overview

| Period | Time | Color Temp | Brightness | Description |
|--------|------|-----------|------------|-------------|
| Morning | 07:00 | 6410K | 100% | High color temp for alertness |
| Daytime | 10:00 | 4291K | 100% | Neutral white light |
| Evening | 18:00 | 2890K | 100% | Warm white transition |
| Night | 20:00 | 2237K | 57% | Warm yellow for relaxation |
| Before Sleep | 22:00 | 2000K | 35% | Ultra-warm for sleep |
| Midnight | 00:00 | 2000K | 4% | Night light mode |

## Notes

1. **Light Compatibility**: Target lights must support color temperature (color_temp_kelvin) and brightness (brightness_pct) attributes. Lights without color temperature support will not be adjusted correctly.

2. **Period Order**: The 6 periods' start times should be in chronological order (Morning < Daytime < Evening < Night < Before Sleep; Midnight is after 00:00 the next day). Overlapping or incorrectly ordered times may cause detection issues.

3. **Single Execution Mode**: This blueprint uses `mode: single` to prevent issues from rapid repeated triggering. If a trigger occurs while already executing, the new trigger will be ignored.

4. **Transition Time**: Each period's transition time can be set from 0 to 300 seconds. Setting 0 means instant switching; higher values produce smoother transitions.

5. **Off Lights Unaffected**: During period changes, only lights in the `on` state are adjusted. The automation will not turn on any lights automatically.

## Author

WOOW TECH CO., LTD.

## License

MIT License
