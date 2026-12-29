<p align="center">
  <img src="https://brands.home-assistant.io/_/homeassistant/icon.png" alt="Home Assistant" width="100"/>
</p>

<h1 align="center">Woow HA Blueprint Collection</h1>

<p align="center">
  <strong>20 Production-Ready Home Assistant Automation & Script Blueprints</strong><br/>
  Smart home automation made easy — from lighting control to climate sync, voice commands to scene loops.
</p>

<p align="center">
  <a href="#features">Features</a> &bull;
  <a href="#architecture">Architecture</a> &bull;
  <a href="#blueprint-catalog">Catalog</a> &bull;
  <a href="#installation">Installation</a> &bull;
  <a href="#screenshots">Screenshots</a> &bull;
  <a href="#testing">Testing</a> &bull;
  <a href="#changelog">Changelog</a> &bull;
  <a href="README_zh-TW.md">中文文件</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Home%20Assistant-2025.4+-41BDF5?logo=homeassistant&logoColor=white" alt="HA 2025.4+"/>
  <img src="https://img.shields.io/badge/Blueprints-20-blue" alt="20 Blueprints"/>
  <img src="https://img.shields.io/badge/Automation-18-green" alt="18 Automation"/>
  <img src="https://img.shields.io/badge/Script-2-orange" alt="2 Script"/>
  <img src="https://img.shields.io/badge/Test%20Pass%20Rate-100%25-brightgreen" alt="100% Pass"/>
  <img src="https://img.shields.io/badge/License-MIT-yellow" alt="License"/>
</p>

---

## Overview

**Woow HA Blueprint Collection** is a comprehensive, production-tested set of 20 Home Assistant blueprints (18 automation + 2 script) designed for real-world smart home deployments. Every blueprint follows a consistent architecture pattern: **configurable triggers → conditional filtering → smart actions → optional notifications**.

<p align="center">
  <img src="docs/screenshots/03_blueprint_list.png" alt="Blueprint List in Home Assistant" width="800"/>
</p>

### Why This Collection?

| Challenge | Solution |
|-----------|----------|
| HA automation YAML is complex and error-prone | Ready-to-use blueprints with guided UI configuration |
| Different devices need different trigger logic | 6 trigger types covered: state, time, time_pattern, numeric_state, calendar, conversation |
| Conditions are often forgotten | Every blueprint includes time-of-day, weekday, and global condition filters |
| No visibility into automation execution | Optional dual-notification system (persistent + push) built into every notification blueprint |
| Scene/Script execution lacks scheduling | Multiple time-based schedulers (single, multi-slot, seconds/minutes/hours patterns) |
| Climate devices don't stay in sync | Bidirectional multi-climate sync with full HVAC attribute support |
| Lighting needs vary by time of day | Circadian 6-period adaptive lighting with per-period brightness/color temperature |

---

## Features

### Trigger Categories

| Category | Blueprints | Description |
|----------|-----------|-------------|
| **State Change** | 8 | React to entity state transitions (switches, sensors, binary sensors, todo) |
| **Time-Based** | 5 | Scheduled execution (fixed time, time_pattern seconds/minutes/hours) |
| **Numeric Threshold** | 1 | Hysteresis-based dual-threshold control (greenhouse) |
| **Calendar Event** | 1 | Calendar start/end event triggers with offset |
| **Voice Command** | 1 | HA Conversation integration for voice-triggered automation |
| **Script Invocation** | 2 | Reusable script blueprints for light/scene loops |

### Common Architecture

All blueprints share a consistent design:

- **Input Groups** with Material Design Icons for organized UI
- **Time/Weekday Conditions** — restrict execution to specific hours and days
- **Global Conditions** — user-defined condition selector for unlimited flexibility
- **Jinja Template Support** — custom notification messages with full template power
- **Error Guards** — empty entity list protection with persistent notification warnings
- **Dual Notification** — persistent_notification + notify.notify for maximum visibility

---

## Architecture

### Blueprint Execution Flow

```
┌─────────────────────────────────────────────────────────┐
│                    TRIGGER LAYER                         │
│  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐   │
│  │  State   │ │   Time   │ │ Numeric  │ │ Calendar │   │
│  │  Change  │ │ Pattern  │ │  State   │ │  Event   │   │
│  └────┬─────┘ └────┬─────┘ └────┬─────┘ └────┬─────┘   │
│       └──────┬─────┴──────┬─────┴──────┬─────┘          │
└──────────────┼────────────────────────────────────────────┘
               ▼
┌─────────────────────────────────────────────────────────┐
│                   CONDITION LAYER                         │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐ │
│  │  Time Window  │ │   Weekday    │ │ Global Conditions│ │
│  │ (after/before)│ │   Filter     │ │  (user-defined)  │ │
│  └──────┬───────┘ └──────┬───────┘ └────────┬─────────┘ │
│         └────────┬───────┴──────────────────┘            │
└──────────────────┼───────────────────────────────────────┘
                   ▼
┌─────────────────────────────────────────────────────────┐
│                    ACTION LAYER                           │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────────┐ │
│  │  Entity      │ │  Scene /     │ │   Notification   │ │
│  │  Control     │ │  Script Exec │ │  (optional dual) │ │
│  └──────────────┘ └──────────────┘ └──────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

### Blueprint Dependency Graph

```mermaid
graph TD
    subgraph "Trigger Types"
        T1[State Change]
        T2[Time / Time Pattern]
        T3[Numeric State]
        T4[Calendar Event]
        T5[Voice Command]
    end

    subgraph "Automation Blueprints"
        A1[adalight<br/>Adaptive Lighting]
        A2[adascene_multi<br/>Multi-Time Scenes]
        A3[adascene_single<br/>Single-Time Scene]
        A4[binary_sensor_trigger_light<br/>Motion → Light]
        A5[binary_sensor_trigger_things<br/>Motion → Scene/Script]
        A6[calendar_trigger_things<br/>Calendar → Scene/Script]
        A7[entity_state_trigger_notify<br/>State → Notify]
        A8[greenhouse<br/>Environment Control]
        A9[light_sync_cover_and_fan<br/>Light → Cover/Fan]
        A10[scenes_loop_detail<br/>Scene Loop Detailed]
        A11[scenes_loop_simple<br/>Scene Loop Simple]
        A12[switch_trigger_lights<br/>Switch → Toggle]
        A13[switch_trigger_things<br/>Switch → Scene/Script]
        A14[sync_climate<br/>Climate Sync]
        A15[time_pattern_complex<br/>Sec/Min/Hr Trigger]
        A16[time_pattern_simple<br/>Seconds Trigger]
        A17[todo_trigger_notify<br/>Todo → Notify]
        A18[voice_trigger_things<br/>Voice → Scene/Script]
    end

    subgraph "Script Blueprints"
        S1[light_loop<br/>12-Mode Light Cycle]
        S2[scene_loop<br/>Sequential Scene Exec]
    end

    T1 --> A1 & A4 & A5 & A7 & A9 & A10 & A11 & A12 & A13 & A14 & A17
    T2 --> A2 & A3 & A15 & A16 & A17
    T3 --> A8
    T4 --> A6
    T5 --> A18

    A10 -.->|uses| S1
    A10 -.->|uses| S2
    A11 -.->|uses| S2
```

### Input Group Architecture

```mermaid
graph LR
    subgraph "Standard Input Pattern"
        IG1["🎯 Trigger Config<br/>(entities, sensors)"]
        IG2["🎬 Action Config<br/>(scenes, scripts, targets)"]
        IG3["🕐 Time Conditions<br/>(after/before, weekday)"]
        IG4["🌐 Global Conditions<br/>(user-defined)"]
        IG5["📱 Notifications<br/>(send_notify, title, message)"]
    end

    IG1 --> IG2 --> IG3 --> IG4 --> IG5
```

---

## Blueprint Catalog

> Click any blueprint name to view its **full documentation** (installation, configuration, examples, troubleshooting).

### Automation Blueprints (18)

#### Lighting & Environment

| Blueprint | Trigger | Description | Docs |
|-----------|---------|-------------|------|
| **adalight** | state + time | Circadian adaptive lighting — auto-adjusts brightness & color temperature across 6 daily periods | [Details](blueprints/adalight/) |
| **light_sync_cover_and_fan** | state | Proportional light-to-device sync — maps light brightness to cover position & fan speed | [Details](blueprints/light_sync_cover_and_fan/) |
| **greenhouse** | numeric_state | Hysteresis environment controller — dual high/low thresholds for temperature, humidity, CO₂ | [Details](blueprints/greenhouse/) |
| **sync_climate** | state | Bidirectional multi-climate sync — HVAC mode, temperature, fan, swing, preset, humidity | [Details](blueprints/sync_climate/) |

#### Scene & Script Execution

| Blueprint | Trigger | Description | Docs |
|-----------|---------|-------------|------|
| **adascene_single** | time | Single daily time-trigger — executes selected Scenes/Scripts at a specific time | [Details](blueprints/adascene_single/) |
| **adascene_multi** | time (×10) | 10-slot time scheduler — different Scenes/Scripts at each of 10 time periods | [Details](blueprints/adascene_multi/) |
| **scenes_loop** (detail + simple) | state | Scene loop — cycles through multiple scenes controlled by input_boolean | [Details](blueprints/scenes_loop/) |

#### Sensor & Switch Triggers

| Blueprint | Trigger | Description | Docs |
|-----------|---------|-------------|------|
| **binary_sensor_trigger_light** | state | Motion-activated lighting — PIR sensor turns on devices, auto-off after timeout | [Details](blueprints/binary_sensor_trigger_light/) |
| **binary_sensor_trigger_things** | state | Dual-mode motion trigger — separate Scene/Script lists for detected & cleared events | [Details](blueprints/binary_sensor_trigger_things/) |
| **switch_trigger_lights** | state | Multi-switch → multi-entity toggle — maps switches to toggle lights/devices | [Details](blueprints/switch_trigger_lights/) |
| **switch_trigger_things** | state | Multi-switch → Scene/Script executor — activates scenes/scripts when switches turn on | [Details](blueprints/switch_trigger_things/) |

#### Time-Pattern Schedulers

| Blueprint | Trigger | Description | Docs |
|-----------|---------|-------------|------|
| **time_pattern_trigger_things** (simple + complex) | time_pattern | Seconds/minutes/hours interval scheduler — periodic Scene/Script execution | [Details](blueprints/time_pattern_trigger_things/) |

#### Calendar & Todo

| Blueprint | Trigger | Description | Docs |
|-----------|---------|-------------|------|
| **calendar_trigger_things** | calendar (×2) | Calendar event executor — triggers at event start/end with offset & notifications | [Details](blueprints/calendar_trigger_things/) |
| **todo_trigger_notify** | state + time_pattern | Todo dual-trigger notifier — instant + periodic N-hour reminders | [Details](blueprints/todo_trigger_notify/) |

#### Notification & Voice

| Blueprint | Trigger | Description | Docs |
|-----------|---------|-------------|------|
| **entity_state_trigger_notify** | state | Universal state-change notifier — dual persistent + push notification | [Details](blueprints/entity_state_trigger_notify/) |
| **voice_trigger_things** | conversation | Voice-activated executor — HA Conversation triggers Scene/Script execution | [Details](blueprints/voice_trigger_things/) |

### Script Blueprints (2)

| Blueprint | Description | Docs |
|-----------|-------------|------|
| **light_loop** | 12-mode light cycle controller — sync/async, RGB & color-temp, per-mode config | [Details](blueprints/light_loop/) |
| **scene_loop** | Sequential/simultaneous scene executor — configurable interval, loop count, mode | [Details](blueprints/scene_loop/) |

### Consolidated Individual Repositories

This collection consolidates the following standalone GitHub repos (all documentation preserved in `blueprints/` subdirectories):

| Standalone Repo | Blueprint |
|-----------------|-----------|
| [HA_blueprint_scene_loop](https://github.com/WOOWTECH/HA_blueprint_scene_loop) | [scene_loop](blueprints/scene_loop/) |
| [HA_blueprint_light_loop](https://github.com/WOOWTECH/HA_blueprint_light_loop) | [light_loop](blueprints/light_loop/) |
| [HA_blueprint_time_pattern_trigger_things](https://github.com/WOOWTECH/HA_blueprint_time_pattern_trigger_things) | [time_pattern_trigger_things](blueprints/time_pattern_trigger_things/) |
| [HA_blueprint_todo_trigger_notify](https://github.com/WOOWTECH/HA_blueprint_todo_trigger_notify) | [todo_trigger_notify](blueprints/todo_trigger_notify/) |
| [HA_blueprint_switch_trigger_lights](https://github.com/WOOWTECH/HA_blueprint_switch_trigger_lights) | [switch_trigger_lights](blueprints/switch_trigger_lights/) |
| [HA_blueprint_switch_trigger_things](https://github.com/WOOWTECH/HA_blueprint_switch_trigger_things) | [switch_trigger_things](blueprints/switch_trigger_things/) |
| [HA_blueprint_calendar_trigger_things](https://github.com/WOOWTECH/HA_blueprint_calendar_trigger_things) | [calendar_trigger_things](blueprints/calendar_trigger_things/) |
| [HA_blueprint_entity_state_trigger_notify](https://github.com/WOOWTECH/HA_blueprint_entity_state_trigger_notify) | [entity_state_trigger_notify](blueprints/entity_state_trigger_notify/) |
| [HA_blueprint_voice_trigger_things](https://github.com/WOOWTECH/HA_blueprint_voice_trigger_things) | [voice_trigger_things](blueprints/voice_trigger_things/) |
| [HA_blueprint_greenhouse](https://github.com/WOOWTECH/HA_blueprint_greenhouse) | [greenhouse](blueprints/greenhouse/) |
| [HA_blueprint_scenes_loop](https://github.com/WOOWTECH/HA_blueprint_scenes_loop) | [scenes_loop](blueprints/scenes_loop/) |
| [HA_blueprint_light_sync_cover_and_fan](https://github.com/WOOWTECH/HA_blueprint_light_sync_cover_and_fan) | [light_sync_cover_and_fan](blueprints/light_sync_cover_and_fan/) |
| [HA_blueprint_sync_climate](https://github.com/WOOWTECH/HA_blueprint_sync_climate) | [sync_climate](blueprints/sync_climate/) |
| [HA_blueprint_binary_sensor_trigger_things](https://github.com/WOOWTECH/HA_blueprint_binary_sensor_trigger_things) | [binary_sensor_trigger_things](blueprints/binary_sensor_trigger_things/) |

---

## Installation

### Method 1: HACS Integration (Recommended)

Install the **Blueprint Manager** custom integration via HACS for automatic blueprint deployment and a management panel.

1. Add this repository to HACS as a custom repository:
   - HACS → **Integrations** → **⋮** → **Custom repositories**
   - URL: `https://github.com/WOOWTECH/Woow_ha_blueprint`
   - Category: **Integration**
2. Install **Blueprint Manager** from HACS
3. Restart Home Assistant
4. Go to **Settings** → **Devices & Services** → **Add Integration** → search **Blueprint Manager**
5. Done! All 18 blueprints are auto-deployed and a management panel appears in the sidebar.

**Features:**
- Auto-deploys all blueprints to `config/blueprints/automation/woowtech/`
- Sidebar panel with 5-tab category view (Lighting / Scene Loop / Notification / Climate / Device Control)
- Shows automations created from WOOW blueprints with enable/disable toggle
- Bilingual UI (follows HA system language: English / 繁體中文)

---

### Method 2: Import via HA UI

1. Open Home Assistant → **Settings** → **Automations & Scenes** → **Blueprints**
2. Click **Import Blueprint** (bottom right)
3. Enter the raw GitHub URL for any blueprint:
   ```
   https://github.com/WOOWTECH/Woow_ha_blueprint/blob/main/config/blueprints/automation/woowtech/<blueprint_name>.yaml
   ```
4. Click **Preview** → **Import**

### Method 3: Manual Copy

1. Clone or download this repository:
   ```bash
   git clone https://github.com/WOOWTECH/Woow_ha_blueprint.git
   ```
2. Copy the blueprint YAML files to your HA config directory:
   ```bash
   # Automation blueprints
   cp config/blueprints/automation/woowtech/*.yaml \
      /path/to/ha/config/blueprints/automation/woowtech/

   # Script blueprints
   cp config/blueprints/script/woowtech/*.yaml \
      /path/to/ha/config/blueprints/script/woowtech/
   ```
3. Restart Home Assistant or reload automations

### Method 4: Docker / Podman Mount

If running HA in a container, mount the blueprint directory:

```yaml
# docker-compose.yml
services:
  homeassistant:
    image: ghcr.io/home-assistant/home-assistant:stable
    volumes:
      - ./config:/config
    ports:
      - "8123:8123"
    restart: unless-stopped
```

---

## Screenshots

### Blueprint Library

All 20 blueprints loaded and visible in the HA Blueprints dashboard:

<p align="center">
  <img src="docs/screenshots/03_blueprint_list_full.png" alt="Blueprint Library" width="800"/>
</p>

### Automation Dashboard

17 test automations created from blueprints, all active and functional:

<p align="center">
  <img src="docs/screenshots/02_automations_list.png" alt="Automations Dashboard" width="800"/>
</p>

### Areas & Devices

Test environment with 8 configured areas covering common smart home zones:

<p align="center">
  <img src="docs/screenshots/05_areas_devices.png" alt="Areas & Devices" width="800"/>
</p>

### Entity Management

1,124 stress-test entities across 15+ domains (light, switch, climate, sensor, binary_sensor, cover, fan, scene, script, input_boolean, input_number, input_select, todo, calendar, media_player):

<p align="center">
  <img src="docs/screenshots/04_entities_list.png" alt="Entity List" width="800"/>
</p>

### Developer Tools

Entity state inspection and debugging:

<p align="center">
  <img src="docs/screenshots/06_developer_tools_states.png" alt="Developer Tools" width="800"/>
</p>

### Settings Dashboard

<p align="center">
  <img src="docs/screenshots/07_settings_dashboard.png" alt="Settings" width="800"/>
</p>

### System Information

<p align="center">
  <img src="docs/screenshots/10_system_info.png" alt="System Info" width="800"/>
</p>

---

## Project Structure

```
Woow_ha_blueprint/
├── README.md                          # English documentation (this file)
├── README_zh-TW.md                    # 繁體中文文件
├── LICENSE                            # MIT License
├── docker-compose.yml                 # Container deployment config
├── .gitignore                         # Git ignore rules
│
├── config/                            # Home Assistant configuration
│   ├── configuration.yaml             # HA core config
│   ├── automations.yaml               # Test automation instances
│   ├── scripts.yaml                   # Test script instances
│   │
│   ├── blueprints/
│   │   ├── automation/
│   │   │   └── woowtech/             # 🔹 18 Automation Blueprints
│   │   │       ├── adalight.yaml
│   │   │       ├── adascene_multi.yaml
│   │   │       ├── adascene_single.yaml
│   │   │       ├── binary_sensor_trigger_light.yaml
│   │   │       ├── binary_sensor_trigger_things.yaml
│   │   │       ├── calendar_trigger_things.yaml
│   │   │       ├── entity_state_trigger_notify.yaml
│   │   │       ├── greenhouse.yaml
│   │   │       ├── light_sync_cover_and_fan.yaml
│   │   │       ├── scenes_loop_detail.yaml
│   │   │       ├── scenes_loop_simple.yaml
│   │   │       ├── switch_trigger_lights.yaml
│   │   │       ├── switch_trigger_things.yaml
│   │   │       ├── sync_climate.yaml
│   │   │       ├── time_pattern_trigger_things_complex.yaml
│   │   │       ├── time_pattern_trigger_things_simple.yaml
│   │   │       ├── todo_trigger_notify.yaml
│   │   │       └── voice_trigger_things.yaml
│   │   │
│   │   └── script/
│   │       └── woowtech/             # 🔹 2 Script Blueprints
│   │           ├── light_loop.yaml
│   │           └── scene_loop.yaml
│   │
│   └── packages/
│       └── stress_test.yaml           # 1,124 stress-test entities
│
├── blueprints/                        # 📖 Per-blueprint documentation
│   ├── adalight/                      #   README.md + README_EN.md for each
│   ├── adascene_multi/
│   ├── adascene_single/
│   ├── binary_sensor_trigger_light/
│   ├── binary_sensor_trigger_things/
│   ├── calendar_trigger_things/
│   ├── entity_state_trigger_notify/
│   ├── greenhouse/
│   ├── light_loop/
│   ├── light_sync_cover_and_fan/
│   ├── scene_loop/
│   ├── scenes_loop/
│   ├── switch_trigger_lights/
│   ├── switch_trigger_things/
│   ├── sync_climate/                  #   + custom_components/fake_climate/
│   ├── time_pattern_trigger_things/
│   ├── todo_trigger_notify/
│   └── voice_trigger_things/
│
├── docs/
│   ├── screenshots/                   # UI screenshots from HA
│   └── plans/                         # Test planning documents
│
├── run_deep_test.py                   # 3-dimensional deep test suite
├── run_all_tests.py                   # Basic test suite
├── test_blueprints.py                 # Blueprint unit tests
├── generate_stress_test.py            # Stress test entity generator
└── setup_user.py                      # HA user setup utility
```

---

## Testing

### Three-Dimensional Test Framework

This collection includes a comprehensive 3-dimensional testing framework (`run_deep_test.py`) that validates every blueprint across 315+ test points.

#### D1 — Individual Blueprint Validation (112 tests)

Validates each blueprint independently:
- YAML syntax & schema compliance
- Input definitions (name, selector, default, group structure)
- Trigger configuration (platform, entity_id, patterns)
- Condition structure (time, weekday, global conditions)
- Action correctness (service calls, templates, conditionals)
- Variable bindings (!input references)
- Mode declaration (single, restart, queued)

#### D2 — Cross-Blueprint Consistency (182 tests)

Validates patterns across all 20 blueprints:
- Input naming conventions (standardized across collection)
- Notification patterns (persistent + push dual-notification)
- Condition filter patterns (time window, weekday, global)
- Jinja template correctness
- Service call naming (modern `action:` vs legacy `service:`)
- Error handling patterns

#### D3 — Integration & Architecture (19 tests)

Validates the collection as a whole:
- Trigger type coverage across the collection
- Input group consistency
- Mode assignment appropriateness
- Notification toggle availability
- Cross-blueprint feature parity

### Test Results

```
╔══════════════════════════════════════════════════════════╗
║             WOOW HA Blueprint — Deep Test               ║
║              313 PASS / 0 FAIL / 2 WARN                 ║
║                 Pass Rate: 100.0%                        ║
╠══════════════════════════════════════════════════════════╣
║  D1 Individual:  112 PASS / 0 FAIL / 2 WARN             ║
║  D2 Consistency: 182 PASS / 0 FAIL / 0 WARN             ║
║  D3 Integration:  19 PASS / 0 FAIL / 0 WARN             ║
╚══════════════════════════════════════════════════════════╝
```

> The 2 remaining WARNs are environment-only limitations (not blueprint issues).

### Running Tests

```bash
# Full deep test suite
python3 run_deep_test.py

# Offline part only (no Home Assistant needed; what CI runs)
python3 run_deep_test.py --offline

# Basic test suite
python3 run_all_tests.py

# Blueprint unit tests
python3 test_blueprints.py
```

---

## Configuration Guide

### Blueprint Input Reference

All blueprints use a consistent input parameter naming convention:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `after_this_time` / `after_time` | time | `00:00:00` | Start of active time window |
| `before_this_time` / `before_time` | time | `23:59:59` | End of active time window |
| `condition_weekday` | select (multi) | All 7 days | Days of the week to activate |
| `global_conditions` | condition | `[]` | User-defined additional conditions |
| `send_notify` | select | `y` or `n` | Enable/disable notifications |
| `notify_title` | text | `""` | Custom notification title (Jinja supported) |
| `notify_message` | text | `""` | Custom notification body (Jinja supported) |

### Jinja Template Variables

Available in notification templates:

| Variable | Description |
|----------|-------------|
| `trigger.entity_id` | Entity that triggered the automation |
| `trigger.from_state.state` | Previous state value |
| `trigger.to_state.state` | New state value |
| `now().strftime(...)` | Current timestamp |
| `state_attr(entity, 'friendly_name')` | Entity friendly name |
| `area_name(entity)` | Area assignment |

---

## Changelog

### v1.0.0 (2025-04-10)

**Initial Release — 20 Blueprints**

- 18 automation blueprints covering 6 trigger types
- 2 script blueprints for light and scene loops
- Comprehensive 3-dimensional test suite (313 PASS / 100%)
- All blueprints standardized with consistent input naming (`condition_weekday`)
- `send_notify` toggle added to all notification-capable blueprints
- Full bilingual documentation (English + 繁體中文)
- 1,124 stress-test entities for validation

---

## Contributing

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/new-blueprint`)
3. Add your blueprint to `config/blueprints/automation/woowtech/` or `config/blueprints/script/woowtech/`
4. Follow the standard input group pattern (trigger → action → time conditions → global conditions → notifications)
5. Run the test suite: `python3 run_deep_test.py`
6. Submit a Pull Request

---

## Support

- **Issues**: [GitHub Issues](https://github.com/WOOWTECH/Woow_ha_blueprint/issues)
- **Author**: WOOW TECH CO., LTD.
- **Website**: [woowtech.com](https://woowtech.com)

---

## License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

<p align="center">
  Built with ❤️ by <strong>WOOW TECH CO., LTD.</strong>
</p>
