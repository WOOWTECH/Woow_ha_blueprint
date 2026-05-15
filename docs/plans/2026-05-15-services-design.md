# WOOW Blueprint Manager — Services Design

## Overview

Add 10 HA services to `woow_blueprint_manager` domain, enabling AI assistants to fully manage blueprints, automations, and scripts via `hass.services.call()`.

**Design constraints:**
- Primary consumer: AI assistants (Claude, ChatGPT, etc.)
- Return format: Structured JSON with `response_variable` support
- Language: All name/description fields return both `_zh` and `_en`
- Security: No confirmation required — AI can directly CRUD
- Scope: Automation + Script blueprints unified via `type` parameter

---

## Infrastructure Fixes (Prerequisites)

Before services can work, these gaps must be fixed:

### 1. Script blueprint source files
Copy `light_loop.yaml` and `scene_loop.yaml` into:
```
custom_components/woow_blueprint_manager/blueprints/script/
```

### 2. Deployment logic (`__init__.py`)
Extend `_deploy_blueprints()` to also deploy to `blueprints/script/woowtech/`:
```python
BLUEPRINTS_AUTO_SOURCE = Path(__file__).parent / "blueprints" / "automation"
BLUEPRINTS_SCRIPT_SOURCE = Path(__file__).parent / "blueprints" / "script"
```

### 3. Metadata (`const.py`)
Add script blueprint entries to `CATEGORIES` and `BLUEPRINT_META`:
```python
CATEGORIES = {
    ...
    "script": {
        "name_zh": "腳本控制",
        "name_en": "Script Control",
        "icon": "mdi:script-text",
        "blueprints": ["light_loop", "scene_loop"],
    },
}

BLUEPRINT_META = {
    ...
    "light_loop": {
        "version": "1.0.0",
        "domain": "script",
        "name_zh": "燈光循環控制",
        "name_en": "Light Loop Control",
        "desc_zh": "以12組可自訂模式依序循環控制多盞燈，支援同步/非同步、RGB與色溫",
        "desc_en": "Cycles through up to 12 user-defined modes on multiple lights with sync/async, RGB and color-temp support",
    },
    "scene_loop": {
        "version": "1.0.0",
        "domain": "script",
        "name_zh": "場景循環控制",
        "name_en": "Scene Loop Control",
        "desc_zh": "依序或同時執行多個場景，支援循環次數與過渡時間設定",
        "desc_en": "Sequentially or simultaneously activates multiple scenes with configurable loops and transitions",
    },
}
```

### 4. Add `"domain"` field to existing BLUEPRINT_META entries
All existing automation blueprints get `"domain": "automation"`.

---

## Service Definitions (10 services)

### Service 1: `list_blueprints`

**Purpose:** List all available WOOW blueprints with categories.

**Parameters:** None (lists everything)

**Response:**
```json
{
  "total": 20,
  "categories": [
    {
      "key": "lighting",
      "name_zh": "燈光控制",
      "name_en": "Lighting",
      "icon": "mdi:lightbulb-group",
      "blueprints": [
        {
          "key": "adalight",
          "domain": "automation",
          "version": "1.0.0",
          "name_zh": "自適應燈光",
          "name_en": "Adaptive Lighting",
          "desc_zh": "根據一天中 6 個時段自動調整燈光亮度與色溫",
          "desc_en": "Auto-adjust brightness and color temperature across 6 daily time periods",
          "instance_count": 2
        }
      ]
    },
    {
      "key": "script",
      "name_zh": "腳本控制",
      "name_en": "Script Control",
      "icon": "mdi:script-text",
      "blueprints": [
        {
          "key": "light_loop",
          "domain": "script",
          "version": "1.0.0",
          "name_zh": "燈光循環控制",
          "name_en": "Light Loop Control",
          "desc_zh": "以12組可自訂模式依序循環控制多盞燈...",
          "desc_en": "Cycles through up to 12 user-defined modes...",
          "instance_count": 0
        }
      ]
    }
  ]
}
```

---

### Service 2: `get_blueprint_detail`

**Purpose:** Get full parameter definitions for a single blueprint. AI uses this to understand what inputs are needed and what values are valid.

**Parameters:**
| Name | Required | Type | Description |
|------|----------|------|-------------|
| `blueprint_key` | Yes | string | Blueprint identifier, e.g. `"adalight"`, `"light_loop"` |

**Response:**
```json
{
  "key": "adalight",
  "domain": "automation",
  "version": "1.0.0",
  "name_zh": "自適應燈光",
  "name_en": "Adaptive Lighting",
  "desc_zh": "根據一天中 6 個時段自動調整燈光亮度與色溫",
  "desc_en": "Auto-adjust brightness and color temperature across 6 daily time periods",
  "use_cases_zh": "適用於需要全天自動調光的空間，如客廳、臥室、辦公室",
  "use_cases_en": "Suitable for spaces needing all-day auto-dimming: living rooms, bedrooms, offices",
  "inputs": [
    {
      "key": "light_entity",
      "name_zh": "燈光實體",
      "name_en": "Light Entity",
      "desc_zh": "要控制的燈光實體",
      "desc_en": "Light entity to control",
      "required": true,
      "selector": {
        "entity": {
          "filter": { "domain": "light" }
        }
      },
      "default": null
    },
    {
      "key": "morning_color_temp",
      "name_zh": "早晨色溫",
      "name_en": "Morning Color Temperature",
      "desc_zh": "早晨時段的色溫（開爾文）",
      "desc_en": "Color temperature for morning period (Kelvin)",
      "required": false,
      "selector": {
        "number": { "min": 2000, "max": 6500, "step": 100, "unit_of_measurement": "K" }
      },
      "default": 4000
    }
  ],
  "input_sections": [
    {
      "key": "timing_settings",
      "name_zh": "時序設定",
      "name_en": "Timing Settings",
      "icon": "mdi:timer-cog",
      "inputs": ["sync_mode", "sync_delay", "transition_seconds", "hold_seconds", "cycle_count"]
    }
  ]
}
```

**Key:** The `inputs` array is parsed directly from the blueprint YAML's `input:` section at runtime, not hardcoded. This ensures it always reflects the actual blueprint definition.

---

### Service 3: `list_instances`

**Purpose:** List all WOOW automation/script instances.

**Parameters:**
| Name | Required | Type | Description |
|------|----------|------|-------------|
| `type` | No | string | `"automation"`, `"script"`, or omit for both |

**Response:**
```json
{
  "total": 14,
  "instances": [
    {
      "entity_id": "automation.adalight_living_room",
      "type": "automation",
      "name": "客廳自適應燈光",
      "state": "on",
      "blueprint_key": "adalight",
      "blueprint_name_zh": "自適應燈光",
      "blueprint_name_en": "Adaptive Lighting",
      "automation_id": "1234567890",
      "last_triggered": "2026-05-15T10:30:00+08:00"
    },
    {
      "entity_id": "script.light_loop_party",
      "type": "script",
      "name": "派對燈光秀",
      "state": "off",
      "blueprint_key": "light_loop",
      "blueprint_name_zh": "燈光循環控制",
      "blueprint_name_en": "Light Loop Control",
      "last_triggered": null
    }
  ]
}
```

---

### Service 4: `get_instance_detail`

**Purpose:** Get current parameter values of an existing automation or script.

**Parameters:**
| Name | Required | Type | Description |
|------|----------|------|-------------|
| `entity_id` | Yes | string | e.g. `"automation.adalight_living_room"` or `"script.light_loop_party"` |

**Response:**
```json
{
  "entity_id": "automation.adalight_living_room",
  "type": "automation",
  "name": "客廳自適應燈光",
  "state": "on",
  "blueprint_key": "adalight",
  "blueprint_path": "woowtech/adalight.yaml",
  "last_triggered": "2026-05-15T10:30:00+08:00",
  "current_values": {
    "light_entity": "light.living_room",
    "morning_color_temp": 4000,
    "morning_brightness": 80,
    "noon_color_temp": 5500,
    "noon_brightness": 100,
    "evening_color_temp": 3500,
    "evening_brightness": 70
  }
}
```

---

### Service 5: `create_instance`

**Purpose:** Create a new automation or script from a WOOW blueprint.

**Parameters:**
| Name | Required | Type | Description |
|------|----------|------|-------------|
| `blueprint_key` | Yes | string | e.g. `"adalight"`, `"light_loop"` |
| `name` | Yes | string | Friendly name for the instance |
| `input` | Yes | object | Blueprint input values (key-value pairs) |

**Response:**
```json
{
  "success": true,
  "entity_id": "automation.adalight_living_room",
  "type": "automation",
  "name": "客廳自適應燈光",
  "blueprint_key": "adalight",
  "message_zh": "已成功建立自動化「客廳自適應燈光」",
  "message_en": "Successfully created automation 'Living Room Adaptive Lighting'"
}
```

**Implementation:** Uses HA REST API `POST /api/config/automation/config/{id}` for automations and equivalent for scripts.

---

### Service 6: `update_instance`

**Purpose:** Modify parameter values of an existing automation or script.

**Parameters:**
| Name | Required | Type | Description |
|------|----------|------|-------------|
| `entity_id` | Yes | string | e.g. `"automation.adalight_living_room"` |
| `input` | Yes | object | Key-value pairs to update (partial update supported) |
| `name` | No | string | New friendly name (optional) |

**Response:**
```json
{
  "success": true,
  "entity_id": "automation.adalight_living_room",
  "type": "automation",
  "updated_fields": ["morning_color_temp", "morning_brightness"],
  "message_zh": "已更新 2 個參數",
  "message_en": "Updated 2 parameters"
}
```

**Implementation:** Reads current config, merges new values into `use_blueprint.input`, writes back via REST API.

---

### Service 7: `delete_instance`

**Purpose:** Delete an automation or script.

**Parameters:**
| Name | Required | Type | Description |
|------|----------|------|-------------|
| `entity_id` | Yes | string | e.g. `"automation.adalight_living_room"` |

**Response:**
```json
{
  "success": true,
  "entity_id": "automation.adalight_living_room",
  "type": "automation",
  "message_zh": "已刪除自動化「客廳自適應燈光」",
  "message_en": "Deleted automation 'Living Room Adaptive Lighting'"
}
```

---

### Service 8: `toggle_instance`

**Purpose:** Enable or disable an automation or script.

**Parameters:**
| Name | Required | Type | Description |
|------|----------|------|-------------|
| `entity_id` | Yes | string | e.g. `"automation.adalight_living_room"` |
| `action` | No | string | `"toggle"` (default), `"enable"`, or `"disable"` |

**Response:**
```json
{
  "success": true,
  "entity_id": "automation.adalight_living_room",
  "type": "automation",
  "new_state": "off",
  "message_zh": "已停用自動化「客廳自適應燈光」",
  "message_en": "Disabled automation 'Living Room Adaptive Lighting'"
}
```

---

### Service 9: `recommend_blueprint`

**Purpose:** AI describes a user need, service returns the best matching blueprint(s) with recommended parameter values.

**Parameters:**
| Name | Required | Type | Description |
|------|----------|------|-------------|
| `description` | Yes | string | Natural language description of what user wants, e.g. `"客廳3盞燈日出到日落自動調光"` |

**Response:**
```json
{
  "recommendations": [
    {
      "blueprint_key": "adalight",
      "domain": "automation",
      "confidence": "high",
      "name_zh": "自適應燈光",
      "name_en": "Adaptive Lighting",
      "reason_zh": "此藍圖專門處理根據時段自動調整燈光，完全符合您的需求",
      "reason_en": "This blueprint specifically handles time-based auto lighting adjustment, matching your needs exactly",
      "suggested_input": {
        "light_entity": "(user needs to specify)",
        "morning_color_temp": 4000,
        "morning_brightness": 80,
        "noon_color_temp": 5500,
        "noon_brightness": 100,
        "evening_color_temp": 3200,
        "evening_brightness": 60,
        "night_color_temp": 2700,
        "night_brightness": 30
      }
    }
  ]
}
```

**Implementation:** Keyword matching against blueprint descriptions, use cases, and input parameter names. Not LLM-based — deterministic rule matching within the integration.

---

### Service 10: `get_system_status`

**Purpose:** Get overall system status — deployed blueprint count, instance count, health check.

**Parameters:** None

**Response:**
```json
{
  "version": "1.0.0",
  "blueprints": {
    "automation": { "deployed": 18, "categories": 5 },
    "script": { "deployed": 2, "categories": 1 }
  },
  "instances": {
    "automation": { "total": 12, "enabled": 10, "disabled": 2 },
    "script": { "total": 1, "enabled": 1, "disabled": 0 }
  },
  "last_deploy": "2026-05-15T08:00:00+08:00"
}
```

---

## Implementation Architecture

### File structure changes:
```
custom_components/woow_blueprint_manager/
├── __init__.py              # Add service registration
├── const.py                 # Add script categories + metadata + domain field
├── config_flow.py           # No changes
├── manifest.json            # No changes
├── services.yaml            # NEW — service schema definitions
├── services.py              # NEW — service handler implementations
├── blueprint_parser.py      # NEW — parse YAML input definitions at runtime
├── blueprints/
│   ├── automation/          # RENAMED from blueprints/ (move existing 18 files here)
│   │   ├── adalight.yaml
│   │   └── ...
│   └── script/              # NEW
│       ├── light_loop.yaml
│       └── scene_loop.yaml
├── frontend/
│   ├── woow-blueprint-panel.js
│   └── sidebar-title.js
├── strings.json             # Add service descriptions
└── translations/
    ├── en.json              # Add service descriptions
    └── zh-Hant.json         # Add service descriptions
```

### Registration flow (`__init__.py`):
```python
async def async_setup_entry(hass, entry):
    # ... existing panel setup ...

    # Register services
    from .services import async_register_services
    await async_register_services(hass)
```

### Service handler pattern (`services.py`):
```python
async def async_handle_list_blueprints(call):
    """Handle list_blueprints service call."""
    # Read from CATEGORIES + BLUEPRINT_META
    # Count instances from hass.states
    # Return structured JSON via call.return_response

async def async_handle_get_blueprint_detail(call):
    """Handle get_blueprint_detail service call."""
    # Parse blueprint YAML at runtime
    # Extract input definitions with selectors
    # Return structured JSON
```

### Blueprint YAML parser (`blueprint_parser.py`):
```python
def parse_blueprint_inputs(yaml_path: Path) -> list[dict]:
    """Parse blueprint YAML and extract input definitions."""
    # Reads input: section
    # Extracts: key, name, description, selector, default
    # Handles nested input sections (collapsed groups)
    # Returns structured list for API response
```

---

## AI Usage Guide Location

A comprehensive guide will be created at:
```
docs/AI_SERVICE_GUIDE.md
```

This guide will include:
1. Quick reference table of all 10 services
2. Complete call examples for every service
3. Common workflow patterns (discover → recommend → create → verify)
4. Error handling guide
5. Parameter reference for every blueprint
