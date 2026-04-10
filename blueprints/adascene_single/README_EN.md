> **[⬆ Back to Overview](../../README.md)** | **YAML**: [`config/blueprints/automation/woowtech/adascene_single.yaml`](../../config/blueprints/automation/woowtech/adascene_single.yaml)

---

# Scheduled Scene Trigger - Single Time

Home Assistant automation blueprint that automatically executes Scenes and/or Scripts at one specified time each day.

## Features

- **Single Daily Trigger**: Set one daily trigger time -- simple and intuitive
- **Mixed Scene / Script Selection**: Select both Scenes and Scripts in the same entity selector (multiple selection)
- **Batch Execution**: Uses `homeassistant.turn_on` to trigger multiple targets simultaneously
- **Weekday Filter**: Restrict the automation to specific days of the week
- **Global Conditions**: Add extra conditions to control execution
- **Empty Target Protection**: When no targets are configured, the automation skips without performing any action

## Installation

### Option 1: Direct Import

1. Go to **Settings** > **Automations & Scenes** > **Blueprints**
2. Click **Import Blueprint**
3. Enter the blueprint URL (replace with actual URL):
   `https://github.com/WOOWTECH/HA_blueprint_adascene_single/blob/main/adascene_single.yaml`

### Option 2: Manual Installation

1. Copy `adascene_single.yaml` to your Home Assistant `/config/blueprints/automation/woowtech/` directory
2. Reload automations or restart Home Assistant

## Configuration

### Trigger Time

| Setting | Default | Description |
|---------|---------|-------------|
| Start Time | 08:00 | The daily trigger time |
| Target Scene / Script (Multiple) | Empty | Scenes and/or Scripts to execute when the time is reached |

### Global Conditions (Optional)

| Setting | Description |
|---------|-------------|
| Extra Global Conditions | Add any condition types; skipped automatically when empty |

### Active Weekdays (Optional)

| Setting | Default | Description |
|---------|---------|-------------|
| Select Weekdays | Mon - Sun (all) | Choose which days of the week the automation is active |

## Trigger Details

This blueprint uses a `platform: time` trigger. When the configured time is reached:

1. Checks whether global conditions and weekday conditions are met
2. Determines if target entities are configured
3. If targets exist, executes all selected Scenes / Scripts via `homeassistant.turn_on`
4. If no targets are configured, no action is taken

## Examples

### Example 1: Daily Morning Auto Lights

- Start Time: `07:00`
- Targets: `scene.morning_wake_up`
- Active weekdays: Every day
- Effect: Every morning at 7:00, the "Good Morning" scene is activated (lights on + curtains open)

### Example 2: Weekday After-Work Home Mode

- Start Time: `18:00`
- Targets: `script.welcome_home`
- Active weekdays: Monday through Friday
- Effect: On weekday evenings at 18:00, the welcome home script runs automatically

### Example 3: Nightly All-Lights-Off

- Start Time: `23:00`
- Targets: `scene.all_lights_off`, `script.lock_all_doors`
- Active weekdays: Every day
- Effect: Every night at 23:00, all lights turn off and doors lock

### Example 4: With Global Conditions

- Start Time: `22:00`
- Targets: `scene.bedtime_mode`
- Global conditions: Someone is home
- Effect: Only when someone is home, bedtime mode activates at 22:00

## Comparison with Multi-Time Version (adascene_multi)

| Comparison | Single Time | Multi-Time |
|------------|------------|------------|
| Trigger Times | 1 | 10 |
| Use Case | Simple single schedule | Full-day multi-period scheduling |
| Setup Complexity | Low | Medium |
| Recommended For | One fixed daily action | All-day scene auto-switching |

## Notes

1. **No Action When Targets Empty**: If no Scenes or Scripts are selected, no action is taken when the time is reached.

2. **Mixed Scene / Script Usage**: The target selector supports selecting both Scenes and Scripts simultaneously. The system handles them correctly via `homeassistant.turn_on`.

3. **Single Execution Mode**: This blueprint uses `mode: single` to prevent issues from rapid repeated triggering.

4. **Global Conditions Handling**: When global conditions are empty (not configured), condition checking is automatically skipped. When conditions are set, all must be met for execution.

5. **Multiple Schedules Needed**: If you need multiple trigger times per day with different scenes, consider using the Multi-Time version (adascene_multi) or creating multiple automation instances from this blueprint.

## Author

WOOW TECH CO., LTD.

## License

MIT License
