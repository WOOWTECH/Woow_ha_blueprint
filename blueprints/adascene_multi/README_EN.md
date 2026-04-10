> **[⬆ Back to Overview](../../README.md)** | **YAML**: [`config/blueprints/automation/woowtech/adascene_multi.yaml`](../../config/blueprints/automation/woowtech/adascene_multi.yaml)

---

# Scheduled Scene Trigger - Multi-Time

Home Assistant automation blueprint that provides up to 10 independent time slots throughout the day, each capable of triggering different Scenes and/or Scripts.

## Features

- **10 Independent Time Slots**: Midnight, Pre-Dawn, Wake-Up, Morning, Daytime, Midday, Afternoon, Evening, Night, Before Sleep
- **Individual Targets Per Slot**: Each time slot can run different Scenes and/or Scripts
- **Flexible Usage**: Unused time slots are automatically skipped; no need to configure all 10
- **Mixed Scene / Script Selection**: Select both Scenes and Scripts in the same entity selector
- **Batch Execution**: Uses `homeassistant.turn_on` to trigger multiple targets simultaneously
- **Weekday Filter**: Restrict the automation to specific days of the week
- **Global Conditions**: Add extra conditions to control execution

## Installation

### Option 1: Direct Import

1. Go to **Settings** > **Automations & Scenes** > **Blueprints**
2. Click **Import Blueprint**
3. Enter the blueprint URL (replace with actual URL):
   `https://github.com/WOOWTECH/HA_blueprint_adascene_multi/blob/main/adascene_multi.yaml`

### Option 2: Manual Installation

1. Copy `adascene_multi.yaml` to your Home Assistant `/config/blueprints/automation/woowtech/` directory
2. Reload automations or restart Home Assistant

## Configuration

### 10 Time Slot Settings

Each time slot contains two settings: a start time and the target entities to execute.

| Time Slot | Icon | Default Time | Description |
|-----------|------|-------------|-------------|
| Midnight | mdi:sleep | 00:00 | Late night period |
| Pre-Dawn | mdi:weather-night | 03:00 | Early morning period |
| Wake-Up | mdi:bed-clock | 05:00 | Wake-up period |
| Morning | mdi:weather-sunset-up | 07:00 | Morning period |
| Daytime | mdi:white-balance-sunny | 10:00 | Late morning period |
| Midday | mdi:weather-sunny | 12:00 | Noon period |
| Afternoon | mdi:weather-sunny | 15:00 | Afternoon period |
| Evening | mdi:weather-sunset-down | 18:00 | Evening period |
| Night | mdi:theme-light-dark | 20:00 | Night period |
| Before Sleep | mdi:weather-night | 22:00 | Before-sleep period |

### Settings Per Time Slot

| Setting | Description |
|---------|-------------|
| Start Time | The trigger time for this time slot |
| Target Scene / Script (Multiple) | Scenes and/or Scripts to execute when this time slot is reached (multiple selection, default: empty) |

### Global Conditions (Optional)

| Setting | Description |
|---------|-------------|
| Extra Global Conditions | Add any condition types; skipped automatically when empty |

### Active Weekdays (Optional)

| Setting | Default | Description |
|---------|---------|-------------|
| Select Weekdays | Mon - Sun (all) | Choose which days of the week the automation is active |

## Trigger Details

This blueprint configures 10 `platform: time` triggers, one for each time slot's start time. When a time is reached:

1. Checks whether global conditions and weekday conditions are met
2. Determines if the triggered time slot has target entities configured
3. If targets exist, executes all selected Scenes / Scripts via `homeassistant.turn_on`
4. If no targets are configured for that time slot, the slot is skipped with no action

## Examples

### Example 1: Full-Day Scene Schedule

- **Wake-Up (05:00)**: `scene.morning_wake_up` (lights on + open curtains)
- **Daytime (10:00)**: `scene.daytime_bright` (full brightness mode)
- **Evening (18:00)**: `scene.evening_warm` (warm lighting mode)
- **Before Sleep (22:00)**: `scene.bedtime_dim` (dim lights for sleep)
- **Midnight (00:00)**: `scene.all_lights_off` (all lights off)
- Remaining slots left empty (unused)

### Example 2: Office Weekday Schedule

- **Morning (07:00)**: `scene.office_morning` (lights on + start AC)
- **Midday (12:00)**: `script.lunch_break_mode` (lunch break mode)
- **Afternoon (13:00)**: `scene.office_afternoon` (resume work mode)
- **Evening (18:00)**: `scene.office_close` (shut down office equipment)
- Active weekdays: Monday through Friday only

### Example 3: Combined with Adaptive Lighting (adalight)

- Use the adalight blueprint for light color temperature and brightness
- Use this blueprint to run curtain, music, and AC scripts at corresponding periods
- **Morning (07:00)**: `script.open_curtains`
- **Evening (18:00)**: `script.close_curtains`, `script.play_relaxing_music`
- **Before Sleep (22:00)**: `script.stop_music`, `script.set_ac_sleep_mode`

## Notes

1. **Unused Slots Are Skipped**: You do not need to use all 10 time slots. Only configure the ones you need; slots without targets will not execute any action.

2. **Mixed Scene / Script Usage**: Each time slot's target selector supports selecting both Scenes and Scripts simultaneously. The system handles them correctly via `homeassistant.turn_on`.

3. **Single Execution Mode**: This blueprint uses `mode: single` to prevent issues from rapid repeated triggering.

4. **Global Conditions Handling**: When global conditions are empty (not configured), condition checking is automatically skipped. When conditions are set, all must be met for execution.

5. **Flexible Time Scheduling**: Time slot start times can be freely adjusted as needed; they do not need to be consecutive or evenly spaced.

## Author

WOOW TECH CO., LTD.

## License

MIT License
