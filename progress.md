# Progress Log: Services Implementation

## Session: 2026-05-15

### Timeline
- Started: Services design and planning complete
- Design docs created: `docs/plans/2026-05-15-services-design.md`, `docs/plans/2026-05-15-ai-service-guide.md`
- 10 services designed: list_blueprints, get_blueprint_detail, list_instances, get_instance_detail, create_instance, update_instance, delete_instance, toggle_instance, recommend_blueprint, get_system_status

### Implementation Completed
- Phase 1.1: Restructured blueprints/ into automation/ and script/ subdirs
- Phase 1.2: Updated const.py with domain fields + 2 script blueprints
- Phase 1.3: Updated __init__.py with dual-domain deployment + service registration
- Phase 2.1: Created blueprint_parser.py with custom YAML loader for !input tags
- Phase 2.2: Created services.yaml with all 10 service schemas
- Phase 2.3+3+4: Created services.py with all 10 handlers
- Phase 5: Updated translations (strings.json, en.json, zh-Hant.json)
- Phase 6: Deployed to config/ and tested on live HA

### Bug Fixes During Testing
1. `yaml.safe_load()` → custom `_BlueprintLoader` for !input tags
2. `state.attributes.get("blueprint_path")` doesn't exist in HA → rewrote instance lookup to read automations.yaml/scripts.yaml directly
3. `_find_woow_instances` renamed to `_build_woow_instances` but get_system_status still referenced old name → fixed
4. `get_instance_detail` used state attributes for blueprint_path → switched to config index

### Test Results (All 10 Services PASS)
| Service | Status | Notes |
|---------|--------|-------|
| list_blueprints | PASS | 20 blueprints, 6 categories |
| get_blueprint_detail | PASS | 28 inputs parsed for adalight |
| list_instances | PASS | 21 instances (19 auto + 2 script) |
| get_instance_detail | PASS | Full current_values with blueprint_key |
| create_instance | PASS | Auto + script creation verified |
| update_instance | PASS | brightness_morning 100→80→100 |
| delete_instance | PASS | Create+delete lifecycle verified |
| toggle_instance | PASS | Enable/disable confirmed |
| recommend_blueprint | PASS | Keyword matching works |
| get_system_status | PASS | Correct counts for both domains |
