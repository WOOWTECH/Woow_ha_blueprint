# Findings: Services Implementation

## Infrastructure Gaps Found
1. Script blueprints (light_loop, scene_loop) exist only in `config/blueprints/script/woowtech/` — NOT in source directory
2. `__init__.py` only deploys to `blueprints/automation/woowtech/` — script path missing
3. `const.py` has no script category or script blueprint metadata
4. No `"domain"` field on existing BLUEPRINT_META entries — need to add `"domain": "automation"`
5. No services registered at all currently — need services.yaml, services.py, blueprint_parser.py

## HA Service API Notes
- Services with response data use `SupportsResponse.ONLY` in HA 2024.8+
- Service handlers receive `ServiceCall` object with `call.data` for parameters
- Response returned via `return {"key": "value"}` from handler
- services.yaml defines schema; strings.json/translations define descriptions
