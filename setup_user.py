#!/usr/bin/env python3
"""
Setup script to create admin user for Home Assistant.
This script waits for HA to start, then uses the onboarding API to create
the initial admin user with credentials admin/admin.
"""

import json
import time
import urllib.request
import urllib.error
import sys

HA_URL = "http://localhost:15123"
MAX_WAIT = 300  # seconds
POLL_INTERVAL = 5  # seconds


def wait_for_ha():
    """Wait for Home Assistant to be ready."""
    print("Waiting for Home Assistant to start...")
    elapsed = 0
    while elapsed < MAX_WAIT:
        try:
            req = urllib.request.Request(f"{HA_URL}/api/")
            urllib.request.urlopen(req, timeout=5)
            print("Home Assistant API is responding.")
            return True
        except urllib.error.HTTPError as e:
            # 401 means HA is up but needs auth - that's fine
            if e.code == 401:
                print("Home Assistant API is responding (auth required).")
                return True
            print(f"  HTTP error {e.code}, retrying...")
        except Exception as e:
            print(f"  Not ready yet ({type(e).__name__}), retrying...")
        time.sleep(POLL_INTERVAL)
        elapsed += POLL_INTERVAL
    print("Timed out waiting for Home Assistant.")
    return False


def check_onboarding():
    """Check if onboarding is still available."""
    try:
        req = urllib.request.Request(f"{HA_URL}/api/onboarding")
        resp = urllib.request.urlopen(req, timeout=10)
        data = json.loads(resp.read().decode())
        print(f"Onboarding status: {data}")
        # Check if 'user' step is still available
        for step in data:
            if step.get("step") == "user" and step.get("done") is False:
                return True
        print("User onboarding step already completed.")
        return False
    except Exception as e:
        print(f"Error checking onboarding: {e}")
        return False


def create_user():
    """Create admin user via onboarding API."""
    payload = json.dumps({
        "client_id": f"{HA_URL}/",
        "name": "admin",
        "username": "admin",
        "password": "admin",
        "language": "zh-Hant",
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{HA_URL}/api/onboarding/users",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        resp = urllib.request.urlopen(req, timeout=30)
        result = json.loads(resp.read().decode())
        print(f"User created successfully!")
        auth_code = result.get("auth_code", "")
        if auth_code:
            print(f"  Auth code received: {auth_code[:20]}...")
        return result
    except urllib.error.HTTPError as e:
        body = e.read().decode()
        print(f"Failed to create user: HTTP {e.code} - {body}")
        return None
    except Exception as e:
        print(f"Failed to create user: {e}")
        return None


def complete_onboarding_steps(auth_token):
    """Complete remaining onboarding steps."""
    steps = [
        ("core_config", {}),
        ("analytics", {}),
    ]

    for step_name, step_data in steps:
        try:
            payload = json.dumps(step_data).encode("utf-8")
            req = urllib.request.Request(
                f"{HA_URL}/api/onboarding/{step_name}",
                data=payload,
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {auth_token}",
                },
                method="POST",
            )
            resp = urllib.request.urlopen(req, timeout=10)
            print(f"  Completed onboarding step: {step_name}")
        except Exception as e:
            print(f"  Step {step_name} skipped or failed: {e}")


def get_auth_token(auth_code):
    """Exchange auth code for access token."""
    payload = json.dumps({
        "client_id": f"{HA_URL}/",
        "code": auth_code,
        "grant_type": "authorization_code",
    }).encode("utf-8")

    req = urllib.request.Request(
        f"{HA_URL}/auth/token",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    try:
        resp = urllib.request.urlopen(req, timeout=10)
        result = json.loads(resp.read().decode())
        return result.get("access_token")
    except Exception as e:
        print(f"  Could not get auth token: {e}")
        return None


def main():
    if not wait_for_ha():
        sys.exit(1)

    # Give HA a bit more time to fully initialize
    print("Waiting a few more seconds for full initialization...")
    time.sleep(10)

    if not check_onboarding():
        print("Onboarding already completed. Admin user may already exist.")
        print("Try logging in with admin/admin at http://localhost:15123")
        sys.exit(0)

    result = create_user()
    if result:
        auth_code = result.get("auth_code", "")
        if auth_code:
            token = get_auth_token(auth_code)
            if token:
                complete_onboarding_steps(token)

        print("\n=== Setup Complete ===")
        print(f"URL:      {HA_URL}")
        print("Username: admin")
        print("Password: admin")
        print("=====================")
    else:
        print("Failed to create admin user.")
        sys.exit(1)


if __name__ == "__main__":
    main()
