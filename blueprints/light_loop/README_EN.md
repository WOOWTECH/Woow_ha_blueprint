> **[⬆ Back to Overview](../../README.md)** | **YAML**: [`config/blueprints/script/woowtech/light_loop.yaml`](../../config/blueprints/script/woowtech/light_loop.yaml) | **Standalone Repo**: [WOOWTECH/HA_blueprint_light_loop](https://github.com/WOOWTECH/HA_blueprint_light_loop)

---

# Light Loop Control Blueprint

A unified Home Assistant script blueprint supporting 12 lighting modes, sync/async execution, RGB colors and color temperature control.

## Overview

This blueprint allows you to create customizable light loop scripts that can:
- Cycle through up to 12 different lighting modes
- Switch between sync (sequential) and async (simultaneous) execution modes
- Set RGB colors or color temperature for each mode
- Control brightness, transition time, and hold time
- Set the number of times to repeat the entire sequence

## Features

- **12 Configurable Modes**: Each mode can independently set on/off state, brightness, color temperature, and RGB color
- **Sync/Async Execution**: Choose between sequential or simultaneous light changes
- **RGB Color Priority**: Non-black RGB values override color temperature settings
- **Cycle Control**: Set how many times to repeat the entire 12-mode sequence
- **Bilingual Interface**: All labels available in Traditional Chinese and English

## Installation

### Option 1: Auto Import (Recommended)

1. Go to **Settings** > **Automations & Scenes** > **Blueprints**
2. Click **Import Blueprint**
3. Enter the blueprint URL: https://github.com/WOOWTECH/HA_blueprint_light_loop/blob/main/light_loop.yaml

### Option 2: Manual Installation

1. Download the `light_loop.yaml` file
2. Copy it to your Home Assistant `/config/blueprints/script/woowtech/` directory
3. Reload blueprints: **Settings** → **Automations & Scenes** → **Blueprints** → **Reload**

## Configuration

### Global Settings

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `light_list` | List of lights to control (multiple selection) | [] | Any light entity |
| `sync_mode` | Sync mode toggle | true | On/Off |
| `sync_delay` | Delay between each light in sync mode | 0.5s | 0-30s |
| `transition_seconds` | Transition duration for light changes | 1s | 0-30s |
| `hold_seconds` | Duration to hold each mode after completion | 2s | 0-60s |
| `cycle_count` | Number of times to repeat the 12-mode sequence | 1 | 1-50 |

### Mode Settings (x12 for each mode)

| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| `state_N` | Whether lights are on in this mode | Mode 1=On, others=Off | On/Off |
| `brightness_N` | Light brightness | 200 | 1-255 |
| `color_temp_N` | Color temperature (Kelvin) | 3300 | 2000-6500K |
| `color_rgb_N` | RGB color (black means use color temp) | [0,0,0] | RGB color picker |

> **Note**: When the RGB color is not black [0,0,0], RGB color will be used instead of color temperature.

## Usage Examples

> **Important:** This blueprint always executes all 12 modes in sequence. If you only need a few modes, configure the unused modes with the same state as adjacent modes to avoid unexpected on/off transitions. When a mode's state is "Off", the light will turn off and wait for the hold time before proceeding to the next mode.

### Example 1: Simple Breathing Effect

Create a smooth on/off breathing effect (6 on/off cycles):

1. Create a new script based on this blueprint
2. Select your lights
3. Configure settings:
   - Sync Mode: Off (all lights change simultaneously)
   - Transition Time: 2 seconds
   - Hold Time: 1 second
   - Cycle Count: 5
4. Configure modes (alternate on/off for continuous breathing):
   - Mode 1: On, brightness 255
   - Mode 2: Off
   - Mode 3: On, brightness 255
   - Mode 4: Off
   - Mode 5: On, brightness 255
   - Mode 6: Off
   - Mode 7: On, brightness 255
   - Mode 8: Off
   - Mode 9: On, brightness 255
   - Mode 10: Off
   - Mode 11: On, brightness 255
   - Mode 12: Off

### Example 2: RGB Color Loop

Create a continuous, uninterrupted rainbow color loop effect:

1. Create a new script based on this blueprint
2. Select your RGB-capable lights
3. Configure settings:
   - Sync Mode: Off
   - Transition Time: 1 second
   - Hold Time: 2 seconds
   - Cycle Count: Infinite (50)
4. Configure modes (all 12 modes set to On, repeat colors to fill):
   - Mode 1: RGB [255, 0, 0] (Red)
   - Mode 2: RGB [255, 127, 0] (Orange)
   - Mode 3: RGB [255, 255, 0] (Yellow)
   - Mode 4: RGB [0, 255, 0] (Green)
   - Mode 5: RGB [0, 0, 255] (Blue)
   - Mode 6: RGB [139, 0, 255] (Purple)
   - Mode 7: RGB [255, 0, 0] (Red - repeat)
   - Mode 8: RGB [255, 127, 0] (Orange - repeat)
   - Mode 9: RGB [255, 255, 0] (Yellow - repeat)
   - Mode 10: RGB [0, 255, 0] (Green - repeat)
   - Mode 11: RGB [0, 0, 255] (Blue - repeat)
   - Mode 12: RGB [139, 0, 255] (Purple - repeat)

### Example 3: Party Light Effect

Create a fast-flashing party effect:

1. Create a new script based on this blueprint
2. Select multiple lights
3. Configure settings:
   - Sync Mode: On
   - Sync Delay: 0.2 seconds
   - Transition Time: 0 seconds
   - Hold Time: 0.5 seconds
   - Cycle Count: 20
4. Configure modes (all 12 modes set to On with different colors):
   - Mode 1: RGB [255, 0, 0] (Red)
   - Mode 2: RGB [0, 255, 0] (Green)
   - Mode 3: RGB [0, 0, 255] (Blue)
   - Mode 4: RGB [255, 255, 0] (Yellow)
   - Mode 5: RGB [255, 0, 255] (Magenta)
   - Mode 6: RGB [0, 255, 255] (Cyan)
   - Mode 7: RGB [255, 0, 0] (Red - repeat)
   - Mode 8: RGB [0, 255, 0] (Green - repeat)
   - Mode 9: RGB [0, 0, 255] (Blue - repeat)
   - Mode 10: RGB [255, 255, 0] (Yellow - repeat)
   - Mode 11: RGB [255, 0, 255] (Magenta - repeat)
   - Mode 12: RGB [0, 255, 255] (Cyan - repeat)

### Example 4: Color Temperature Gradient

Create a complete warm→cool→warm color temperature cycle:

1. Create a new script based on this blueprint
2. Select lights that support color temperature
3. Configure settings:
   - Sync Mode: Off
   - Transition Time: 3 seconds
   - Hold Time: 5 seconds
4. Configure modes (keep RGB at [0,0,0], all 12 modes set to On):
   - Mode 1: Color Temp 2000K (Warm white)
   - Mode 2: Color Temp 2700K
   - Mode 3: Color Temp 3500K
   - Mode 4: Color Temp 4500K
   - Mode 5: Color Temp 5500K
   - Mode 6: Color Temp 6500K (Cool white)
   - Mode 7: Color Temp 5500K
   - Mode 8: Color Temp 4500K
   - Mode 9: Color Temp 3500K
   - Mode 10: Color Temp 2700K
   - Mode 11: Color Temp 2000K (Warm white)
   - Mode 12: Color Temp 2000K (Stay warm before repeat)

## Troubleshooting

### Common Issues

**Q: Lights are not responding**
- Verify the light entities are correctly selected
- Check if the lights support the configured features (e.g., RGB)
- Ensure at least one mode has its state set to "On"

**Q: RGB colors not working**
- Confirm your lights support RGB mode
- Verify the RGB value is not [0,0,0] (which uses color temperature)

**Q: Loop not executing as expected**
- Check the cycle count setting
- Confirm hold time is not 0
- View the script trace in Home Assistant for execution details

**Q: Sync delay has no effect**
- Ensure sync mode is enabled
- Sync delay only works when sync mode is on

### Script Tracing

If you encounter issues, use Home Assistant's script tracing feature:

1. Go to **Settings** > **Automations & Scenes** > **Scripts**
2. Find your script
3. Click the **Traces** button
4. Execute the script and view detailed execution steps

## Technical Notes

### Execution Mode

- **Restart Mode**: If the script is triggered again while running, it will restart from the beginning
- **Nested Loops**: The outer loop controls cycle count, the inner loop iterates through 12 modes

### Color Priority Logic

```
if RGB_color != [0,0,0]:
    use RGB_color
else:
    use color_temperature
```

## License

This blueprint is open source and free to use and modify.

## Version History

- **v1.0.0** (2026-01-30): Initial release
  - 12 configurable lighting modes
  - Sync/async execution support
  - RGB color and color temperature control
  - Bilingual interface (Traditional Chinese/English)
