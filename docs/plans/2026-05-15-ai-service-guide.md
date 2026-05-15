# WOOW Blueprint Manager — AI Service Guide

> This guide teaches AI assistants how to use the WOOW Blueprint Manager services.
> All services are under the `woow_blueprint_manager` domain.

---

## Quick Reference

| Service | Purpose | Key Params |
|---------|---------|------------|
| `list_blueprints` | See all available blueprints | — |
| `get_blueprint_detail` | Get parameter definitions for a blueprint | `blueprint_key` |
| `list_instances` | List all automations/scripts | `type` (optional) |
| `get_instance_detail` | Get current parameter values | `entity_id` |
| `create_instance` | Create new automation/script | `blueprint_key`, `name`, `input` |
| `update_instance` | Modify parameters | `entity_id`, `input` |
| `delete_instance` | Delete automation/script | `entity_id` |
| `toggle_instance` | Enable/disable | `entity_id`, `action` |
| `recommend_blueprint` | Find best blueprint for a need | `description` |
| `get_system_status` | System health overview | — |

---

## Common Workflow Patterns

### Pattern 1: User asks "What can WOOW do?"

```yaml
# Step 1: Get overview
service: woow_blueprint_manager.list_blueprints
response_variable: blueprints
```

Use `blueprints.categories` to explain available features by category.

---

### Pattern 2: User asks "Help me set up automatic lighting"

```yaml
# Step 1: Find the right blueprint
service: woow_blueprint_manager.recommend_blueprint
data:
  description: "automatic lighting adjustment based on time of day"
response_variable: recommendation

# Step 2: Get parameter details
service: woow_blueprint_manager.get_blueprint_detail
data:
  blueprint_key: "adalight"  # from recommendation
response_variable: detail

# Step 3: Create the automation with user's entities
service: woow_blueprint_manager.create_instance
data:
  blueprint_key: "adalight"
  name: "Living Room Adaptive Lighting"
  input:
    light_entity: "light.living_room"
    morning_color_temp: 4000
    morning_brightness: 80
    noon_color_temp: 5500
    noon_brightness: 100
    evening_color_temp: 3200
    evening_brightness: 60
    night_color_temp: 2700
    night_brightness: 30
response_variable: result
```

---

### Pattern 3: User asks "Change my lighting to warmer in the evening"

```yaml
# Step 1: Find the automation
service: woow_blueprint_manager.list_instances
data:
  type: automation
response_variable: instances

# Step 2: Get current values (find adalight instance from list)
service: woow_blueprint_manager.get_instance_detail
data:
  entity_id: "automation.adalight_living_room"
response_variable: detail

# Step 3: Update only the evening parameters
service: woow_blueprint_manager.update_instance
data:
  entity_id: "automation.adalight_living_room"
  input:
    evening_color_temp: 2700
    evening_brightness: 50
response_variable: result
```

---

### Pattern 4: User asks "Set up a party light show"

```yaml
# Step 1: Check if light_loop blueprint exists
service: woow_blueprint_manager.get_blueprint_detail
data:
  blueprint_key: "light_loop"
response_variable: detail

# Step 2: Create a script instance
service: woow_blueprint_manager.create_instance
data:
  blueprint_key: "light_loop"
  name: "Party Light Show"
  input:
    light_list:
      - light.living_room_1
      - light.living_room_2
      - light.living_room_3
    sync_mode: false
    transition_seconds: 0.5
    hold_seconds: 1
    cycle_count: 10
    state_1: true
    brightness_1: 255
    color_rgb_1: [255, 0, 0]
    state_2: true
    brightness_2: 255
    color_rgb_2: [0, 255, 0]
    state_3: true
    brightness_3: 255
    color_rgb_3: [0, 0, 255]
response_variable: result
```

---

## Detailed Service Documentation

### 1. `list_blueprints`

Lists all available WOOW blueprints organized by category.

**Call:**
```yaml
service: woow_blueprint_manager.list_blueprints
response_variable: result
```

**Response fields:**
- `total` (int): Total number of blueprints
- `categories` (list): Each category contains:
  - `key` (string): Category identifier
  - `name_zh` / `name_en` (string): Category name
  - `icon` (string): MDI icon
  - `blueprints` (list): Each blueprint contains:
    - `key` (string): Blueprint identifier (use this in other service calls)
    - `domain` (string): `"automation"` or `"script"`
    - `version` (string): Blueprint version
    - `name_zh` / `name_en` (string): Blueprint name
    - `desc_zh` / `desc_en` (string): Description
    - `instance_count` (int): Number of instances using this blueprint

**AI decision guide:**
- Use this first to understand what's available
- The `domain` field tells you whether the blueprint creates an automation or a script
- `instance_count` helps you know if a blueprint is already in use

---

### 2. `get_blueprint_detail`

Gets the complete parameter definition of a single blueprint. This is the most important service for AI — it tells you exactly what inputs a blueprint accepts, what types they are, and what values are valid.

**Call:**
```yaml
service: woow_blueprint_manager.get_blueprint_detail
data:
  blueprint_key: "adalight"
response_variable: result
```

**Response fields:**
- `key`, `domain`, `version`, `name_zh`, `name_en`, `desc_zh`, `desc_en`: Basic info
- `use_cases_zh` / `use_cases_en` (string): When to use this blueprint
- `inputs` (list): Each input parameter contains:
  - `key` (string): Parameter name to use in `create_instance` / `update_instance`
  - `name_zh` / `name_en` (string): Human-readable name
  - `desc_zh` / `desc_en` (string): What this parameter does
  - `required` (bool): Whether this parameter must be provided
  - `default` (any): Default value if not provided
  - `selector` (object): HA selector definition — tells you the type:
    - `entity`: Pick an entity (check `filter.domain` for allowed domains)
    - `number`: Numeric value (check `min`, `max`, `step`, `unit_of_measurement`)
    - `boolean`: True/false toggle
    - `color_temp`: Color temperature in Kelvin
    - `color_rgb`: RGB color array `[R, G, B]`
    - `time`: Time value
    - `select`: Dropdown with `options` list
- `input_sections` (list): Grouped input sections (for display purposes)

**AI decision guide:**
- Always call this before `create_instance` to know what parameters are needed
- Check `required` fields — you must provide these
- Check `selector` types to validate values before calling `create_instance`
- Check `default` values — only override when the user specifies different values

---

### 3. `list_instances`

Lists all automations and/or scripts created from WOOW blueprints.

**Call:**
```yaml
# List all
service: woow_blueprint_manager.list_instances
response_variable: result

# List only automations
service: woow_blueprint_manager.list_instances
data:
  type: automation
response_variable: result

# List only scripts
service: woow_blueprint_manager.list_instances
data:
  type: script
response_variable: result
```

**Response fields:**
- `total` (int): Total count
- `instances` (list): Each instance contains:
  - `entity_id` (string): HA entity ID (use this in other service calls)
  - `type` (string): `"automation"` or `"script"`
  - `name` (string): Friendly name
  - `state` (string): `"on"` or `"off"`
  - `blueprint_key` (string): Which blueprint it was created from
  - `blueprint_name_zh` / `blueprint_name_en` (string): Blueprint name
  - `automation_id` (string): Internal config ID (for automations)
  - `last_triggered` (string|null): ISO timestamp of last execution

**AI decision guide:**
- Use `type` filter when you only need automations or scripts
- The `entity_id` is what you pass to `get_instance_detail`, `update_instance`, `delete_instance`, `toggle_instance`
- Check `state` to know if an instance is currently enabled

---

### 4. `get_instance_detail`

Gets the current parameter values of an existing automation or script.

**Call:**
```yaml
service: woow_blueprint_manager.get_instance_detail
data:
  entity_id: "automation.adalight_living_room"
response_variable: result
```

**Response fields:**
- `entity_id`, `type`, `name`, `state`: Basic info
- `blueprint_key` (string): Which blueprint this uses
- `blueprint_path` (string): Full blueprint path
- `last_triggered` (string|null): Last execution time
- `current_values` (object): Key-value pairs of all current parameter settings

**AI decision guide:**
- Call this to see what's currently configured before suggesting changes
- The `current_values` keys match the `inputs[].key` from `get_blueprint_detail`
- Compare current values with `get_blueprint_detail` defaults to understand user customizations

---

### 5. `create_instance`

Creates a new automation or script from a WOOW blueprint.

**Call:**
```yaml
service: woow_blueprint_manager.create_instance
data:
  blueprint_key: "adalight"
  name: "客廳自適應燈光"
  input:
    light_entity: "light.living_room"
    morning_color_temp: 4000
    morning_brightness: 80
response_variable: result
```

**Parameters:**
- `blueprint_key` (required): Blueprint to use — the `domain` is auto-detected from blueprint metadata
- `name` (required): Friendly name for the instance
- `input` (required): Object with parameter values. Keys must match `inputs[].key` from `get_blueprint_detail`

**Response fields:**
- `success` (bool): Whether creation succeeded
- `entity_id` (string): The new entity ID
- `type` (string): `"automation"` or `"script"`
- `name` (string): Friendly name
- `blueprint_key` (string): Blueprint used
- `message_zh` / `message_en` (string): Status message

**AI decision guide:**
- Always call `get_blueprint_detail` first to know valid parameters
- Only include parameters that differ from defaults — omitted parameters use blueprint defaults
- The `blueprint_key` determines whether an automation or script is created (based on blueprint's `domain`)
- After creation, call `list_instances` to verify the new instance appears

**Error cases:**
- Invalid `blueprint_key`: Returns error with list of valid keys
- Missing required input: Returns error listing which required fields are missing
- Invalid input value: Returns error with valid range/type information

---

### 6. `update_instance`

Modifies parameter values of an existing automation or script. Supports partial updates.

**Call:**
```yaml
service: woow_blueprint_manager.update_instance
data:
  entity_id: "automation.adalight_living_room"
  input:
    morning_color_temp: 3500
    evening_brightness: 40
response_variable: result
```

**Parameters:**
- `entity_id` (required): Entity to update
- `input` (required): Only the parameters you want to change (partial update)
- `name` (optional): New friendly name

**Response fields:**
- `success` (bool)
- `entity_id` (string)
- `type` (string)
- `updated_fields` (list): Which parameters were changed
- `message_zh` / `message_en` (string)

**AI decision guide:**
- Only include fields that should change — unchanged fields keep their current values
- Call `get_instance_detail` first to see current values, then only send differences
- After update, optionally call `get_instance_detail` to verify changes took effect

---

### 7. `delete_instance`

Deletes an automation or script.

**Call:**
```yaml
service: woow_blueprint_manager.delete_instance
data:
  entity_id: "automation.adalight_living_room"
response_variable: result
```

**Response fields:**
- `success` (bool)
- `entity_id` (string)
- `type` (string)
- `message_zh` / `message_en` (string)

**AI decision guide:**
- Confirm with the user before deleting — even though no system confirmation is required
- Use this when user explicitly asks to remove an automation/script

---

### 8. `toggle_instance`

Enables or disables an automation or script without deleting it.

**Call:**
```yaml
# Toggle (flip current state)
service: woow_blueprint_manager.toggle_instance
data:
  entity_id: "automation.adalight_living_room"
response_variable: result

# Explicitly enable
service: woow_blueprint_manager.toggle_instance
data:
  entity_id: "automation.adalight_living_room"
  action: enable
response_variable: result

# Explicitly disable
service: woow_blueprint_manager.toggle_instance
data:
  entity_id: "automation.adalight_living_room"
  action: disable
response_variable: result
```

**Parameters:**
- `entity_id` (required): Entity to toggle
- `action` (optional): `"toggle"` (default), `"enable"`, or `"disable"`

**Response fields:**
- `success` (bool)
- `entity_id` (string)
- `type` (string)
- `new_state` (string): `"on"` or `"off"`
- `message_zh` / `message_en` (string)

**AI decision guide:**
- Use `action: "disable"` when user says "turn off" / "stop" / "pause" an automation
- Use `action: "enable"` when user says "turn on" / "start" / "resume"
- Use `action: "toggle"` when user says "switch" or you need to flip the state

---

### 9. `recommend_blueprint`

Given a natural language description, returns the best matching blueprint(s).

**Call:**
```yaml
service: woow_blueprint_manager.recommend_blueprint
data:
  description: "我想讓客廳的燈在不同時間自動調整亮度和色溫"
response_variable: result
```

**Response fields:**
- `recommendations` (list): Ranked by relevance, each contains:
  - `blueprint_key` (string)
  - `domain` (string)
  - `confidence` (string): `"high"`, `"medium"`, `"low"`
  - `name_zh` / `name_en` (string)
  - `reason_zh` / `reason_en` (string): Why this blueprint matches
  - `suggested_input` (object): Reasonable default values based on the description

**AI decision guide:**
- Use this when the user describes a goal but doesn't specify which blueprint
- Check `confidence` — only use `high` or `medium` recommendations
- The `suggested_input` is a starting point — always verify with the user before creating
- After getting a recommendation, call `get_blueprint_detail` for the full parameter list

---

### 10. `get_system_status`

Gets overall system status.

**Call:**
```yaml
service: woow_blueprint_manager.get_system_status
response_variable: result
```

**Response fields:**
- `version` (string): Integration version
- `blueprints` (object): Counts by domain (automation/script)
- `instances` (object): Counts by domain with enabled/disabled breakdown
- `last_deploy` (string): When blueprints were last deployed

**AI decision guide:**
- Use this for a quick health check or when user asks "what's the status?"
- Useful as a first call to understand the system before diving deeper

---

## Blueprint Reference — All 20 Blueprints

### Automation Blueprints (18)

#### Lighting Category (3)

| Key | Name | When to Use |
|-----|------|-------------|
| `adalight` | Adaptive Lighting / 自適應燈光 | User wants lights to auto-adjust brightness and color temperature throughout the day (6 time periods) |
| `switch_trigger_lights` | Switch Trigger Lights / 開關觸發燈光 | User wants physical switches to control light entities with synchronized toggle |
| `binary_sensor_trigger_light` | Binary Sensor Trigger Light / 感測器觸發燈光 | User wants motion sensors or door sensors to automatically turn lights on/off |

#### Scene Category (4)

| Key | Name | When to Use |
|-----|------|-------------|
| `scenes_loop_detail` | Scene Loop Detail / 場景循環（進階） | User wants to cycle through multiple scenes with custom timing and transitions |
| `scenes_loop_simple` | Scene Loop Simple / 場景循環（簡易） | User wants simple scene cycling without advanced timing options |
| `adascene_multi` | Adaptive Scene Multi / 自適應場景（多場景） | User wants different scenes to activate automatically based on time of day |
| `adascene_single` | Adaptive Scene Single / 自適應場景（單場景） | User wants a single scene to be applied automatically based on time period |

#### Notification Category (2)

| Key | Name | When to Use |
|-----|------|-------------|
| `entity_state_trigger_notify` | Entity State Trigger Notify / 實體狀態觸發通知 | User wants notifications when a specific entity changes state (door opens, temperature exceeds threshold, etc.) |
| `todo_trigger_notify` | Todo Trigger Notify / 待辦事項觸發通知 | User wants notifications when todo items are updated |

#### Climate Category (3)

| Key | Name | When to Use |
|-----|------|-------------|
| `greenhouse` | Greenhouse Control / 溫室自動控制 | User has a greenhouse and wants automated environmental monitoring and control |
| `sync_climate` | Sync Climate / 同步溫控 | User wants multiple AC units to synchronize temperature and mode settings |
| `light_sync_cover_and_fan` | Light Sync Cover & Fan / 燈光同步窗簾風扇 | User wants cover (blinds/curtains) and fan to respond automatically based on light state |

#### Device Category (6)

| Key | Name | When to Use |
|-----|------|-------------|
| `switch_trigger_things` | Switch Trigger Things / 開關觸發動作 | User wants switches to trigger various entity actions (not just lights) |
| `binary_sensor_trigger_things` | Binary Sensor Trigger Things / 感測器觸發動作 | User wants sensors to trigger various entity actions |
| `calendar_trigger_things` | Calendar Trigger Things / 行事曆觸發動作 | User wants calendar events to trigger entity actions |
| `time_pattern_trigger_things_simple` | Time Pattern Trigger Simple / 時間模式觸發（簡易） | User wants time-based triggers for entity actions (simple version) |
| `time_pattern_trigger_things_complex` | Time Pattern Trigger Complex / 時間模式觸發（進階） | User wants advanced time-based triggers with multiple periods and conditions |
| `voice_trigger_things` | Voice Trigger Things / 語音觸發動作 | User wants voice assistant commands to trigger entity actions |

### Script Blueprints (2)

#### Script Category

| Key | Name | When to Use |
|-----|------|-------------|
| `light_loop` | Light Loop Control / 燈光循環控制 | User wants a reusable script that cycles lights through multiple color/brightness modes (party lights, showroom rotation, day-night simulation) |
| `scene_loop` | Scene Loop Control / 場景循環控制 | User wants a reusable script that cycles through multiple scenes sequentially or simultaneously |

**Key difference between automation and script blueprints:**
- **Automation** = runs automatically based on triggers (sensor changes, time, etc.)
- **Script** = called on-demand via `script.turn_on` or from another automation. Think of it as a reusable "function"

---

## Error Handling

All services return errors in this format when something goes wrong:

```json
{
  "success": false,
  "error": "invalid_blueprint_key",
  "message_zh": "找不到藍圖 'unknown_bp'，有效的藍圖為：adalight, switch_trigger_lights, ...",
  "message_en": "Blueprint 'unknown_bp' not found. Valid blueprints: adalight, switch_trigger_lights, ..."
}
```

Common error codes:
- `invalid_blueprint_key`: Blueprint key doesn't exist
- `instance_not_found`: Entity ID doesn't exist or isn't a WOOW instance
- `missing_required_input`: Required parameters not provided
- `invalid_input_value`: Parameter value out of valid range
- `create_failed`: HA API rejected the creation request
- `update_failed`: HA API rejected the update request
