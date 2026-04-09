#!/usr/bin/env python3
"""
HA Blueprint Comprehensive Test Suite
Enterprise-grade testing for 20 WOOWTECH Blueprints
"""

import asyncio
import json
import time
import urllib.request
import sys
from datetime import datetime

HA_URL = "http://localhost:15123"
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


# ─── REST API Helpers ────────────────────────────────────────
def api_post(token, path, data=None):
    payload = json.dumps(data or {}).encode()
    req = urllib.request.Request(f"{HA_URL}{path}", data=payload,
                                 headers={"Authorization": f"Bearer {token}",
                                          "Content-Type": "application/json"}, method="POST")
    try:
        resp = urllib.request.urlopen(req, timeout=30)
        return json.loads(resp.read().decode()) if resp.read else {}
    except urllib.error.HTTPError as e:
        return {"error": e.code, "body": e.read().decode()[:500]}
    except Exception as e:
        return {"error": str(e)}

def api_get(token, path):
    req = urllib.request.Request(f"{HA_URL}{path}",
                                 headers={"Authorization": f"Bearer {token}"})
    try:
        return json.loads(urllib.request.urlopen(req, timeout=30).read())
    except urllib.error.HTTPError as e:
        return {"error": e.code, "body": e.read().decode()[:500]}
    except Exception as e:
        return {"error": str(e)}


# ─── Logger ──────────────────────────────────────────────────
class TestLog:
    def __init__(self):
        self.results = []
        self.f = open(LOG_FILE, "a")
        self._log(f"\n{'='*80}")
        self._log(f"HA Blueprint Test Suite - {datetime.now().isoformat()}")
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
        self.results.append({"name": name, "passed": passed, "detail": detail})

    def section(self, title):
        self._log(f"\n{'─'*60}")
        self._log(f"  {title}")
        self._log(f"{'─'*60}")

    def summary(self):
        total = len(self.results)
        passed = sum(1 for r in self.results if r["passed"])
        failed = total - passed
        self._log(f"\n{'═'*60}")
        self._log(f"  SUMMARY: {passed}/{total} passed, {failed} failed")
        self._log(f"{'═'*60}")
        if failed:
            self._log("  Failed tests:")
            for r in self.results:
                if not r["passed"]:
                    self._log(f"    ✗ {r['name']}: {r['detail']}")
        self.f.close()
        return passed, failed


# ─── Blueprint Instantiation Configs ─────────────────────────
# Each entry: (blueprint_path, domain, friendly_name, input_config)
AUTOMATION_BLUEPRINTS = [
    # 1. adalight
    ("woowtech/adalight.yaml", "automation", "Test Adalight", {
        "light_entities": ["light.stress_light_001", "light.stress_light_002"],
        "time_morning": "06:00:00",
        "brightness_morning": 80,
        "color_temp_morning": 300,
        "time_noon": "12:00:00",
        "brightness_noon": 100,
        "color_temp_noon": 250,
        "time_evening": "18:00:00",
        "brightness_evening": 70,
        "color_temp_evening": 350,
        "time_night": "21:00:00",
        "brightness_night": 40,
        "color_temp_night": 400,
        "time_before_sleep": "23:00:00",
        "brightness_before_sleep": 20,
        "color_temp_before_sleep": 450,
        "time_midnight": "00:00:00",
        "brightness_midnight": 5,
        "color_temp_midnight": 500,
    }),
    # 2. adascene_single
    ("woowtech/adascene_single.yaml", "automation", "Test AdaScene Single", {
        "time_event": "18:30:00",
        "target_entities": ["scene.stress_scene_001_kitchen"],
    }),
    # 3. adascene_multi
    ("woowtech/adascene_multi.yaml", "automation", "Test AdaScene Multi", {
        "time_1": "06:00:00",
        "target_entities_1": ["scene.stress_scene_001_kitchen"],
        "time_2": "12:00:00",
        "target_entities_2": ["scene.stress_scene_002_bedroom"],
    }),
    # 4. binary_sensor_trigger_light
    ("woowtech/binary_sensor_trigger_light.yaml", "automation", "Test Binary Sensor Light", {
        "my_sensor_entity": "binary_sensor.stress_motion_001",
        "target_entities": ["light.stress_light_001", "light.stress_light_002"],
        "pir_off_delay": 30,
    }),
    # 5. binary_sensor_trigger_things
    ("woowtech/binary_sensor_trigger_things.yaml", "automation", "Test Binary Sensor Things", {
        "my_sensor_entity": "binary_sensor.stress_motion_002",
        "on_target_entities": ["scene.stress_scene_003_bathroom"],
    }),
    # 6. calendar_trigger_things
    ("woowtech/calendar_trigger_things.yaml", "automation", "Test Calendar Trigger", {
        "my_calendar_entity": ["calendar.calendar_1"],
        "start_target_entities": ["scene.stress_scene_004_office"],
    }),
    # 7. entity_state_trigger_notify
    ("woowtech/entity_state_trigger_notify.yaml", "automation", "Test Entity State Notify", {
        "trigger_entities": ["sensor.stress_temp_001"],
    }),
    # 8. greenhouse
    ("woowtech/greenhouse.yaml", "automation", "Test Greenhouse", {
        "numeric_sensor_entity": "sensor.stress_temp_001",
        "threshold_high_on": 35,
        "threshold_high_off": 33,
        "threshold_low_on": 18,
        "threshold_low_off": 20,
        "high_on_target_entities": ["scene.stress_scene_005_garage"],
        "low_on_target_entities": ["scene.stress_scene_006_hallway"],
    }),
    # 9. light_sync_cover_and_fan
    ("woowtech/light_sync_cover_and_fan.yaml", "automation", "Test Light Sync Cover Fan", {
        "light_entity": "light.stress_light_003",
        "sync_entities": ["cover.stress_cover_001", "fan.stress_fan_001"],
    }),
    # 10. scenes_loop_detail
    ("woowtech/scenes_loop_detail.yaml", "automation", "Test Scenes Loop Detail", {
        "input_boolean_entity": "input_boolean.stress_bool_001",
        "scene_1": ["scene.stress_scene_001_kitchen"],
        "scene_2": ["scene.stress_scene_002_bedroom"],
        "scene_3": ["scene.stress_scene_003_bathroom"],
        "delay_time": 5,
    }),
    # 11. scenes_loop_simple
    ("woowtech/scenes_loop_simple.yaml", "automation", "Test Scenes Loop Simple", {
        "input_boolean_entity": "input_boolean.stress_bool_002",
        "scenes": ["scene.stress_scene_001_kitchen", "scene.stress_scene_002_bedroom"],
        "delay_time": 5,
    }),
    # 12. switch_trigger_lights
    ("woowtech/switch_trigger_lights.yaml", "automation", "Test Switch Trigger Lights", {
        "trigger_entities": ["switch.stress_switch_001"],
        "target_entities": ["light.stress_light_010", "light.stress_light_011"],
    }),
    # 13. switch_trigger_things
    ("woowtech/switch_trigger_things.yaml", "automation", "Test Switch Trigger Things", {
        "trigger_entities": ["switch.stress_switch_002"],
        "target_entities": ["scene.stress_scene_010_balcony"],
    }),
    # 14. sync_climate
    ("woowtech/sync_climate.yaml", "automation", "Test Sync Climate", {
        "sync_entities": ["climate.heatpump", "climate.hvac", "climate.ecobee"],
    }),
    # 15. time_pattern_trigger_things_simple
    ("woowtech/time_pattern_trigger_things_simple.yaml", "automation", "Test Time Pattern Simple", {
        "time_pattern_seconds": "/30",
        "target_entities": ["scene.stress_scene_007_dining_room"],
    }),
    # 16. time_pattern_trigger_things_complex
    ("woowtech/time_pattern_trigger_things_complex.yaml", "automation", "Test Time Pattern Complex", {
        "trigger_seconds": "/45",
        "target_entities": ["scene.stress_scene_008_balcony"],
    }),
    # 17. todo_trigger_notify
    ("woowtech/todo_trigger_notify.yaml", "automation", "Test Todo Trigger Notify", {
        "todo_entities": ["todo.shopping_list"],
    }),
    # 18. voice_trigger_things
    ("woowtech/voice_trigger_things.yaml", "automation", "Test Voice Trigger Things", {
        "my_voice_trigger": ["派對模式"],
        "target_entities": ["scene.stress_scene_009_attic"],
    }),
]

SCRIPT_BLUEPRINTS = [
    # 19. light_loop
    ("woowtech/light_loop.yaml", "script", "Test Light Loop", {
        "light_list": ["light.stress_light_001", "light.stress_light_002", "light.stress_light_003"],
        "cycle_count": 2,
        "delay_time": 1,
        "mode_select": "mode_1",
        "state_1": "on",
        "brightness_1": 200,
    }),
    # 20. scene_loop
    ("woowtech/scene_loop.yaml", "script", "Test Scene Loop", {
        "scenes": ["scene.stress_scene_001_kitchen", "scene.stress_scene_002_bedroom"],
        "cycle_count": 2,
        "delay_time": 2,
    }),
]


# ══════════════════════════════════════════════════════════════
#  ROUND 1: Basic Functionality
# ══════════════════════════════════════════════════════════════
async def round1_create_instances(token, log):
    """Create automation/script instances from all blueprints via WebSocket."""
    import websockets

    log.section("ROUND 1.1: Blueprint Instance Creation (WebSocket API)")

    async with websockets.connect(f"ws://localhost:15123/api/websocket") as ws:
        msg = json.loads(await ws.recv())
        await ws.send(json.dumps({"type": "auth", "access_token": token}))
        msg = json.loads(await ws.recv())
        if msg["type"] != "auth_ok":
            log.test("WebSocket Auth", False, str(msg))
            return
        log.test("WebSocket Auth", True)

        msg_id = 10
        created_automation_ids = []

        # Create automation instances
        for bp_path, domain, name, inputs in AUTOMATION_BLUEPRINTS:
            msg_id += 1
            payload = {
                "id": msg_id,
                "type": "blueprint/create_automation",
                "blueprint_path": bp_path,
                "input": inputs,
            }
            # Not all blueprints use the same creation API; try standard approach
            # Actually use automation/config to create from blueprint
            payload = {
                "id": msg_id,
                "type": "automation/config",
                "config": {
                    "alias": name,
                    "use_blueprint": {
                        "path": bp_path,
                        "input": inputs,
                    }
                }
            }
            await ws.send(json.dumps(payload))
            resp = json.loads(await ws.recv())

            if resp.get("success"):
                auto_id = resp.get("result", {}).get("id", "?")
                created_automation_ids.append(auto_id)
                log.test(f"Create: {name}", True, f"id={auto_id}")
            else:
                error = resp.get("error", {}).get("message", str(resp))
                log.test(f"Create: {name}", False, error[:200])

        # Create script instances
        for bp_path, domain, name, inputs in SCRIPT_BLUEPRINTS:
            msg_id += 1
            # Scripts use script/config
            script_id = name.lower().replace(" ", "_").replace("-", "_")
            payload = {
                "id": msg_id,
                "type": "script/config",
                "config": {
                    script_id: {
                        "alias": name,
                        "use_blueprint": {
                            "path": bp_path,
                            "input": inputs,
                        }
                    }
                }
            }
            await ws.send(json.dumps(payload))
            resp = json.loads(await ws.recv())

            if resp.get("success"):
                log.test(f"Create: {name}", True)
            else:
                error = resp.get("error", {}).get("message", str(resp))
                log.test(f"Create: {name}", False, error[:200])

        return created_automation_ids


async def round1_trigger_tests(token, log):
    """Test basic triggers by changing entity states."""
    import websockets

    log.section("ROUND 1.2: Basic Trigger Tests (REST API State Changes)")

    # Test: Change binary sensor state → should trigger binary_sensor_trigger_light
    tests = [
        ("binary_sensor.stress_motion_001", "on", "Motion sensor ON → trigger light"),
        ("binary_sensor.stress_motion_001", "off", "Motion sensor OFF → light off delay"),
        ("switch.stress_switch_001", "on", "Switch ON → trigger lights"),
        ("switch.stress_switch_001", "off", "Switch OFF → toggle lights"),
        ("sensor.stress_temp_001", "38", "Temp sensor high → greenhouse trigger"),
        ("sensor.stress_temp_001", "15", "Temp sensor low → greenhouse trigger"),
        ("sensor.stress_temp_001", "25", "Temp sensor normal → no trigger"),
        ("light.stress_light_003", "on", "Light ON → sync cover/fan"),
        ("input_boolean.stress_bool_001", "on", "Input bool ON → scenes loop"),
    ]

    for entity_id, state, desc in tests:
        attrs = {}
        if entity_id.startswith("sensor."):
            attrs = {"unit_of_measurement": "°C", "device_class": "temperature"}
        elif entity_id.startswith("light.") and state == "on":
            attrs = {"brightness": 200, "color_temp": 300}

        result = api_post(token, f"/api/states/{entity_id}", {
            "state": state,
            "attributes": attrs,
        })

        if "error" not in result:
            log.test(f"State set: {desc}", True, f"{entity_id}={state}")
        else:
            log.test(f"State set: {desc}", False, str(result.get("error", ""))[:200])

        time.sleep(0.5)  # Allow automation to process

    # Give time for automations to execute
    time.sleep(3)

    # Verify some automation traces exist
    log.section("ROUND 1.3: Automation Execution Verification")

    states = api_get(token, "/api/states")
    if isinstance(states, list):
        auto_count = sum(1 for s in states if s["entity_id"].startswith("automation."))
        log.test(f"Automation entities exist", auto_count > 0, f"count={auto_count}")
    else:
        log.test("Fetch states", False, str(states)[:200])


# ══════════════════════════════════════════════════════════════
#  ROUND 2: Edge Cases & Multi-Entity
# ══════════════════════════════════════════════════════════════
async def round2_edge_cases(token, log):
    """Test edge cases: multi-entity, empty inputs, unavailable states."""
    import websockets

    log.section("ROUND 2.1: Multi-Entity Selection (10-50 entities)")

    async with websockets.connect(f"ws://localhost:15123/api/websocket") as ws:
        msg = json.loads(await ws.recv())
        await ws.send(json.dumps({"type": "auth", "access_token": token}))
        msg = json.loads(await ws.recv())
        if msg["type"] != "auth_ok":
            log.test("WebSocket Auth R2", False)
            return

        msg_id = 200

        # Test: 50 lights in adalight
        msg_id += 1
        lights_50 = [f"light.stress_light_{i:03d}" for i in range(1, 51)]
        payload = {
            "id": msg_id,
            "type": "automation/config",
            "config": {
                "alias": "R2 Adalight 50 Lights",
                "use_blueprint": {
                    "path": "woowtech/adalight.yaml",
                    "input": {
                        "light_entities": lights_50,
                        "time_morning": "06:00:00", "brightness_morning": 80, "color_temp_morning": 300,
                        "time_noon": "12:00:00", "brightness_noon": 100, "color_temp_noon": 250,
                        "time_evening": "18:00:00", "brightness_evening": 70, "color_temp_evening": 350,
                        "time_night": "21:00:00", "brightness_night": 40, "color_temp_night": 400,
                        "time_before_sleep": "23:00:00", "brightness_before_sleep": 20, "color_temp_before_sleep": 450,
                        "time_midnight": "00:00:00", "brightness_midnight": 5, "color_temp_midnight": 500,
                    }
                }
            }
        }
        await ws.send(json.dumps(payload))
        resp = json.loads(await ws.recv())
        log.test("Adalight with 50 lights", resp.get("success", False),
                 resp.get("error", {}).get("message", "OK")[:200])

        # Test: 30 switches triggering 30 lights
        msg_id += 1
        switches_30 = [f"switch.stress_switch_{i:03d}" for i in range(1, 31)]
        lights_30 = [f"light.stress_light_{i:03d}" for i in range(50, 80)]
        payload = {
            "id": msg_id,
            "type": "automation/config",
            "config": {
                "alias": "R2 Switch Trigger 30 Lights",
                "use_blueprint": {
                    "path": "woowtech/switch_trigger_lights.yaml",
                    "input": {
                        "trigger_entities": switches_30,
                        "target_entities": lights_30,
                    }
                }
            }
        }
        await ws.send(json.dumps(payload))
        resp = json.loads(await ws.recv())
        log.test("Switch trigger 30x30", resp.get("success", False),
                 resp.get("error", {}).get("message", "OK")[:200])

        # Test: scenes_loop with 20 scenes
        msg_id += 1
        scenes_20 = [f"scene.stress_scene_{i:03d}_{['kitchen','bedroom','bathroom','office','garage','hallway','dining_room','balcony','attic','basement','master_bedroom','guest_room','laundry','library','gym','patio','nursery','workshop','studio','lobby'][i%20]}"
                     for i in range(1, 21)]
        payload = {
            "id": msg_id,
            "type": "automation/config",
            "config": {
                "alias": "R2 Scenes Loop 20 Scenes",
                "use_blueprint": {
                    "path": "woowtech/scenes_loop_simple.yaml",
                    "input": {
                        "input_boolean_entity": "input_boolean.stress_bool_010",
                        "scenes": scenes_20,
                        "delay_time": 2,
                    }
                }
            }
        }
        await ws.send(json.dumps(payload))
        resp = json.loads(await ws.recv())
        log.test("Scenes loop 20 scenes", resp.get("success", False),
                 resp.get("error", {}).get("message", "OK")[:200])

        # Test: sync_climate with all climate entities
        msg_id += 1
        climates = ["climate.heatpump", "climate.hvac", "climate.ecobee"]
        payload = {
            "id": msg_id,
            "type": "automation/config",
            "config": {
                "alias": "R2 Sync All Climate",
                "use_blueprint": {
                    "path": "woowtech/sync_climate.yaml",
                    "input": {
                        "sync_entities": climates,
                    }
                }
            }
        }
        await ws.send(json.dumps(payload))
        resp = json.loads(await ws.recv())
        log.test("Sync all 3 climates", resp.get("success", False),
                 resp.get("error", {}).get("message", "OK")[:200])

    # Edge case: unavailable states
    log.section("ROUND 2.2: Unavailable/Unknown State Handling")

    unavailable_tests = [
        ("switch.stress_switch_001", "unavailable", "Switch unavailable"),
        ("light.stress_light_003", "unavailable", "Light unavailable"),
        ("sensor.stress_temp_001", "unknown", "Sensor unknown"),
        ("binary_sensor.stress_motion_001", "unavailable", "Motion sensor unavailable"),
    ]

    for entity_id, state, desc in unavailable_tests:
        result = api_post(token, f"/api/states/{entity_id}", {"state": state})
        if "error" not in result:
            log.test(f"Set {desc}", True)
        else:
            log.test(f"Set {desc}", False, str(result)[:200])
        time.sleep(0.5)

    # Restore states
    time.sleep(2)
    for entity_id, _, _ in unavailable_tests:
        api_post(token, f"/api/states/{entity_id}", {"state": "off"})

    # Edge case: Global Conditions
    log.section("ROUND 2.3: Global Conditions Testing")

    # Test with time condition
    msg_id = 300
    async with websockets.connect(f"ws://localhost:15123/api/websocket") as ws:
        msg = json.loads(await ws.recv())
        await ws.send(json.dumps({"type": "auth", "access_token": token}))
        await ws.recv()

        msg_id += 1
        payload = {
            "id": msg_id,
            "type": "automation/config",
            "config": {
                "alias": "R2 With Global Condition",
                "use_blueprint": {
                    "path": "woowtech/switch_trigger_things.yaml",
                    "input": {
                        "trigger_entities": ["switch.stress_switch_005"],
                        "target_entities": ["scene.stress_scene_015_gym"],
                        "global_conditions": [
                            {"condition": "time", "after": "00:00:00", "before": "23:59:59"}
                        ],
                    }
                }
            }
        }
        await ws.send(json.dumps(payload))
        resp = json.loads(await ws.recv())
        log.test("Automation with global time condition", resp.get("success", False),
                 resp.get("error", {}).get("message", "OK")[:200])


# ══════════════════════════════════════════════════════════════
#  ROUND 3: Stress Testing
# ══════════════════════════════════════════════════════════════
async def round3_stress(token, log):
    """Stress testing: 100 entities, rapid triggers, parallel automations."""
    import websockets

    log.section("ROUND 3.1: Large-Scale Automation (100 entities)")

    async with websockets.connect(f"ws://localhost:15123/api/websocket") as ws:
        msg = json.loads(await ws.recv())
        await ws.send(json.dumps({"type": "auth", "access_token": token}))
        await ws.recv()

        msg_id = 400

        # 100 lights in switch_trigger_lights
        msg_id += 1
        lights_100 = [f"light.stress_light_{i:03d}" for i in range(1, 101)]
        switches_100 = [f"switch.stress_switch_{i:03d}" for i in range(1, 101)]
        payload = {
            "id": msg_id,
            "type": "automation/config",
            "config": {
                "alias": "R3 Switch 100 Lights",
                "use_blueprint": {
                    "path": "woowtech/switch_trigger_lights.yaml",
                    "input": {
                        "trigger_entities": switches_100,
                        "target_entities": lights_100,
                    }
                }
            }
        }
        await ws.send(json.dumps(payload))
        resp = json.loads(await ws.recv())
        log.test("100 switches → 100 lights", resp.get("success", False),
                 resp.get("error", {}).get("message", "OK")[:200])

        # 100 scenes in scenes_loop
        msg_id += 1
        scenes_100 = [f"scene.stress_scene_{i:03d}_{['kitchen','bedroom','bathroom','office','garage','hallway','dining_room','balcony','attic','basement','master_bedroom','guest_room','laundry','library','gym','patio','nursery','workshop','studio','lobby'][i%20]}"
                      for i in range(1, 101)]
        payload = {
            "id": msg_id,
            "type": "automation/config",
            "config": {
                "alias": "R3 Scenes Loop 100",
                "use_blueprint": {
                    "path": "woowtech/scenes_loop_simple.yaml",
                    "input": {
                        "input_boolean_entity": "input_boolean.stress_bool_050",
                        "scenes": scenes_100,
                        "delay_time": 1,
                    }
                }
            }
        }
        await ws.send(json.dumps(payload))
        resp = json.loads(await ws.recv())
        log.test("Scenes loop 100 scenes", resp.get("success", False),
                 resp.get("error", {}).get("message", "OK")[:200])

        # 50 covers + 50 fans in light_sync
        msg_id += 1
        covers_fans = [f"cover.stress_cover_{i:03d}" for i in range(1, 51)] + \
                      [f"fan.stress_fan_{i:03d}" for i in range(1, 51)]
        payload = {
            "id": msg_id,
            "type": "automation/config",
            "config": {
                "alias": "R3 Light Sync 50 Covers 50 Fans",
                "use_blueprint": {
                    "path": "woowtech/light_sync_cover_and_fan.yaml",
                    "input": {
                        "light_entity": "light.stress_light_050",
                        "sync_entities": covers_fans,
                    }
                }
            }
        }
        await ws.send(json.dumps(payload))
        resp = json.loads(await ws.recv())
        log.test("Light sync 50C+50F", resp.get("success", False),
                 resp.get("error", {}).get("message", "OK")[:200])

    log.section("ROUND 3.2: Rapid-Fire Triggers (Seconds-Level)")

    # Rapidly toggle binary sensor 20 times
    log._log("  Rapid toggle: binary_sensor.stress_motion_001 x20")
    rapid_success = 0
    for i in range(20):
        state = "on" if i % 2 == 0 else "off"
        result = api_post(token, f"/api/states/binary_sensor.stress_motion_001", {
            "state": state,
            "attributes": {"device_class": "motion"},
        })
        if "error" not in result:
            rapid_success += 1
        time.sleep(0.2)
    log.test(f"Rapid toggle motion sensor 20x", rapid_success == 20,
             f"{rapid_success}/20 state changes succeeded")

    # Rapidly change temperature sensor
    log._log("  Rapid temp changes: sensor.stress_temp_001 x20")
    rapid_success = 0
    for i in range(20):
        temp = 15 + (i * 2)  # 15, 17, 19, ..., 53
        result = api_post(token, f"/api/states/sensor.stress_temp_001", {
            "state": str(temp),
            "attributes": {"unit_of_measurement": "°C", "device_class": "temperature"},
        })
        if "error" not in result:
            rapid_success += 1
        time.sleep(0.1)
    log.test(f"Rapid temp changes 20x", rapid_success == 20,
             f"{rapid_success}/20 state changes succeeded")

    # Rapidly toggle 10 different switches
    log._log("  Rapid toggle: 10 switches simultaneously")
    rapid_success = 0
    for i in range(1, 11):
        result = api_post(token, f"/api/states/switch.stress_switch_{i:03d}", {
            "state": "on",
        })
        if "error" not in result:
            rapid_success += 1
    time.sleep(0.5)
    for i in range(1, 11):
        result = api_post(token, f"/api/states/switch.stress_switch_{i:03d}", {
            "state": "off",
        })
        if "error" not in result:
            rapid_success += 1
    log.test(f"Rapid 10 switch toggle", rapid_success == 20,
             f"{rapid_success}/20 succeeded")

    log.section("ROUND 3.3: Parallel Automation Conflict")

    # Trigger multiple automations simultaneously
    parallel_targets = [
        ("binary_sensor.stress_motion_001", "on", {"device_class": "motion"}),
        ("binary_sensor.stress_motion_002", "on", {"device_class": "motion"}),
        ("switch.stress_switch_001", "on", {}),
        ("switch.stress_switch_002", "on", {}),
        ("light.stress_light_003", "on", {"brightness": 255}),
        ("sensor.stress_temp_001", "40", {"unit_of_measurement": "°C", "device_class": "temperature"}),
        ("input_boolean.stress_bool_001", "on", {}),
        ("input_boolean.stress_bool_002", "on", {}),
    ]

    log._log("  Firing 8 triggers simultaneously...")
    success_count = 0
    for entity_id, state, attrs in parallel_targets:
        result = api_post(token, f"/api/states/{entity_id}", {
            "state": state, "attributes": attrs,
        })
        if "error" not in result:
            success_count += 1

    log.test(f"8 parallel triggers", success_count == 8,
             f"{success_count}/8 state changes succeeded")

    time.sleep(5)  # Wait for all automations to process

    # Check HA is still healthy after stress
    log.section("ROUND 3.4: Post-Stress Health Check")
    api_result = api_get(token, "/api/")
    log.test("API still running", api_result.get("message") == "API running.",
             api_result.get("message", str(api_result))[:200])

    states = api_get(token, "/api/states")
    if isinstance(states, list):
        log.test(f"Entities still loaded", len(states) > 1000,
                 f"count={len(states)}")
    else:
        log.test("Entities check", False, str(states)[:200])


# ══════════════════════════════════════════════════════════════
#  MAIN
# ══════════════════════════════════════════════════════════════
async def main():
    log = TestLog()

    try:
        token = get_token()
        log.test("Authentication", True, "admin/admin OK")
    except Exception as e:
        log.test("Authentication", False, str(e))
        log.summary()
        return

    # Round 1
    await round1_create_instances(token, log)

    # Refresh token (they expire in 30 min)
    token = get_token()
    await round1_trigger_tests(token, log)

    # Round 2
    token = get_token()
    await round2_edge_cases(token, log)

    # Round 3
    token = get_token()
    await round3_stress(token, log)

    passed, failed = log.summary()
    return passed, failed


if __name__ == "__main__":
    result = asyncio.run(main())
    if result:
        passed, failed = result
        sys.exit(0 if failed == 0 else 1)
