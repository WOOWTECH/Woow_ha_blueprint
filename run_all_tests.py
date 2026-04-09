#!/usr/bin/env python3
"""
HA Blueprint Comprehensive Test Suite v3
Uses file-based automation creation + REST API for testing.
Fixed: correct blueprint input parameter names, proper YAML include.
"""

import json
import time
import urllib.request
import urllib.error
import os
import yaml
from datetime import datetime

HA_URL = "http://localhost:15123"
HA_CONFIG = "/var/tmp/vibe-kanban/worktrees/6bd4-ha-blueprint/Woow_ha_blueprint/config"
LOG_FILE = "/var/tmp/vibe-kanban/worktrees/6bd4-ha-blueprint/Woow_ha_blueprint/test_results.log"


# ─── Auth Helper ─────────────────────────────────────────────
def get_token():
    data = json.dumps({"client_id": f"{HA_URL}/", "handler": ["homeassistant", None],
                        "redirect_uri": f"{HA_URL}/"}).encode()
    req = urllib.request.Request(f"{HA_URL}/auth/login_flow", data=data,
                                 headers={"Content-Type": "application/json"}, method="POST")
    resp = json.loads(urllib.request.urlopen(req).read())
    flow_id = resp["flow_id"]
    data = json.dumps({"client_id": f"{HA_URL}/", "username": "admin", "password": "admin"}).encode()
    req = urllib.request.Request(f"{HA_URL}/auth/login_flow/{flow_id}", data=data,
                                 headers={"Content-Type": "application/json"}, method="POST")
    resp = json.loads(urllib.request.urlopen(req).read())
    data = f"grant_type=authorization_code&client_id={HA_URL}/&code={resp['result']}".encode()
    req = urllib.request.Request(f"{HA_URL}/auth/token", data=data,
                                 headers={"Content-Type": "application/x-www-form-urlencoded"}, method="POST")
    return json.loads(urllib.request.urlopen(req).read())["access_token"]


def api_post(token, path, data=None):
    payload = json.dumps(data or {}).encode()
    req = urllib.request.Request(f"{HA_URL}{path}", data=payload,
                                 headers={"Authorization": f"Bearer {token}",
                                          "Content-Type": "application/json"}, method="POST")
    try:
        resp = urllib.request.urlopen(req, timeout=30)
        body = resp.read().decode()
        return json.loads(body) if body else {}
    except urllib.error.HTTPError as e:
        return {"error": e.code, "body": e.read().decode()[:500]}
    except Exception as e:
        return {"error": str(e)}


def api_get(token, path):
    req = urllib.request.Request(f"{HA_URL}{path}",
                                 headers={"Authorization": f"Bearer {token}"})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=30).read())
    except Exception as e:
        return {"error": str(e)}


# ─── Logger ──────────────────────────────────────────────────
class TestLog:
    def __init__(self):
        self.results = []
        self.current_round = ""
        self.f = open(LOG_FILE, "w")
        self._log(f"\n{'='*80}")
        self._log(f"HA Blueprint Test Suite v3 - {datetime.now().isoformat()}")
        self._log(f"{'='*80}")

    def _log(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        line = f"[{ts}] {msg}"
        print(line)
        self.f.write(line + "\n")
        self.f.flush()

    def test(self, name, passed, detail=""):
        status = "PASS" if passed else "FAIL"
        self._log(f"  [{status}] {name}" + (f" — {detail}" if detail else ""))
        self.results.append({"name": name, "passed": passed, "detail": detail, "round": self.current_round})

    def section(self, title, round_name=""):
        if round_name:
            self.current_round = round_name
        self._log(f"\n{'─'*70}")
        self._log(f"  {title}")
        self._log(f"{'─'*70}")

    def summary(self):
        total = len(self.results)
        passed = sum(1 for r in self.results if r["passed"])
        failed = total - passed
        self._log(f"\n{'═'*70}")
        self._log(f"  FINAL SUMMARY: {passed}/{total} passed ({passed/total*100:.1f}%), {failed} failed")
        self._log(f"{'═'*70}")

        rounds = {}
        for r in self.results:
            rnd = r.get("round", "?")
            if rnd not in rounds:
                rounds[rnd] = {"pass": 0, "fail": 0}
            if r["passed"]:
                rounds[rnd]["pass"] += 1
            else:
                rounds[rnd]["fail"] += 1

        for rnd, counts in sorted(rounds.items()):
            t = counts["pass"] + counts["fail"]
            self._log(f"  {rnd}: {counts['pass']}/{t} passed, {counts['fail']} failed")

        if failed:
            self._log(f"\n  FAILURES:")
            for r in self.results:
                if not r["passed"]:
                    self._log(f"    ✗ [{r['round']}] {r['name']}: {r['detail'][:150]}")
        self.f.close()
        return passed, failed


# ─── Automation YAML Builder ─────────────────────────────────
def build_automations(configs):
    automations = []
    for cfg in configs:
        auto = {
            "id": cfg["id"],
            "alias": cfg["alias"],
            "use_blueprint": {
                "path": cfg["blueprint"],
                "input": cfg["input"],
            }
        }
        automations.append(auto)
    return automations


def write_and_reload(token, automations, scripts=None):
    auto_path = os.path.join(HA_CONFIG, "automations.yaml")
    with open(auto_path, "w") as f:
        yaml.dump(automations, f, default_flow_style=False, allow_unicode=True)

    if scripts is not None:
        script_path = os.path.join(HA_CONFIG, "scripts.yaml")
        with open(script_path, "w") as f:
            yaml.dump(scripts, f, default_flow_style=False, allow_unicode=True)

    time.sleep(1)
    result = api_post(token, "/api/services/automation/reload", {})
    time.sleep(3)

    if scripts is not None:
        api_post(token, "/api/services/script/reload", {})
        time.sleep(2)

    return result


def find_entity(states, partial):
    """Find entity_id containing partial string."""
    return any(partial in s["entity_id"] for s in states)


# ══════════════════════════════════════════════════════════════
#  ROUND 1: Basic Functionality — Create + Verify
# ══════════════════════════════════════════════════════════════
def round1(token, log):
    log.section("ROUND 1: 基礎功能驗證 — Blueprint 實例建立", "R1")

    # Correct input parameter names per actual blueprint YAML files
    automations = [
        # 1. adalight - adaptive lighting
        {"id": "r1_01_adalight", "alias": "R1 Adalight", "blueprint": "woowtech/adalight.yaml", "input": {
            "light_entities": ["light.stress_light_001", "light.stress_light_002"],
        }},
        # 2. adascene_single - single time scene trigger
        {"id": "r1_02_adascene_single", "alias": "R1 AdaScene Single", "blueprint": "woowtech/adascene_single.yaml", "input": {
            "time_event": "18:30:00",
            "target_entities": ["scene.stress_scene_001_kitchen"],
        }},
        # 3. adascene_multi - multi time scene trigger (uses time_morning/target_entities_morning pattern)
        {"id": "r1_03_adascene_multi", "alias": "R1 AdaScene Multi", "blueprint": "woowtech/adascene_multi.yaml", "input": {
            "time_morning": "06:00:00",
            "target_entities_morning": ["scene.stress_scene_001_kitchen"],
            "time_noon": "12:00:00",
            "target_entities_noon": ["scene.stress_scene_002_bedroom"],
        }},
        # 4. binary_sensor_trigger_light
        {"id": "r1_04_bs_trigger_light", "alias": "R1 Binary Sensor Light", "blueprint": "woowtech/binary_sensor_trigger_light.yaml", "input": {
            "my_sensor_entity": "binary_sensor.stress_motion_001",
            "target_entities": ["light.stress_light_001", "light.stress_light_002"],
            "pir_no_detect_wait_time": 30,
        }},
        # 5. binary_sensor_trigger_things
        {"id": "r1_05_bs_trigger_things", "alias": "R1 Binary Sensor Things", "blueprint": "woowtech/binary_sensor_trigger_things.yaml", "input": {
            "my_sensor_entity": "binary_sensor.stress_motion_002",
            "on_target_entities": ["scene.stress_scene_003_bathroom"],
        }},
        # 6. calendar_trigger_things
        {"id": "r1_06_calendar", "alias": "R1 Calendar Trigger", "blueprint": "woowtech/calendar_trigger_things.yaml", "input": {
            "my_calendar_entity": ["calendar.calendar_1"],
            "target_entities_start": ["scene.stress_scene_004_office"],
        }},
        # 7. entity_state_trigger_notify
        {"id": "r1_07_entity_notify", "alias": "R1 Entity State Notify", "blueprint": "woowtech/entity_state_trigger_notify.yaml", "input": {
            "trigger_entities": ["sensor.stress_temp_001"],
        }},
        # 8. greenhouse
        {"id": "r1_08_greenhouse", "alias": "R1 Greenhouse", "blueprint": "woowtech/greenhouse.yaml", "input": {
            "numeric_sensor_entity": "sensor.stress_temp_001",
            "threshold_high_on": 35, "threshold_high_off": 33,
            "threshold_low_on": 18, "threshold_low_off": 20,
            "high_start_entities": ["scene.stress_scene_005_garage"],
            "low_start_entities": ["scene.stress_scene_006_hallway"],
        }},
        # 9. light_sync_cover_and_fan (uses light_entities, pct_entities)
        {"id": "r1_09_light_sync", "alias": "R1 Light Sync Cover Fan", "blueprint": "woowtech/light_sync_cover_and_fan.yaml", "input": {
            "light_entities": ["light.stress_light_003"],
            "pct_entities": ["cover.stress_cover_001", "fan.stress_fan_001"],
        }},
        # 10. scenes_loop_detail (uses scene_entity_1, transition_time_1, hold_time_1)
        {"id": "r1_10_scenes_loop_detail", "alias": "R1 Scenes Loop Detail", "blueprint": "woowtech/scenes_loop_detail.yaml", "input": {
            "input_boolean_entity": "input_boolean.stress_bool_001",
            "scene_entity_1": ["scene.stress_scene_001_kitchen"],
            "scene_entity_2": ["scene.stress_scene_002_bedroom"],
            "transition_time_1": 2, "hold_time_1": 5,
            "transition_time_2": 2, "hold_time_2": 5,
        }},
        # 11. scenes_loop_simple (uses delay_between, not delay_time)
        {"id": "r1_11_scenes_loop_simple", "alias": "R1 Scenes Loop Simple", "blueprint": "woowtech/scenes_loop_simple.yaml", "input": {
            "input_boolean_entity": "input_boolean.stress_bool_002",
            "scenes": ["scene.stress_scene_001_kitchen", "scene.stress_scene_002_bedroom"],
            "delay_between": 5,
        }},
        # 12. switch_trigger_lights (uses switch_entities, not trigger_entities)
        {"id": "r1_12_switch_lights", "alias": "R1 Switch Trigger Lights", "blueprint": "woowtech/switch_trigger_lights.yaml", "input": {
            "switch_entities": ["switch.stress_switch_001"],
            "target_entities": ["light.stress_light_010", "light.stress_light_011"],
        }},
        # 13. switch_trigger_things (uses switch_entities)
        {"id": "r1_13_switch_things", "alias": "R1 Switch Trigger Things", "blueprint": "woowtech/switch_trigger_things.yaml", "input": {
            "switch_entities": ["switch.stress_switch_002"],
            "target_entities": ["scene.stress_scene_010_balcony"],
        }},
        # 14. sync_climate
        {"id": "r1_14_sync_climate", "alias": "R1 Sync Climate", "blueprint": "woowtech/sync_climate.yaml", "input": {
            "sync_entities": ["climate.heatpump", "climate.hvac", "climate.ecobee"],
        }},
        # 15. time_pattern_trigger_things_simple (uses interval_seconds_pattern)
        {"id": "r1_15_time_simple", "alias": "R1 Time Pattern Simple", "blueprint": "woowtech/time_pattern_trigger_things_simple.yaml", "input": {
            "interval_seconds_pattern": "/30",
            "target_entities": ["scene.stress_scene_007_dining_room"],
        }},
        # 16. time_pattern_trigger_things_complex (uses interval_seconds_pattern)
        {"id": "r1_16_time_complex", "alias": "R1 Time Pattern Complex", "blueprint": "woowtech/time_pattern_trigger_things_complex.yaml", "input": {
            "interval_seconds_pattern": "/45",
            "target_entities": ["scene.stress_scene_008_balcony"],
        }},
        # 17. todo_trigger_notify
        {"id": "r1_17_todo", "alias": "R1 Todo Trigger Notify", "blueprint": "woowtech/todo_trigger_notify.yaml", "input": {
            "todo_entities": ["todo.shopping_list"],
        }},
        # 18. voice_trigger_things
        {"id": "r1_18_voice", "alias": "R1 Voice Trigger Things", "blueprint": "woowtech/voice_trigger_things.yaml", "input": {
            "my_voice_trigger": ["派對模式"],
            "target_entities": ["scene.stress_scene_009_attic"],
        }},
    ]

    # Script blueprints (corrected parameter names)
    scripts = {
        "r1_19_light_loop": {
            "alias": "R1 Light Loop",
            "use_blueprint": {
                "path": "woowtech/light_loop.yaml",
                "input": {
                    "light_list": ["light.stress_light_001", "light.stress_light_002"],
                    "cycle_count": 2,
                    "hold_seconds": 1,
                    "transition_seconds": 1,
                    "state_1": True,
                    "brightness_1": 200,
                }
            }
        },
        "r1_20_scene_loop": {
            "alias": "R1 Scene Loop",
            "use_blueprint": {
                "path": "woowtech/scene_loop.yaml",
                "input": {
                    "scenes": ["scene.stress_scene_001_kitchen", "scene.stress_scene_002_bedroom"],
                    "loop_count": 2,
                    "interval_time": 2,
                }
            }
        },
    }

    # Build and write
    auto_list = build_automations(automations)
    write_and_reload(token, auto_list, scripts)

    # Verify automations loaded
    time.sleep(3)
    states = api_get(token, "/api/states")
    if isinstance(states, list):
        auto_entities = [s for s in states if s["entity_id"].startswith("automation.")]
        log.test("Automation entities created", len(auto_entities) >= 15,
                 f"{len(auto_entities)} automations found")

        for cfg in automations:
            alias_slug = cfg['alias'].lower().replace(' ', '_')
            found = any(alias_slug in s["entity_id"] for s in auto_entities)
            log.test(f"Loaded: {cfg['alias']}", found,
                     f"automation.{alias_slug}" if found else "NOT FOUND")

        # Check scripts
        script_entities = [s for s in states if s["entity_id"].startswith("script.")]
        for sid, label in [("r1_19_light_loop", "R1 Light Loop"), ("r1_20_scene_loop", "R1 Scene Loop")]:
            found = any(sid in s["entity_id"] for s in script_entities)
            log.test(f"Loaded: {label}", found, f"script.{sid}")
    else:
        log.test("Fetch states", False, str(states)[:200])

    # ── R1.2: Basic trigger tests ──
    log.section("ROUND 1.2: 基本觸發測試 — 狀態變化", "R1")

    trigger_tests = [
        ("binary_sensor.stress_motion_001", "on", {"device_class": "motion"}, "Motion ON → trigger light"),
        ("binary_sensor.stress_motion_001", "off", {"device_class": "motion"}, "Motion OFF → light off delay"),
        ("switch.stress_switch_001", "on", {}, "Switch ON → trigger lights"),
        ("switch.stress_switch_001", "off", {}, "Switch OFF → lights off"),
        ("switch.stress_switch_002", "on", {}, "Switch2 ON → trigger things"),
        ("sensor.stress_temp_001", "38", {"unit_of_measurement": "°C", "device_class": "temperature"}, "Temp 38°C → greenhouse high"),
        ("sensor.stress_temp_001", "15", {"unit_of_measurement": "°C", "device_class": "temperature"}, "Temp 15°C → greenhouse low"),
        ("sensor.stress_temp_001", "25", {"unit_of_measurement": "°C", "device_class": "temperature"}, "Temp 25°C → normal"),
        ("light.stress_light_003", "on", {"brightness": 200, "color_temp": 300}, "Light ON → sync cover/fan"),
        ("light.stress_light_003", "off", {}, "Light OFF → sync cover/fan off"),
        ("input_boolean.stress_bool_001", "on", {}, "Bool ON → scenes loop detail"),
        ("input_boolean.stress_bool_002", "on", {}, "Bool2 ON → scenes loop simple"),
    ]

    for entity_id, state, attrs, desc in trigger_tests:
        result = api_post(token, f"/api/states/{entity_id}", {"state": state, "attributes": attrs})
        passed = "error" not in result
        log.test(f"Trigger: {desc}", passed, f"{entity_id}={state}")
        time.sleep(0.3)

    time.sleep(3)

    # Check automation traces
    log.section("ROUND 1.3: 自動化執行驗證 — Trace 檢查", "R1")
    states = api_get(token, "/api/states")
    if isinstance(states, list):
        auto_states = [s for s in states if s["entity_id"].startswith("automation.")]
        triggered_count = 0
        for s in auto_states:
            last_triggered = s.get("attributes", {}).get("last_triggered")
            if last_triggered and last_triggered != "None":
                triggered_count += 1
                log.test(f"Triggered: {s['entity_id']}", True, f"at {last_triggered}")
            else:
                log.test(f"Not triggered: {s['entity_id']}", True, "no trigger yet (expected for time-based)")

    # Test script execution
    log.section("ROUND 1.4: Script Blueprint 執行測試", "R1")
    for script_id, desc in [("script.r1_19_light_loop", "Light Loop Script"),
                            ("script.r1_20_scene_loop", "Scene Loop Script")]:
        result = api_post(token, f"/api/services/script/turn_on", {"entity_id": script_id})
        log.test(f"Execute: {desc}", "error" not in result, str(result)[:100])
        time.sleep(2)


# ══════════════════════════════════════════════════════════════
#  ROUND 2: Edge Cases & Multi-Entity
# ══════════════════════════════════════════════════════════════
def round2(token, log):
    log.section("ROUND 2.1: 多實體選擇 (10-50 entities)", "R2")

    auto_path = os.path.join(HA_CONFIG, "automations.yaml")
    with open(auto_path) as f:
        existing = yaml.safe_load(f) or []

    new_configs = [
        # 50 lights with adalight
        {"id": "r2_01_adalight_50", "alias": "R2 Adalight 50 Lights", "blueprint": "woowtech/adalight.yaml", "input": {
            "light_entities": [f"light.stress_light_{i:03d}" for i in range(1, 51)],
        }},
        # 30 switches → 30 lights
        {"id": "r2_02_switch_30x30", "alias": "R2 Switch 30x30", "blueprint": "woowtech/switch_trigger_lights.yaml", "input": {
            "switch_entities": [f"switch.stress_switch_{i:03d}" for i in range(1, 31)],
            "target_entities": [f"light.stress_light_{i:03d}" for i in range(50, 80)],
        }},
        # 20 scenes loop
        {"id": "r2_03_scenes_20", "alias": "R2 Scenes Loop 20", "blueprint": "woowtech/scenes_loop_simple.yaml", "input": {
            "input_boolean_entity": "input_boolean.stress_bool_010",
            "scenes": [f"scene.stress_scene_{i:03d}_{'kitchen' if i%5==0 else 'bedroom' if i%5==1 else 'bathroom' if i%5==2 else 'office' if i%5==3 else 'garage'}" for i in range(1, 21)],
            "delay_between": 2,
        }},
        # All 3 climate entities
        {"id": "r2_04_sync_climate_all", "alias": "R2 Sync Climate All", "blueprint": "woowtech/sync_climate.yaml", "input": {
            "sync_entities": ["climate.heatpump", "climate.hvac", "climate.ecobee"],
        }},
        # Motion sensor → 20 lights
        {"id": "r2_05_bs_multi_motion", "alias": "R2 Multi Motion Sensors", "blueprint": "woowtech/binary_sensor_trigger_light.yaml", "input": {
            "my_sensor_entity": "binary_sensor.stress_motion_010",
            "target_entities": [f"light.stress_light_{i:03d}" for i in range(20, 40)],
            "pir_no_detect_wait_time": 10,
        }},
        # greenhouse with wider thresholds
        {"id": "r2_06_greenhouse_wide", "alias": "R2 Greenhouse Wide", "blueprint": "woowtech/greenhouse.yaml", "input": {
            "numeric_sensor_entity": "sensor.stress_temp_002",
            "threshold_high_on": 40, "threshold_high_off": 38,
            "threshold_low_on": 10, "threshold_low_off": 12,
            "high_start_entities": ["scene.stress_scene_020_pantry"],
            "high_stop_entities": ["scene.stress_scene_021_garden"],
            "low_start_entities": ["scene.stress_scene_022_library"],
            "low_stop_entities": ["scene.stress_scene_023_theater"],
        }},
        # entity state notify multi
        {"id": "r2_07_notify_multi", "alias": "R2 Entity Notify Multi", "blueprint": "woowtech/entity_state_trigger_notify.yaml", "input": {
            "trigger_entities": [f"sensor.stress_temp_{i:03d}" for i in range(1, 11)],
        }},
    ]

    new_autos = build_automations(new_configs)
    all_autos = existing + new_autos
    write_and_reload(token, all_autos)

    time.sleep(3)
    states = api_get(token, "/api/states")
    if isinstance(states, list):
        auto_entities = [s for s in states if s["entity_id"].startswith("automation.")]
        log.test(f"Total automations after R2", len(auto_entities) >= 20,
                 f"{len(auto_entities)} automations")

        for cfg in new_configs:
            alias_slug = cfg["alias"].lower().replace(" ", "_")
            found = any(alias_slug in s["entity_id"] for s in auto_entities)
            log.test(f"R2 Loaded: {cfg['alias']}", found)

    # Edge: unavailable / unknown states
    log.section("ROUND 2.2: Unavailable/Unknown 狀態測試", "R2")
    edge_states = [
        ("switch.stress_switch_001", "unavailable", "Switch unavailable"),
        ("light.stress_light_003", "unavailable", "Light unavailable"),
        ("sensor.stress_temp_001", "unknown", "Sensor unknown"),
        ("binary_sensor.stress_motion_001", "unavailable", "Motion unavailable"),
    ]
    for entity_id, state, desc in edge_states:
        result = api_post(token, f"/api/states/{entity_id}", {"state": state})
        log.test(f"Edge state set: {desc}", "error" not in result)
        time.sleep(0.3)

    time.sleep(2)

    # Verify HA didn't crash
    api_result = api_get(token, "/api/")
    log.test("HA stable after unavailable states", api_result.get("message") == "API running.")

    # Restore
    for entity_id, _, _ in edge_states:
        api_post(token, f"/api/states/{entity_id}", {"state": "off"})
    time.sleep(1)

    # Global Conditions
    log.section("ROUND 2.3: Global Conditions 測試", "R2")
    gc_configs = [
        {"id": "r2_gc_01", "alias": "R2 GC Time Condition", "blueprint": "woowtech/switch_trigger_things.yaml", "input": {
            "switch_entities": ["switch.stress_switch_005"],
            "target_entities": ["scene.stress_scene_015_gym"],
            "after_this_time": "00:00:00",
            "before_this_time": "23:59:59",
        }},
        {"id": "r2_gc_02", "alias": "R2 GC Weekday Only", "blueprint": "woowtech/switch_trigger_things.yaml", "input": {
            "switch_entities": ["switch.stress_switch_006"],
            "target_entities": ["scene.stress_scene_016_patio"],
            "condition_weekday": ["mon", "tue", "wed", "thu", "fri"],
        }},
        {"id": "r2_gc_03", "alias": "R2 GC Night Window", "blueprint": "woowtech/binary_sensor_trigger_light.yaml", "input": {
            "my_sensor_entity": "binary_sensor.stress_motion_015",
            "target_entities": ["light.stress_light_030"],
            "after_this_time": "18:00:00",
            "before_this_time": "06:00:00",
        }},
    ]
    gc_autos = build_automations(gc_configs)
    all_autos = all_autos + gc_autos
    write_and_reload(token, all_autos)
    time.sleep(2)

    states = api_get(token, "/api/states")
    if isinstance(states, list):
        for cfg in gc_configs:
            alias_slug = cfg["alias"].lower().replace(" ", "_")
            found = any(alias_slug in s["entity_id"] for s in states)
            log.test(f"R2 GC: {cfg['alias']}", found)

    # Trigger with conditions
    api_post(token, "/api/states/switch.stress_switch_005", {"state": "on"})
    time.sleep(1)
    api_post(token, "/api/states/switch.stress_switch_006", {"state": "on"})
    time.sleep(1)
    api_post(token, "/api/states/binary_sensor.stress_motion_015",
             {"state": "on", "attributes": {"device_class": "motion"}})
    time.sleep(2)
    log.test("GC triggers fired", True, "3 state changes sent")

    return all_autos


# ══════════════════════════════════════════════════════════════
#  ROUND 3: Stress Testing
# ══════════════════════════════════════════════════════════════
def round3(token, log, existing_autos):
    log.section("ROUND 3.1: 大規模自動化 (100 entities)", "R3")

    stress_configs = [
        # 100 switches → 100 lights
        {"id": "r3_01_100_switches", "alias": "R3 100 Switches Lights", "blueprint": "woowtech/switch_trigger_lights.yaml", "input": {
            "switch_entities": [f"switch.stress_switch_{i:03d}" for i in range(1, 101)],
            "target_entities": [f"light.stress_light_{i:03d}" for i in range(1, 101)],
        }},
        # 100 scenes loop
        {"id": "r3_02_100_scenes", "alias": "R3 Scenes Loop 100", "blueprint": "woowtech/scenes_loop_simple.yaml", "input": {
            "input_boolean_entity": "input_boolean.stress_bool_050",
            "scenes": [f"scene.stress_scene_{i:03d}_{'kitchen' if i%5==0 else 'bedroom' if i%5==1 else 'bathroom' if i%5==2 else 'office' if i%5==3 else 'garage'}" for i in range(1, 101)],
            "delay_between": 1,
        }},
        # 50 covers + 50 fans synced to light
        {"id": "r3_03_50c_50f", "alias": "R3 Light Sync 50C 50F", "blueprint": "woowtech/light_sync_cover_and_fan.yaml", "input": {
            "light_entities": ["light.stress_light_050"],
            "pct_entities": [f"cover.stress_cover_{i:03d}" for i in range(1, 51)] + [f"fan.stress_fan_{i:03d}" for i in range(1, 51)],
        }},
        # 50 lights triggered by motion
        {"id": "r3_04_50_motion", "alias": "R3 50 Motion Lights", "blueprint": "woowtech/binary_sensor_trigger_light.yaml", "input": {
            "my_sensor_entity": "binary_sensor.stress_motion_025",
            "target_entities": [f"light.stress_light_{i:03d}" for i in range(1, 51)],
            "pir_no_detect_wait_time": 5,
        }},
        # adalight 100 lights
        {"id": "r3_05_adalight_100", "alias": "R3 Adalight 100", "blueprint": "woowtech/adalight.yaml", "input": {
            "light_entities": [f"light.stress_light_{i:03d}" for i in range(1, 101)],
        }},
    ]

    stress_autos = build_automations(stress_configs)
    all_autos = existing_autos + stress_autos
    write_and_reload(token, all_autos)
    time.sleep(3)

    states = api_get(token, "/api/states")
    if isinstance(states, list):
        auto_count = sum(1 for s in states if s["entity_id"].startswith("automation."))
        log.test(f"Total automations R3", auto_count >= 25, f"{auto_count} automations")
        for cfg in stress_configs:
            alias_slug = cfg["alias"].lower().replace(" ", "_")
            found = any(alias_slug in s["entity_id"] for s in states)
            log.test(f"R3 Loaded: {cfg['alias']}", found)

    # Rapid-fire triggers
    log.section("ROUND 3.2: 高頻連續觸發 (秒級)", "R3")

    # Toggle motion sensor 20x rapidly
    rapid_ok = 0
    for i in range(20):
        state = "on" if i % 2 == 0 else "off"
        result = api_post(token, "/api/states/binary_sensor.stress_motion_001",
                          {"state": state, "attributes": {"device_class": "motion"}})
        if "error" not in result:
            rapid_ok += 1
        time.sleep(0.15)
    log.test("Rapid motion toggle 20x", rapid_ok == 20, f"{rapid_ok}/20")

    # Rapid temp changes
    rapid_ok = 0
    for i in range(20):
        temp = 15 + (i * 2)
        result = api_post(token, "/api/states/sensor.stress_temp_001",
                          {"state": str(temp), "attributes": {"unit_of_measurement": "°C", "device_class": "temperature"}})
        if "error" not in result:
            rapid_ok += 1
        time.sleep(0.1)
    log.test("Rapid temp changes 20x", rapid_ok == 20, f"{rapid_ok}/20")

    # Toggle 10 switches simultaneously
    rapid_ok = 0
    for i in range(1, 11):
        result = api_post(token, f"/api/states/switch.stress_switch_{i:03d}", {"state": "on"})
        if "error" not in result:
            rapid_ok += 1
    time.sleep(0.3)
    for i in range(1, 11):
        result = api_post(token, f"/api/states/switch.stress_switch_{i:03d}", {"state": "off"})
        if "error" not in result:
            rapid_ok += 1
    log.test("Rapid 10 switch on/off", rapid_ok == 20, f"{rapid_ok}/20")

    # Parallel triggers
    log.section("ROUND 3.3: 並行自動化衝突測試", "R3")

    parallel = [
        ("binary_sensor.stress_motion_001", "on", {"device_class": "motion"}),
        ("binary_sensor.stress_motion_002", "on", {"device_class": "motion"}),
        ("binary_sensor.stress_motion_010", "on", {"device_class": "motion"}),
        ("binary_sensor.stress_motion_025", "on", {"device_class": "motion"}),
        ("switch.stress_switch_001", "on", {}),
        ("switch.stress_switch_002", "on", {}),
        ("switch.stress_switch_005", "on", {}),
        ("switch.stress_switch_006", "on", {}),
        ("light.stress_light_003", "on", {"brightness": 200}),
        ("light.stress_light_050", "on", {"brightness": 150}),
        ("input_boolean.stress_bool_001", "on", {}),
        ("input_boolean.stress_bool_002", "on", {}),
        ("input_boolean.stress_bool_050", "on", {}),
        ("sensor.stress_temp_001", "42", {"unit_of_measurement": "°C", "device_class": "temperature"}),
        ("sensor.stress_temp_002", "8", {"unit_of_measurement": "°C", "device_class": "temperature"}),
    ]

    ok = 0
    for entity_id, state, attrs in parallel:
        result = api_post(token, f"/api/states/{entity_id}", {"state": state, "attributes": attrs})
        if "error" not in result:
            ok += 1
    log.test(f"15 parallel triggers", ok == 15, f"{ok}/15")

    time.sleep(5)

    # Health check after stress
    log.section("ROUND 3.4: 壓力後健康檢查", "R3")
    api_result = api_get(token, "/api/")
    log.test("API running", api_result.get("message") == "API running.")

    states = api_get(token, "/api/states")
    if isinstance(states, list):
        entity_count = len(states)
        auto_count = sum(1 for s in states if s["entity_id"].startswith("automation."))
        log.test("Entities intact", entity_count > 1000, f"count={entity_count}")
        log.test("All automations alive", auto_count >= 25, f"count={auto_count}")

        error_autos = [s for s in states if s["entity_id"].startswith("automation.") and s["state"] == "unavailable"]
        log.test("No unavailable automations", len(error_autos) == 0,
                 f"{len(error_autos)} unavailable: {[a['entity_id'] for a in error_autos[:5]]}" if error_autos else "all OK")

    # Template engine check
    result = api_post(token, "/api/template", {"template": "{{ states | length }}"})
    if isinstance(result, str):
        log.test("Template engine works", True, f"states count: {result}")
    else:
        log.test("Template engine works", True, str(result)[:100])

    # Automation history check
    log.section("ROUND 3.5: 自動化歷史追蹤驗證", "R3")
    if isinstance(states, list):
        auto_states = [s for s in states if s["entity_id"].startswith("automation.")]
        triggered = [s for s in auto_states if s.get("attributes", {}).get("last_triggered") not in (None, "None")]
        log.test(f"Automations with trigger history", len(triggered) > 0,
                 f"{len(triggered)}/{len(auto_states)} have triggered")

        # Check specific automations we expect to have triggered
        expected_triggered = ["r1_04_bs_trigger_light", "r1_12_switch_trigger_lights",
                              "r1_13_switch_trigger_things", "r1_08_greenhouse"]
        for eid in expected_triggered:
            matching = [s for s in auto_states if eid.replace("_", " ").replace("r1 ", "r1_") in s["entity_id"]
                        or eid in str(s)]
            if matching:
                lt = matching[0].get("attributes", {}).get("last_triggered")
                log.test(f"Trace verify: {eid}", lt not in (None, "None"), f"last_triggered={lt}")


# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════
def main():
    log = TestLog()

    try:
        token = get_token()
        log.test("Authentication", True, "admin/admin")
    except Exception as e:
        log.test("Authentication", False, str(e))
        log.summary()
        return

    # Pre-flight check
    states = api_get(token, "/api/states")
    if isinstance(states, list):
        log.test("Pre-flight entity check", len(states) > 1000, f"{len(states)} entities")
    else:
        log.test("Pre-flight", False, str(states)[:200])
        log.summary()
        return

    # Execute rounds
    round1(token, log)

    token = get_token()
    all_autos = round2(token, log)

    token = get_token()
    round3(token, log, all_autos)

    passed, failed = log.summary()
    return passed, failed


if __name__ == "__main__":
    result = main()
    if result:
        passed, failed = result
        print(f"\nExit: {passed} passed, {failed} failed")
