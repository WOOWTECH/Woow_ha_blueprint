# Task Plan: WOOW Blueprint Manager Services Implementation

## Goal
Implement 10 HA services for the woow_blueprint_manager integration, enabling AI assistants to manage blueprints, automations, and scripts via hass.services.call().

## Design Docs
- `docs/plans/2026-05-15-services-design.md`
- `docs/plans/2026-05-15-ai-service-guide.md`

---

## Phase 1: Infrastructure Fixes [status: pending]

### 1.1 Restructure blueprint source directory
- Create `blueprints/automation/` and `blueprints/script/` subdirs
- Move 18 automation YAMLs into `blueprints/automation/`
- Copy 2 script YAMLs from `config/blueprints/script/woowtech/` into `blueprints/script/`

### 1.2 Update const.py
- Add `"domain": "automation"` to all 18 existing BLUEPRINT_META entries
- Add `"script"` category to CATEGORIES
- Add `light_loop` and `scene_loop` to BLUEPRINT_META with `"domain": "script"`

### 1.3 Update __init__.py deployment logic
- Change BLUEPRINTS_SOURCE to handle both automation/ and script/ subdirs
- Deploy to both `config/blueprints/automation/woowtech/` and `config/blueprints/script/woowtech/`
- Add service registration call

---

## Phase 2: Core Service Files [status: pending]

### 2.1 Create blueprint_parser.py
- Parse blueprint YAML `input:` sections at runtime
- Handle nested input sections (collapsed groups)
- Return structured list: key, name, description, selector, default

### 2.2 Create services.yaml
- All 10 service schemas with HA-compatible field definitions

### 2.3 Create services.py
- async_register_services(hass) registration function
- 10 handler functions using SupportsResponse.ONLY

---

## Phase 3: Implement Read Services (6) [status: pending]
- list_blueprints — read from CATEGORIES + BLUEPRINT_META + count instances
- get_blueprint_detail — parse YAML at runtime via blueprint_parser
- list_instances — scan hass.states for woowtech automations/scripts
- get_instance_detail — read config via REST API
- recommend_blueprint — keyword matching against descriptions
- get_system_status — aggregate counts

---

## Phase 4: Implement Write Services (4) [status: pending]
- create_instance — POST to HA config API
- update_instance — GET config, merge input, PUT back
- delete_instance — DELETE via HA config API
- toggle_instance — call automation.toggle / automation.turn_on / turn_off

---

## Phase 5: Translations [status: pending]
- Update strings.json with service descriptions
- Update translations/en.json
- Update translations/zh-Hant.json

---

## Phase 6: Deploy & Test [status: pending]
- Copy all files to config/custom_components/
- Restart HA container
- Test each service via developer tools / API
- Verify JSON response format

---

## Errors Encountered
| Error | Attempt | Resolution |
|-------|---------|------------|

## Files Created/Modified
| File | Action | Phase |
|------|--------|-------|
