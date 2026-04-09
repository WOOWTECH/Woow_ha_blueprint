#!/usr/bin/env python3
"""Generate a Home Assistant stress test package YAML with ~100 entities per category."""

import random
import yaml
import os

random.seed(42)  # Reproducible output

ROOMS = [
    "Living Room", "Kitchen", "Bedroom", "Bathroom", "Office",
    "Garage", "Hallway", "Dining Room", "Balcony", "Laundry",
    "Guest Room", "Nursery", "Basement", "Attic", "Patio",
    "Master Bedroom", "Study", "Pantry", "Closet", "Porch",
]

LIGHT_TYPES = [
    "Ceiling", "Floor Lamp", "Desk Lamp", "Strip", "Bulb",
    "Spotlight", "Chandelier", "Wall Sconce", "Track", "Pendant",
]

SWITCH_TYPES = [
    "Outlet", "Relay", "Smart Plug", "Valve", "Pump",
    "Heater", "Dehumidifier", "Charger", "Irrigation", "Motor",
]

COVER_TYPES = ["Blind", "Curtain", "Shutter", "Roller", "Awning"]
FAN_TYPES = ["Ceiling Fan", "Desk Fan", "Exhaust", "Tower Fan", "Box Fan"]


def room(i):
    return ROOMS[i % len(ROOMS)]


def build_input_booleans():
    result = {}
    for i in range(1, 101):
        result[f"stress_bool_{i:03d}"] = {
            "name": f"Stress Switch {i:03d} - {room(i)}",
            "icon": "mdi:toggle-switch",
        }
    return result


def build_input_numbers():
    result = {}
    for i in range(1, 51):
        result[f"stress_num_{i:03d}"] = {
            "name": f"Stress Number {i:03d} - {room(i)}",
            "min": 0,
            "max": 100,
            "step": 1,
            "unit_of_measurement": "%" if i % 2 == 0 else "°C",
            "icon": "mdi:gauge",
        }
    return result


def build_input_selects():
    result = {}
    options_pool = [
        ["Auto", "Manual", "Off", "Eco", "Boost"],
        ["Low", "Medium", "High", "Turbo"],
        ["Morning", "Day", "Evening", "Night"],
    ]
    for i in range(1, 31):
        result[f"stress_select_{i:03d}"] = {
            "name": f"Stress Select {i:03d} - {room(i)}",
            "options": options_pool[i % len(options_pool)],
            "icon": "mdi:form-dropdown",
        }
    return result


def build_input_texts():
    result = {}
    for i in range(1, 31):
        result[f"stress_text_{i:03d}"] = {
            "name": f"Stress Text {i:03d} - {room(i)}",
            "min": 0,
            "max": 255,
            "icon": "mdi:form-textbox",
        }
    return result


def build_template_sensors():
    """Build modern template: integration sensors."""
    sensors = []

    # 30 temperature
    for i in range(1, 31):
        val = round(random.uniform(15, 35), 1)
        sensors.append({
            "name": f"Stress Temp {i:03d} - {room(i)}",
            "unique_id": f"stress_temp_{i:03d}",
            "state": str(val),
            "unit_of_measurement": "°C",
            "device_class": "temperature",
            "state_class": "measurement",
        })

    # 20 humidity
    for i in range(1, 21):
        val = round(random.uniform(30, 90), 1)
        sensors.append({
            "name": f"Stress Humidity {i:03d} - {room(i)}",
            "unique_id": f"stress_humidity_{i:03d}",
            "state": str(val),
            "unit_of_measurement": "%",
            "device_class": "humidity",
            "state_class": "measurement",
        })

    # 20 battery
    for i in range(1, 21):
        val = random.randint(0, 100)
        sensors.append({
            "name": f"Stress Battery {i:03d} - {room(i)}",
            "unique_id": f"stress_battery_{i:03d}",
            "state": str(val),
            "unit_of_measurement": "%",
            "device_class": "battery",
            "state_class": "measurement",
        })

    # 15 illuminance
    for i in range(1, 16):
        val = random.randint(0, 1000)
        sensors.append({
            "name": f"Stress Lux {i:03d} - {room(i)}",
            "unique_id": f"stress_lux_{i:03d}",
            "state": str(val),
            "unit_of_measurement": "lx",
            "device_class": "illuminance",
            "state_class": "measurement",
        })

    # 15 power
    for i in range(1, 16):
        val = random.randint(0, 3000)
        sensors.append({
            "name": f"Stress Power {i:03d} - {room(i)}",
            "unique_id": f"stress_power_{i:03d}",
            "state": str(val),
            "unit_of_measurement": "W",
            "device_class": "power",
            "state_class": "measurement",
        })

    return sensors


def build_template_binary_sensors():
    """Build modern template: integration binary sensors."""
    binary_sensors = []

    # 50 motion
    for i in range(1, 51):
        binary_sensors.append({
            "name": f"Stress Motion {i:03d} - {room(i)}",
            "unique_id": f"stress_motion_{i:03d}",
            "state": "{{ false }}",
            "device_class": "motion",
        })

    # 25 door
    for i in range(1, 26):
        binary_sensors.append({
            "name": f"Stress Door {i:03d} - {room(i)}",
            "unique_id": f"stress_door_{i:03d}",
            "state": "{{ false }}",
            "device_class": "door",
        })

    # 25 window
    for i in range(1, 26):
        binary_sensors.append({
            "name": f"Stress Window {i:03d} - {room(i)}",
            "unique_id": f"stress_window_{i:03d}",
            "state": "{{ false }}",
            "device_class": "window",
        })

    return binary_sensors


def build_template_lights():
    """Build platform: template lights."""
    lights = {}
    for i in range(1, 101):
        lt = LIGHT_TYPES[i % len(LIGHT_TYPES)]
        lights[f"stress_light_{i:03d}"] = {
            "friendly_name": f"Stress Light {i:03d} - {lt} {room(i)}",
            "unique_id": f"stress_light_{i:03d}",
            "value_template": "{{ 'off' }}",
            "turn_on": {"event": "stress_light_on", "event_data": {"entity_id": f"light.stress_light_{i:03d}"}},
            "turn_off": {"event": "stress_light_off", "event_data": {"entity_id": f"light.stress_light_{i:03d}"}},
        }
    return lights


def build_template_switches():
    """Build platform: template switches."""
    switches = {}
    for i in range(1, 101):
        st = SWITCH_TYPES[i % len(SWITCH_TYPES)]
        switches[f"stress_switch_{i:03d}"] = {
            "friendly_name": f"Stress Switch {i:03d} - {st} {room(i)}",
            "unique_id": f"stress_switch_{i:03d}",
            "value_template": "{{ 'off' }}",
            "turn_on": {"event": "stress_switch_on", "event_data": {"entity_id": f"switch.stress_switch_{i:03d}"}},
            "turn_off": {"event": "stress_switch_off", "event_data": {"entity_id": f"switch.stress_switch_{i:03d}"}},
        }
    return switches


def build_template_covers():
    """Build platform: template covers."""
    covers = {}
    for i in range(1, 51):
        ct = COVER_TYPES[i % len(COVER_TYPES)]
        covers[f"stress_cover_{i:03d}"] = {
            "friendly_name": f"Stress Cover {i:03d} - {ct} {room(i)}",
            "unique_id": f"stress_cover_{i:03d}",
            "value_template": "{{ 'open' }}",
            "open_cover": {"event": "stress_cover_open", "event_data": {"entity_id": f"cover.stress_cover_{i:03d}"}},
            "close_cover": {"event": "stress_cover_close", "event_data": {"entity_id": f"cover.stress_cover_{i:03d}"}},
        }
    return covers


def build_template_fans():
    """Build platform: template fans."""
    fans = {}
    for i in range(1, 51):
        ft = FAN_TYPES[i % len(FAN_TYPES)]
        fans[f"stress_fan_{i:03d}"] = {
            "friendly_name": f"Stress Fan {i:03d} - {ft} {room(i)}",
            "unique_id": f"stress_fan_{i:03d}",
            "value_template": "{{ 'off' }}",
            "turn_on": {"event": "stress_fan_on", "event_data": {"entity_id": f"fan.stress_fan_{i:03d}"}},
            "turn_off": {"event": "stress_fan_off", "event_data": {"entity_id": f"fan.stress_fan_{i:03d}"}},
        }
    return fans


def build_scenes():
    """Generate 100 scenes, each toggling a few lights."""
    scenes = []
    for i in range(1, 101):
        # Each scene controls 3 lights
        entities = {}
        for offset in range(3):
            light_idx = ((i - 1 + offset * 33) % 100) + 1
            entities[f"light.stress_light_{light_idx:03d}"] = {"state": "on"}
        scenes.append({
            "name": f"Stress Scene {i:03d} - {room(i)}",
            "entities": entities,
        })
    return scenes


def build_scripts():
    """Generate 30 scripts with simple actions."""
    scripts = {}
    for i in range(1, 31):
        light_idx = ((i - 1) % 100) + 1
        scripts[f"stress_script_{i:03d}"] = {
            "alias": f"Stress Script {i:03d} - {room(i)}",
            "icon": "mdi:script-text",
            "sequence": [
                {"delay": {"seconds": 1}},
                {
                    "service": "light.turn_on",
                    "target": {"entity_id": f"light.stress_light_{light_idx:03d}"},
                },
                {"delay": {"seconds": 2}},
                {
                    "service": "light.turn_off",
                    "target": {"entity_id": f"light.stress_light_{light_idx:03d}"},
                },
            ],
        }
    return scripts


def main():
    # Build all sections
    data = {}

    # Input helpers
    data["input_boolean"] = build_input_booleans()
    data["input_number"] = build_input_numbers()
    data["input_select"] = build_input_selects()
    data["input_text"] = build_input_texts()

    # Template sensors and binary sensors (modern format: list of platform dicts)
    sensors = build_template_sensors()
    binary_sensors = build_template_binary_sensors()
    data["template"] = [
        {"sensor": sensors},
        {"binary_sensor": binary_sensors},
    ]

    # Template lights (legacy platform format)
    data["light"] = [
        {
            "platform": "template",
            "lights": build_template_lights(),
        }
    ]

    # Template switches
    data["switch"] = [
        {
            "platform": "template",
            "switches": build_template_switches(),
        }
    ]

    # Template covers
    data["cover"] = [
        {
            "platform": "template",
            "covers": build_template_covers(),
        }
    ]

    # Template fans
    data["fan"] = [
        {
            "platform": "template",
            "fans": build_template_fans(),
        }
    ]

    # Scenes
    data["scene"] = build_scenes()

    # Scripts
    data["script"] = build_scripts()

    # Write YAML
    output_path = "/var/tmp/vibe-kanban/worktrees/6bd4-ha-blueprint/Woow_ha_blueprint/config/packages/stress_test.yaml"
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    # Custom representer to handle multiline and special chars
    class CustomDumper(yaml.SafeDumper):
        pass

    # Make sure strings with {{ }} are quoted
    def str_representer(dumper, data):
        if '{{' in data or '{%' in data or ':' in data or '\n' in data:
            return dumper.represent_scalar('tag:yaml.org,2002:str', data, style="'")
        return dumper.represent_scalar('tag:yaml.org,2002:str', data)

    CustomDumper.add_representer(str, str_representer)

    with open(output_path, 'w') as f:
        f.write("# =============================================================\n")
        f.write("# Home Assistant Stress Test Package\n")
        f.write("# Auto-generated - ~100 entities per major domain category\n")
        f.write("# =============================================================\n\n")
        yaml.dump(data, f, Dumper=CustomDumper, default_flow_style=False,
                  allow_unicode=True, sort_keys=False, width=120)

    # Count entities
    counts = {
        "input_boolean": len(data["input_boolean"]),
        "input_number": len(data["input_number"]),
        "input_select": len(data["input_select"]),
        "input_text": len(data["input_text"]),
        "template_sensor": len(sensors),
        "template_binary_sensor": len(binary_sensors),
        "template_light": len(data["light"][0]["lights"]),
        "template_switch": len(data["switch"][0]["switches"]),
        "template_cover": len(data["cover"][0]["covers"]),
        "template_fan": len(data["fan"][0]["fans"]),
        "scene": len(data["scene"]),
        "script": len(data["script"]),
    }
    total = sum(counts.values())
    print(f"Generated {output_path}")
    print(f"Total entities: {total}")
    for k, v in counts.items():
        print(f"  {k}: {v}")


if __name__ == "__main__":
    main()
