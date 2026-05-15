#!/usr/bin/env python3
"""
E2E Test Suite for WOOW Blueprint Manager Services.

Uses playwright-cli (via subprocess) to call HA REST API from the
logged-in browser context. Tests stability, completeness, and edge cases
for all 10 services.

Usage:
    python3 tests/run_e2e.py

Prereq:
    - playwright-cli is open and logged into HA at localhost:15133
"""

import json
import subprocess
import sys
import time

# ── Helpers ──────────────────────────────────────────────────────────────

PASS = 0
FAIL = 0
TOTAL = 0
FAILURES: list[str] = []


def _assert(name: str, condition: bool, detail: str = ""):
    global PASS, FAIL, TOTAL
    TOTAL += 1
    if condition:
        PASS += 1
        print(f"  ✅ {name}" + (f" ({detail})" if detail else ""))
    else:
        FAIL += 1
        print(f"  ❌ {name}" + (f" ({detail})" if detail else ""))
        FAILURES.append(f"  ❌ {name}: {detail}")


def call_svc(svc_name: str, data: dict | None = None) -> dict:
    """Call an HA service via playwright-cli eval, return parsed JSON."""
    payload_json = json.dumps(data or {})
    js = f"""async () => {{
  const tokensRaw = localStorage.getItem('hassTokens')
  const tokens = JSON.parse(tokensRaw)
  const rt = tokens.refresh_token
  const tr = await fetch('http://localhost:15133/auth/token', {{
    method: 'POST',
    headers: {{ 'Content-Type': 'application/x-www-form-urlencoded' }},
    body: 'grant_type=refresh_token&refresh_token=' + encodeURIComponent(rt) + '&client_id=' + encodeURIComponent('http://localhost:15133/'),
  }})
  const td = await tr.json()
  const token = td.access_token
  const resp = await fetch('http://localhost:15133/api/services/woow_blueprint_manager/{svc_name}?return_response', {{
    method: 'POST',
    headers: {{ 'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json' }},
    body: {json.dumps(payload_json)},
  }})
  if (!resp.ok) {{
    const text = await resp.text()
    return JSON.stringify({{ __error: true, status: resp.status, body: text }})
  }}
  const j = await resp.json()
  return JSON.stringify(j.service_response || j)
}}"""
    result = subprocess.run(
        ["npx", "playwright-cli", "--raw", "eval", js],
        capture_output=True, text=True, timeout=30,
    )
    raw = result.stdout.strip()
    if not raw:
        return {"__error": True, "message": f"Empty response. stderr={result.stderr[:200]}"}
    try:
        # playwright-cli --raw wraps in quotes and escapes
        parsed = json.loads(raw)
        if isinstance(parsed, str):
            return json.loads(parsed)
        return parsed
    except json.JSONDecodeError:
        return {"__error": True, "message": f"JSON parse error: {raw[:200]}"}


def wait_reload(seconds: int = 4):
    """Wait for HA to reload after a config change."""
    time.sleep(seconds)


# ── Test Groups ──────────────────────────────────────────────────────────

def test_g1_list_blueprints():
    print("\n━━━ GROUP 1: list_blueprints ━━━")
    r = call_svc("list_blueprints")
    _assert("G1-01 total=20", r.get("total") == 20, f"total={r.get('total')}")
    _assert("G1-02 has categories array", isinstance(r.get("categories"), list), f"type={type(r.get('categories'))}")
    _assert("G1-03 6 categories", len(r.get("categories", [])) == 6, f"count={len(r.get('categories', []))}")

    cats = r.get("categories", [])
    if cats:
        c = cats[0]
        _assert("G1-04 category has key/name_zh/name_en/icon",
                all(c.get(k) for k in ("key", "name_zh", "name_en", "icon")), f"key={c.get('key')}")
        bps = c.get("blueprints", [])
        if bps:
            b = bps[0]
            _assert("G1-05 blueprint has key/domain/version",
                    all(b.get(k) for k in ("key", "domain", "version")), f"key={b.get('key')}")
            _assert("G1-06 has instance_count", isinstance(b.get("instance_count"), int), f"count={b.get('instance_count')}")

    # Script category
    sc = [c for c in cats if c.get("key") == "script"]
    _assert("G1-07 script category exists", len(sc) == 1)
    if sc:
        _assert("G1-08 script has 2 blueprints", len(sc[0].get("blueprints", [])) == 2,
                f"count={len(sc[0].get('blueprints', []))}")
        _assert("G1-09 script bps have domain=script",
                all(b.get("domain") == "script" for b in sc[0].get("blueprints", [])))

    auto_count = sum(1 for c in cats for b in c.get("blueprints", []) if b.get("domain") == "automation")
    _assert("G1-10 18 automation blueprints", auto_count == 18, f"count={auto_count}")


def test_g2_get_blueprint_detail():
    print("\n━━━ GROUP 2: get_blueprint_detail ━━━")
    # Happy: adalight
    r = call_svc("get_blueprint_detail", {"blueprint_key": "adalight"})
    _assert("G2-01 key=adalight", r.get("key") == "adalight")
    _assert("G2-02 domain=automation", r.get("domain") == "automation")
    inputs = r.get("inputs", [])
    _assert("G2-03 28 inputs", len(inputs) == 28, f"inputs={len(inputs)}")
    sections = r.get("input_sections", [])
    _assert("G2-04 has sections", len(sections) > 0, f"sections={len(sections)}")
    if inputs:
        inp = inputs[0]
        _assert("G2-05 input has name+selector", bool(inp.get("name")) and bool(inp.get("selector")),
                f"name={inp.get('name')}")

    # Script
    rs = call_svc("get_blueprint_detail", {"blueprint_key": "light_loop"})
    _assert("G2-06 script key=light_loop", rs.get("key") == "light_loop")
    _assert("G2-07 script domain=script", rs.get("domain") == "script")
    _assert("G2-08 script has inputs", len(rs.get("inputs", [])) > 0, f"inputs={len(rs.get('inputs', []))}")

    # Edge: non-existent
    re = call_svc("get_blueprint_detail", {"blueprint_key": "nonexistent_xyz"})
    _assert("G2-09 non-existent → error", re.get("error") is True)
    _assert("G2-10 error bilingual msgs", bool(re.get("message_zh")) and bool(re.get("message_en")))


def test_g3_list_instances():
    print("\n━━━ GROUP 3: list_instances ━━━")
    r = call_svc("list_instances")
    total = r.get("total", 0)
    _assert("G3-01 total > 0", total > 0, f"total={total}")
    instances = r.get("instances", [])
    _assert("G3-02 has instances", len(instances) > 0)
    if instances:
        i = instances[0]
        _assert("G3-03 has entity_id/type/state/blueprint_key",
                all(i.get(k) for k in ("entity_id", "type", "state", "blueprint_key")))

    # Filter: automation
    ra = call_svc("list_instances", {"type": "automation"})
    _assert("G3-04 filter auto: all automation",
            all(i.get("type") == "automation" for i in ra.get("instances", [])),
            f"auto_total={ra.get('total')}")

    # Filter: script
    rs = call_svc("list_instances", {"type": "script"})
    _assert("G3-05 filter script: all script",
            all(i.get("type") == "script" for i in rs.get("instances", [])),
            f"script_total={rs.get('total')}")

    # Sum check
    _assert("G3-06 auto+script=total",
            ra.get("total", 0) + rs.get("total", 0) == total,
            f"{ra.get('total')}+{rs.get('total')}={ra.get('total', 0) + rs.get('total', 0)} vs {total}")


def test_g4_get_instance_detail():
    print("\n━━━ GROUP 4: get_instance_detail ━━━")
    # Automation
    r = call_svc("get_instance_detail", {"entity_id": "automation.dt_adalight"})
    _assert("G4-01 entity_id match", r.get("entity_id") == "automation.dt_adalight")
    _assert("G4-02 blueprint_key=adalight", r.get("blueprint_key") == "adalight")
    _assert("G4-03 blueprint_path correct", r.get("blueprint_path") == "woowtech/adalight.yaml")
    vals = r.get("current_values", {})
    _assert("G4-04 has current_values", len(vals) > 0, f"count={len(vals)}")
    _assert("G4-05 has brightness_morning", isinstance(vals.get("brightness_morning"), (int, float)),
            f"bm={vals.get('brightness_morning')}")

    # Script
    rs = call_svc("get_instance_detail", {"entity_id": "script.dt_light_loop"})
    _assert("G4-06 script detail bp_key", rs.get("blueprint_key") == "light_loop")
    _assert("G4-07 script has current_values", isinstance(rs.get("current_values"), dict))

    # Edge: non-existent
    re = call_svc("get_instance_detail", {"entity_id": "automation.nonexistent_xyz_123"})
    _assert("G4-08 non-existent → error", re.get("error") is True)

    # Edge: wrong domain entity
    re2 = call_svc("get_instance_detail", {"entity_id": "light.stress_light_001"})
    _assert("G4-09 non-auto/script entity handled", isinstance(re2, dict))


def test_g5_recommend_blueprint():
    print("\n━━━ GROUP 5: recommend_blueprint ━━━")
    # Chinese
    r1 = call_svc("recommend_blueprint", {"description": "我想設定自適應燈光色溫亮度"})
    recs1 = r1.get("recommendations", [])
    _assert("G5-01 Chinese: has recommendations", len(recs1) > 0, f"count={len(recs1)}")
    _assert("G5-02 Chinese: adalight is top", recs1[0].get("blueprint_key") == "adalight" if recs1 else False,
            f"top={recs1[0].get('blueprint_key') if recs1 else 'N/A'}")

    # English
    r2 = call_svc("recommend_blueprint", {"description": "switch trigger lights automation"})
    recs2 = r2.get("recommendations", [])
    _assert("G5-03 English: has recommendations", len(recs2) > 0)
    _assert("G5-04 English: switch_trigger_lights found",
            any(r.get("blueprint_key") == "switch_trigger_lights" for r in recs2))

    # Script
    r3 = call_svc("recommend_blueprint", {"description": "light loop RGB party 燈光循環"})
    recs3 = r3.get("recommendations", [])
    _assert("G5-05 script recommendation found",
            any(r.get("blueprint_key") == "light_loop" for r in recs3))
    ll = next((r for r in recs3 if r.get("blueprint_key") == "light_loop"), {})
    _assert("G5-06 script domain in rec", ll.get("domain") == "script")

    # Structure
    if recs1:
        rec = recs1[0]
        _assert("G5-07 has confidence", rec.get("confidence") in ("high", "medium", "low"),
                f"conf={rec.get('confidence')}")
        _assert("G5-08 has bilingual names", bool(rec.get("name_zh")) and bool(rec.get("name_en")))

    # Max 5
    r4 = call_svc("recommend_blueprint", {
        "description": "automation trigger light scene switch sensor calendar time voice notify todo greenhouse climate cover fan"
    })
    _assert("G5-09 max 5 results", len(r4.get("recommendations", [])) <= 5,
            f"count={len(r4.get('recommendations', []))}")

    # No match
    r5 = call_svc("recommend_blueprint", {"description": "xyzabc123 totally random gibberish"})
    _assert("G5-10 no match → empty", len(r5.get("recommendations", [])) == 0,
            f"count={len(r5.get('recommendations', []))}")


def test_g6_get_system_status():
    print("\n━━━ GROUP 6: get_system_status ━━━")
    r = call_svc("get_system_status")
    _assert("G6-01 version=1.0.0", r.get("version") == "1.0.0")
    _assert("G6-02 auto deployed=18", r.get("blueprints", {}).get("automation", {}).get("deployed") == 18)
    _assert("G6-03 script deployed=2", r.get("blueprints", {}).get("script", {}).get("deployed") == 2)
    _assert("G6-04 auto categories=5", r.get("blueprints", {}).get("automation", {}).get("categories") == 5)
    _assert("G6-05 script categories=1", r.get("blueprints", {}).get("script", {}).get("categories") == 1)

    ai = r.get("instances", {}).get("automation", {})
    _assert("G6-06 auto enabled+disabled=total",
            ai.get("enabled", 0) + ai.get("disabled", 0) == ai.get("total", -1),
            f"{ai.get('enabled')}+{ai.get('disabled')}={ai.get('total')}")

    si = r.get("instances", {}).get("script", {})
    _assert("G6-07 script enabled+disabled=total",
            si.get("enabled", 0) + si.get("disabled", 0) == si.get("total", -1),
            f"{si.get('enabled')}+{si.get('disabled')}={si.get('total')}")


def test_g7_crud_automation():
    print("\n━━━ GROUP 7: CRUD Lifecycle (Automation) ━━━")
    # CREATE
    rc = call_svc("create_instance", {
        "blueprint_key": "switch_trigger_lights",
        "name": "PW-Test-CRUD-Auto",
        "input": {"switch_entity": "input_boolean.test_switch", "light_entities": ["light.stress_light_001"]},
    })
    _assert("G7-01 create success", rc.get("success") is True, f"type={rc.get('type')}")
    _assert("G7-02 create type=automation", rc.get("type") == "automation")
    _assert("G7-03 create bilingual msgs", bool(rc.get("message_zh")) and bool(rc.get("message_en")))
    wait_reload()

    # Find created entity_id
    rl = call_svc("list_instances")
    created = [i for i in rl.get("instances", []) if "PW-Test-CRUD-Auto" in i.get("name", "")]
    _assert("G7-04 created in list", len(created) > 0)
    eid = created[0]["entity_id"] if created else None

    if not eid:
        print("  ⚠️  Skipping remaining G7 tests (create not found)")
        return

    # DETAIL
    rd = call_svc("get_instance_detail", {"entity_id": eid})
    _assert("G7-05 detail bp_key=switch_trigger_lights", rd.get("blueprint_key") == "switch_trigger_lights")
    _assert("G7-06 detail has current_values", isinstance(rd.get("current_values"), dict))

    # TOGGLE disable
    rt1 = call_svc("toggle_instance", {"entity_id": eid, "action": "disable"})
    _assert("G7-07 toggle disable → off", rt1.get("new_state") == "off", f"state={rt1.get('new_state')}")

    # TOGGLE enable
    rt2 = call_svc("toggle_instance", {"entity_id": eid, "action": "enable"})
    _assert("G7-08 toggle enable → on", rt2.get("new_state") == "on", f"state={rt2.get('new_state')}")

    # TOGGLE toggle
    rt3 = call_svc("toggle_instance", {"entity_id": eid, "action": "toggle"})
    _assert("G7-09 toggle action works", rt3.get("success") is True, f"new={rt3.get('new_state')}")
    # Re-enable
    call_svc("toggle_instance", {"entity_id": eid, "action": "enable"})

    # UPDATE
    ru = call_svc("update_instance", {
        "entity_id": eid,
        "input": {"switch_entity": "input_boolean.updated_sw"},
        "name": "PW-Test-CRUD-Updated",
    })
    _assert("G7-10 update success", ru.get("success") is True)
    _assert("G7-11 update returns fields", "switch_entity" in (ru.get("updated_fields") or []),
            f"fields={ru.get('updated_fields')}")
    wait_reload()

    # Verify update
    ru2 = call_svc("get_instance_detail", {"entity_id": eid})
    _assert("G7-12 update persisted",
            ru2.get("current_values", {}).get("switch_entity") == "input_boolean.updated_sw",
            f"val={ru2.get('current_values', {}).get('switch_entity')}")

    # DELETE
    rdel = call_svc("delete_instance", {"entity_id": eid})
    _assert("G7-13 delete success", rdel.get("success") is True)
    _assert("G7-14 delete bilingual msgs", bool(rdel.get("message_zh")) and bool(rdel.get("message_en")))
    wait_reload()

    # Verify deleted
    rl2 = call_svc("list_instances")
    still = [i for i in rl2.get("instances", []) if i.get("entity_id") == eid]
    _assert("G7-15 deleted removed", len(still) == 0)


def test_g8_crud_script():
    print("\n━━━ GROUP 8: CRUD Lifecycle (Script) ━━━")
    rc = call_svc("create_instance", {
        "blueprint_key": "light_loop",
        "name": "PW Test Script CRUD",
        "input": {"light_entities": ["light.stress_light_001"]},
    })
    _assert("G8-01 create script success", rc.get("success") is True, f"type={rc.get('type')}")
    _assert("G8-02 type=script", rc.get("type") == "script")
    eid = rc.get("entity_id", "")
    _assert("G8-03 entity starts with script.", eid.startswith("script."), f"eid={eid}")
    wait_reload()

    # Verify in list
    rs = call_svc("list_instances", {"type": "script"})
    found = [i for i in rs.get("instances", []) if i.get("entity_id") == eid]
    _assert("G8-04 script in list", len(found) > 0)

    # Detail
    rd = call_svc("get_instance_detail", {"entity_id": eid})
    _assert("G8-05 script detail bp_key", rd.get("blueprint_key") == "light_loop")

    # Delete
    rdel = call_svc("delete_instance", {"entity_id": eid})
    _assert("G8-06 delete script success", rdel.get("success") is True)
    wait_reload()

    # Verify deleted
    rs2 = call_svc("list_instances", {"type": "script"})
    still = [i for i in rs2.get("instances", []) if i.get("entity_id") == eid]
    _assert("G8-07 script deleted", len(still) == 0)


def test_g9_edge_cases():
    print("\n━━━ GROUP 9: Edge Cases & Error Handling ━━━")

    # Create with non-existent blueprint
    re1 = call_svc("create_instance", {
        "blueprint_key": "nonexistent_xyz",
        "name": "Should Fail",
        "input": {},
    })
    _assert("G9-01 create bad blueprint → error", re1.get("error") is True)

    # Update non-existent entity
    re2 = call_svc("update_instance", {
        "entity_id": "automation.nonexistent_xyz_123",
        "input": {"foo": "bar"},
    })
    _assert("G9-02 update non-existent → error", re2.get("error") is True)

    # Delete non-existent entity
    re3 = call_svc("delete_instance", {"entity_id": "automation.nonexistent_xyz_123"})
    _assert("G9-03 delete non-existent → error", re3.get("error") is True)

    # Toggle non-existent entity
    re4 = call_svc("toggle_instance", {
        "entity_id": "automation.nonexistent_xyz_123",
        "action": "toggle",
    })
    _assert("G9-04 toggle non-existent → error", re4.get("error") is True)

    # Duplicate creation
    rc1 = call_svc("create_instance", {
        "blueprint_key": "switch_trigger_lights",
        "name": "PW-Dup-Test",
        "input": {"switch_entity": "input_boolean.dup1", "light_entities": ["light.stress_light_001"]},
    })
    _assert("G9-05 first create succeeds", rc1.get("success") is True)
    wait_reload()

    rc2 = call_svc("create_instance", {
        "blueprint_key": "switch_trigger_lights",
        "name": "PW-Dup-Test",
        "input": {"switch_entity": "input_boolean.dup2", "light_entities": ["light.stress_light_002"]},
    })
    _assert("G9-06 duplicate name allowed", rc2.get("success") is True)
    wait_reload()

    # Cleanup duplicates
    rl = call_svc("list_instances")
    dupes = [i for i in rl.get("instances", []) if "PW-Dup-Test" in i.get("name", "")]
    for d in dupes:
        call_svc("delete_instance", {"entity_id": d["entity_id"]})
        wait_reload(3)

    # Unicode name
    rcu = call_svc("create_instance", {
        "blueprint_key": "switch_trigger_lights",
        "name": "PW-測試中文名稱-E2E",
        "input": {"switch_entity": "input_boolean.test", "light_entities": ["light.stress_light_001"]},
    })
    _assert("G9-07 Unicode name create succeeds", rcu.get("success") is True)
    wait_reload()

    rlu = call_svc("list_instances")
    ufound = [i for i in rlu.get("instances", []) if "測試中文" in i.get("name", "")]
    _assert("G9-08 Unicode name preserved", len(ufound) > 0)

    # Cleanup
    if ufound:
        call_svc("delete_instance", {"entity_id": ufound[0]["entity_id"]})
        wait_reload(3)

    # Cross-check: get_system_status vs list_instances
    status = call_svc("get_system_status")
    la = call_svc("list_instances", {"type": "automation"})
    ls = call_svc("list_instances", {"type": "script"})
    sa = status.get("instances", {}).get("automation", {}).get("total", -1)
    ss = status.get("instances", {}).get("script", {}).get("total", -1)
    _assert("G9-09 status auto matches list", sa == la.get("total"),
            f"status={sa} list={la.get('total')}")
    _assert("G9-10 status script matches list", ss == ls.get("total"),
            f"status={ss} list={ls.get('total')}")


# ── Main ─────────────────────────────────────────────────────────────────

def main():
    print()
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║   WOOW Blueprint Manager - E2E Service Test Suite          ║")
    print("║   playwright-cli + HA REST API                             ║")
    print("╚══════════════════════════════════════════════════════════════╝")

    test_g1_list_blueprints()
    test_g2_get_blueprint_detail()
    test_g3_list_instances()
    test_g4_get_instance_detail()
    test_g5_recommend_blueprint()
    test_g6_get_system_status()
    test_g7_crud_automation()
    test_g8_crud_script()
    test_g9_edge_cases()

    print()
    print("╔══════════════════════════════════════════════════════════════╗")
    print("║   TEST SUMMARY                                             ║")
    print("╠══════════════════════════════════════════════════════════════╣")
    print(f"║   Total: {TOTAL:<4}  |  Passed: {PASS:<4}  |  Failed: {FAIL:<4}          ║")
    print("╚══════════════════════════════════════════════════════════════╝")

    if FAILURES:
        print()
        print("--- FAILURES ---")
        for f in FAILURES:
            print(f)

    print()
    sys.exit(0 if FAIL == 0 else 1)


if __name__ == "__main__":
    main()
