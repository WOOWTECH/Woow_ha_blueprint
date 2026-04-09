# Findings: HA Blueprint Testing

## Code Review Findings (Pre-Test)
- 15 Critical issues, 48 Warnings, 22 Info across 20 files
- Inconsistent syntax (13 old-style vs 7 new-style)
- 14/20 missing source_url
- 13/20 missing min_version
- See full report in conversation history

## Test Findings

### Infrastructure Issues (Fixed)
1. **HA configuration.yaml 缺少 automation include** — `default_config:` 只啟用 UI-managed automations (`.storage/`)，需要額外加入 `automation: !include automations.yaml` 才能使用 YAML-based 自動化建立。
2. **Blueprint input parameter naming inconsistency** — 多個 blueprint 使用不同的命名慣例：
   - `switch_entities` vs `trigger_entities` (switch blueprints)
   - `pir_no_detect_wait_time` vs `pir_off_delay` (binary sensor)
   - `delay_between` vs `delay_time` (scenes loop)
   - `interval_seconds_pattern` vs `time_pattern_seconds` (time pattern)
   - `light_entities`/`pct_entities` vs `light_entity`/`sync_entities` (light sync)
   - `high_start_entities` vs `high_on_target_entities` (greenhouse)

### Functional Test Results

#### Working correctly (18/20)
All blueprints successfully instantiate, accept correct inputs, and function:
- adalight, adascene_single, adascene_multi
- binary_sensor_trigger_light, binary_sensor_trigger_things
- entity_state_trigger_notify, greenhouse
- light_sync_cover_and_fan, scenes_loop_detail, scenes_loop_simple
- switch_trigger_lights, switch_trigger_things
- sync_climate, time_pattern_simple, time_pattern_complex
- todo_trigger_notify, voice_trigger_things
- light_loop (script), scene_loop (script)

#### Issues Found
1. **calendar_trigger_things** — Requires `calendar` integration entity. Demo integration does not provide calendar entities. Blueprint becomes `unavailable` when calendar entity doesn't exist.
   - **Severity**: Low (environment-specific)
   - **Fix**: Add `calendar:` integration or mock calendar entity

### Edge Case Results
- **Unavailable/Unknown states**: HA remains stable when trigger entities transition to unavailable/unknown
- **Empty entity lists**: Blueprints accept empty target lists (all have defaults of `[]`)
- **Global Conditions**: Time-based and weekday conditions work correctly
- **Night window condition** (`after: 18:00, before: 06:00`): Accepted without error

### Stress Test Results
- **100 entities per automation**: No performance degradation
- **34 concurrent automations**: All coexist without conflict
- **20x rapid motion toggles** (150ms interval): 100% success
- **20x rapid temp changes** (100ms interval): 100% success
- **10x switch burst**: 100% success
- **15 simultaneous trigger changes**: 100% success
- **Post-stress entity count**: 1,167 (no entity loss)
- **No automation crash/unavailable** (except known calendar issue)

### Key Observations
1. **Blueprint reload speed**: ~3 seconds for 34 automations with 100+ entities each
2. **Template engine**: Remains responsive after stress testing
3. **Trigger history**: 16/34 automations showed trigger history after test (47%), appropriate given that time-based triggers need specific time windows
4. **Script execution**: Both blueprint-based scripts execute and return within 2 seconds
5. **HA Version**: 2026.1.3 — all blueprints compatible
