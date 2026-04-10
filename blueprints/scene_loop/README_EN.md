> **[⬆ Back to Overview](../../README.md)** | **YAML**: [`config/blueprints/script/woowtech/scene_loop.yaml`](../../config/blueprints/script/woowtech/scene_loop.yaml) | **Standalone Repo**: [WOOWTECH/HA_blueprint_scene_loop](https://github.com/WOOWTECH/HA_blueprint_scene_loop)

---

# Scene Loop Control Blueprint

A unified Home Assistant scene loop control blueprint supporting two execution modes and loop functionality.

## Features

- **Two Execution Modes**: Sequential, simultaneous
- **Loop Functionality**: Support 1-50 loop iterations
- **Unified Transition Time**: All scenes use the same transition effect

## Execution Modes

| Mode | Description |
|------|-------------|
| `sequential` | Execute scenes one-by-one with interval between each |
| `simultaneous` | Execute all scenes at the same time |

## Installation

### Method 1: Via Home Assistant UI

1. Navigate to **Settings > Automations & Scenes > Blueprints**
2. Click the **"Import Blueprint"** button in the bottom right
3. Enter the blueprint URL: https://github.com/WOOWTECH/HA_blueprint_scene_loop/blob/main/scene_loop.yaml

### Method 2: Manual Installation

1. Copy `scene_loop.yaml` to your Home Assistant's `config/blueprints/script/woowtech` directory
2. Reload blueprints or restart Home Assistant

## Usage

### Creating a Script

1. Navigate to **Settings > Automations & Scenes > Blueprint**
2. Choose **"場景循環控制 / Scene Loop Control"**

### Parameter Settings

#### Scene Settings
| Parameter | Description | Default |
|-----------|-------------|---------|
| Scene List | Select scenes to execute (multiple selection) | Empty |

#### Execution Mode
| Parameter | Description | Default |
|-----------|-------------|---------|
| Execution Mode | Choose how scenes are executed | sequential |

#### Timing Settings
| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| Transition Time | Fade transition time when activating scenes (seconds) | 2 | 0-300 |
| Interval Between Scenes | Wait time between scenes in sequential mode (seconds); ignored in simultaneous mode | 5 | 0-300 |

#### Loop Settings
| Parameter | Description | Default | Range |
|-----------|-------------|---------|-------|
| Loop Count | Number of times to repeat the sequence in sequential mode (ignored in simultaneous mode) | 1 | 1-50 |

## Examples

### Example 0: Party Light Effects

```yaml
# Rapidly cycle through multiple scenes
Scene List:
  - scene.party_red
  - scene.party_blue
  - scene.party_green
Execution Mode: sequential
Transition Time: 1
Interval Between Scenes: 2
Loop Count: 20
```

### Example 2: Movie Mode Quick Switch

```yaml
# Activate all movie-related scenes simultaneously
Scene List:
  - scene.movie_lights
  - scene.movie_blinds
Execution Mode: simultaneous
Transition Time: 5
```

## Notes

1. **Empty Scene List**: If no scenes are selected, the script will not execute any actions
2. **Loop Count**: Only applies to sequential mode; ignored in simultaneous mode
3. **Transition Time**: Excessively long transition times may cause scene overlap
4. **Script Mode**: This blueprint uses `restart` mode; re-execution will interrupt the current loop

## Troubleshooting

### Scenes Not Executing
- Verify at least one scene is selected
- Confirm scene entities exist and are valid
- Check Home Assistant logs for error messages

### Transition Effects Not as Expected
- Verify lighting devices support transition functionality
- Check if transition time is set correctly

### Loop Not Completing
- Script may have been interrupted by other operations
- Check for interfering automations

## Version Information

- **Version**: 1.0.0
- **Author**: WOOW TECH CO., LTD.
- **Compatibility**: Home Assistant 2024.1 and above

## License

MIT License
