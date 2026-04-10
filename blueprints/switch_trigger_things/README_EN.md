> **[⬆ Back to Overview](../../README.md)** | **YAML**: [`config/blueprints/automation/woowtech/switch_trigger_things.yaml`](../../config/blueprints/automation/woowtech/switch_trigger_things.yaml) | **Standalone Repo**: [WOOWTECH/HA_blueprint_switch_trigger_things](https://github.com/WOOWTECH/HA_blueprint_switch_trigger_things)

---

# Switch Trigger Things Blueprint

[繁體中文](README.md)

## Overview

This Home Assistant automation Blueprint allows you to use one or more switches to trigger the execution of scenes and scripts. It supports time conditions, weekday filtering, and custom global conditions.

## Features

- **Multi-switch Triggers**: Monitor multiple switch entities simultaneously
- **Combined Scene/Script Execution**: Single selector supports both Scene and Script
- **Time Conditions**: Set time range for automation execution
- **Weekday Filtering**: Specify which days of the week can trigger
- **Global Conditions**: Support for custom additional condition logic

## Installation

### Method 1: Manual Installation

1. Copy `switch_trigger_things.yaml` to your Home Assistant configuration directory:
   ```
   /config/blueprints/automation/woowtech/switch_trigger_things.yaml
   ```

2. Reload automations or restart Home Assistant

### Method 2: Import via UI

1. Go to **Settings** → **Automations & Scenes** → **Blueprints**
2. Click **Import Blueprint**
3. Paste the Blueprint file URL : https://github.com/WOOWTECH/HA_blueprint_switch_trigger_things/blob/main/switch_trigger_things.yaml

## Configuration

### Trigger Switches (Required)

| Field | Description |
|-------|-------------|
| Switch Entities | Select one or more switch entities as trigger sources |

### Execute Scenes/Scripts (Required)

| Field | Description |
|-------|-------------|
| Target Scene / Script | Select scenes or scripts to execute, multiple selection supported |

### Execution Time (Optional)

| Field | Default | Description |
|-------|---------|-------------|
| Start Time | 00:00:00 | Start time when automation is active |
| End Time | 23:59:59 | End time when automation is active |
| Active Weekdays | All | Select which days of the week can trigger |

### Global Conditions (Optional)

| Field | Description |
|-------|-------------|
| Additional Global Conditions | Custom additional condition logic (using Home Assistant condition editor) |

## Usage Examples

### Example 1: Living Room Switch Controls Light Scenes

Configuration:
- **Trigger Switch**: `switch.living_room_switch`
- **Target Scene / Script**: `scene.living_room_bright`, `scene.living_room_dim`

When the living room switch state changes, it activates the configured light scenes.

### Example 2: Night Mode Automation

Configuration:
- **Trigger Switch**: `switch.bedroom_switch`
- **Target Scene / Script**: `script.night_mode`
- **Start Time**: 22:00:00
- **End Time**: 06:00:00
- **Active Weekdays**: All

Only executes the night mode script when the bedroom switch is triggered between 10 PM and 6 AM.

### Example 3: With Global Conditions

Configuration:
- **Trigger Switch**: `switch.garage_door_switch`
- **Target Scene / Script**: `script.security_check`
- **Global Conditions**: When `binary_sensor.vacation_mode` is `on`

The security check script is only triggered by the garage door switch when vacation mode is enabled.

## Technical Details

- **Execution Mode**: single (single instance)
- **Service Call**: Uses `homeassistant.turn_on` to handle both Scene and Script
- **Trigger Method**: Monitors switch entity state changes

## Upgrading from Previous Versions

If you were using a version with separate scene and script selectors, please note:

1. The new version combines scenes and scripts into a single selector
2. Notification functionality has been removed
3. You need to recreate automations using this Blueprint

## Author

**WOOW TECH CO., LTD.**
