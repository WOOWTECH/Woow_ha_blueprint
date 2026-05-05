# WOOW Blueprint Manager — Design Document

## Overview

**Type**: HACS Custom Integration
**Name**: WOOW Blueprint Manager
**Directory**: `custom_components/woow_blueprint_manager/`
**Min HA Version**: 2025.1.0
**Language**: Bilingual (zh-Hant / en), follows HA system language

## Core Features

1. **Auto-deploy all 18 blueprints** — on integration setup, copy all blueprint YAMLs to `config/blueprints/automation/woowtech/`
2. **Custom Panel (sidebar)** — management interface with HA native tab pattern
3. **5-tab category view** — organized by functional purpose
4. **Automation/script list** — show automations created from WOOW blueprints, with enable/disable toggle and link to HA native editor
5. **Bilingual UI** — panel follows `hass.language` via HA translations mechanism; blueprint YAML fields use inline bilingual text

## Architecture

### File Structure

```
custom_components/woow_blueprint_manager/
├── __init__.py              # async_setup_entry: deploy blueprints + register panel
├── manifest.json            # integration metadata
├── const.py                 # constants, category definitions, blueprint metadata
├── config_flow.py           # GUI setup flow (confirm install)
├── strings.json             # default English translations
├── translations/
│   ├── en.json              # English
│   └── zh-Hant.json         # Traditional Chinese
├── blueprints/              # 18 blueprint YAMLs (bundled)
│   ├── adalight.yaml
│   ├── adascene_multi.yaml
│   ├── adascene_single.yaml
│   ├── binary_sensor_trigger_light.yaml
│   ├── binary_sensor_trigger_things.yaml
│   ├── calendar_trigger_things.yaml
│   ├── entity_state_trigger_notify.yaml
│   ├── greenhouse.yaml
│   ├── light_sync_cover_and_fan.yaml
│   ├── scenes_loop_detail.yaml
│   ├── scenes_loop_simple.yaml
│   ├── switch_trigger_lights.yaml
│   ├── switch_trigger_things.yaml
│   ├── sync_climate.yaml
│   ├── time_pattern_trigger_things_complex.yaml
│   ├── time_pattern_trigger_things_simple.yaml
│   ├── todo_trigger_notify.yaml
│   └── voice_trigger_things.yaml
└── frontend/
    └── woow-blueprint-panel.js  # LitElement custom panel

# Repo root:
├── hacs.json                # HACS config (type: integration)
└── README.md                # updated with install instructions
```

### Blueprint Deployment Flow

```
Integration setup (async_setup_entry)
       │
       ▼
Scan custom_components/woow_blueprint_manager/blueprints/
       │
       ▼
Compare with config/blueprints/automation/woowtech/
       │
       ├─ File missing → copy
       ├─ File exists, version older → overwrite
       └─ File identical → skip
       │
       ▼
Deploy complete, log results
```

### Blueprint Metadata (_woow_meta)

Each blueprint YAML includes a hidden input for metadata:

```yaml
blueprint:
  input:
    _woow_meta:
      name: "WOOW Internal Metadata"
      description: "DO NOT MODIFY"
      default:
        version: "1.0.0"
        name_zh: "自適應燈光"
        name_en: "Adaptive Lighting"
        desc_zh: "根據時段自動調整燈光亮度與色溫"
        desc_en: "Auto-adjust brightness & color temp by time period"
        category: "lighting"
```

## Panel Design

### Tab Structure (5 Tabs by Functional Purpose)

| Tab ID | zh-Hant | English | Blueprints |
|--------|---------|---------|------------|
| lighting | 燈光控制 | Lighting | adalight, switch_trigger_lights, binary_sensor_trigger_light |
| scene | 場景循環 | Scene Loop | scenes_loop_detail, scenes_loop_simple, adascene_multi, adascene_single |
| notify | 通知提醒 | Notification | entity_state_trigger_notify, todo_trigger_notify |
| climate | 環境控制 | Climate | greenhouse, sync_climate, light_sync_cover_and_fan |
| device | 設備控制 | Device Control | switch_trigger_things, binary_sensor_trigger_things, calendar_trigger_things, time_pattern_simple, time_pattern_complex, voice_trigger_things |

### Panel Layout

```
┌─────────────────────────────────────────────────────────────────┐
│  WOOW Blueprint Manager                                         │
├─────────────────────────────────────────────────────────────────┤
│  [燈光控制] [場景循環] [通知提醒] [環境控制] [設備控制]              │
├─────────────────────────────────────────────────────────────────┤
│                                                                 │
│  ── 自適應燈光 ─────────────────────────────────────────────────  │
│  │ 根據時段自動調整燈光亮度與色溫                      已部署 ✓   │
│  │                                                              │
│  │ 已建立的自動化 (2)                                            │
│  │ ┌────────────────────────────────────────────────┐           │
│  │ │ 客廳自適應燈光     ✅ 啟用中    [切換] [編輯↗]    │           │
│  │ │ 臥室自適應燈光     ⛔ 已停用    [切換] [編輯↗]    │           │
│  │ └────────────────────────────────────────────────┘           │
│  ───────────────────────────────────────────────────────────────  │
│                                                                 │
│  ── 開關觸發燈光 ───────────────────────────────────────────────  │
│  │ 開關狀態變化時觸發燈光控制                          已部署 ✓   │
│  │                                                              │
│  │ 已建立的自動化 (0)                                            │
│  │   尚無自動化                                                   │
│  ───────────────────────────────────────────────────────────────  │
│                                                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Interactions

- **Tab click** → show blueprints in that category
- **Toggle switch** → `hass.callService('automation', 'toggle', {entity_id})`
- **Edit link** → navigate to `/config/automation/edit/{automation_id}`
- **Blueprint card** → collapsible, shows automations created from that blueprint

### How Automations Are Matched

Scan all automations via `hass.callWS({type: 'config/automation/config/list'})`, filter by:
- `use_blueprint.path` contains `woowtech/`

### Language Handling

- Panel UI text: HA `translations/` mechanism (`en.json`, `zh-Hant.json`)
- Blueprint names/descriptions in panel: read from `_woow_meta` fields (`name_zh`/`name_en`, `desc_zh`/`desc_en`), select based on `this.hass.language`
- Blueprint YAML native fields (name, input names, descriptions): inline bilingual text (Chinese + English in same field)

## Technical Decisions

- **Frontend**: LitElement + HA native components (`ha-card`, `ha-switch`, `ha-icon`, `ha-tabs`)
- **No external dependencies**: pure local, no network calls
- **Updates via HACS**: new blueprint versions ship with integration updates
- **Min HA version 2025.1.0**: allows use of latest frontend APIs

## Implementation Steps

1. Create integration skeleton (manifest.json, config_flow.py, const.py)
2. Implement blueprint deploy logic in __init__.py
3. Add _woow_meta to all 18 blueprint YAMLs
4. Create translations (strings.json, en.json, zh-Hant.json)
5. Develop Custom Panel frontend (LitElement, 5 tabs, automation list)
6. Register panel in __init__.py via async_register_panel
7. Add hacs.json and update repo README
8. Test: install → blueprints deployed → panel shows categories → automations listed → language follows system
