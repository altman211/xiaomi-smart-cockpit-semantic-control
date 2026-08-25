import os
import sys

from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.main import app
from app.store import clear_store


client = TestClient(app)


def setup_function():
    clear_store()


def analyze(command, role="OWNER", speed=30, faults=None):
    return client.post(
        "/api/command/analyze",
        json={
            "command": command,
            "user_role": role,
            "vehicle_state": {"speed_kmh": speed, "current_climate_temperature": 24},
            "device_faults": faults or [],
        },
    )


def test_t2_normal_output_enters_t3():
    response = analyze("把主驾车窗打开10%")
    assert response.status_code == 200
    body = response.json()
    assert body["tasks"][0]["target"] == "DRIVER_WINDOW"
    assert body["decisions"][0]["matched_rule"] == "RULE-EXECUTE"


def test_t2_error_does_not_enter_t3():
    response = analyze("打开天窗")
    assert response.status_code == 400
    assert response.json()["detail"]["error_code"] == "UNSUPPORTED_TARGET"
    assert "decisions" not in response.json()


def test_fuzzy_window_returns_confirmation_from_t3():
    response = analyze("把主驾车窗留条缝")
    assert response.status_code == 200
    decision = response.json()["decisions"][0]
    assert decision["decision"] == "REQUIRE_CONFIRMATION"
    assert decision["matched_rule"] == "AMBIG-REQUIRE-CONFIRMATION"


def test_guest_window_returns_reject_from_t3():
    response = analyze("打开主驾车窗", role="TEMPORARY_GUEST", speed=20)
    assert response.status_code == 200
    decision = response.json()["decisions"][0]
    assert decision["decision"] == "REJECT"
    assert decision["matched_rule"] == "PERM-WINDOW-GUEST-DENY"


def test_known_fault_returns_failed_from_t3():
    response = analyze("座椅加热调到2档", faults=["SEAT_HEATER"])
    assert response.status_code == 200
    decision = response.json()["decisions"][0]
    assert decision["decision"] == "FAILED"
    assert decision["matched_rule"] == "FAULT-KNOWN-SEAT_HEATER"


def test_high_speed_10_returns_confirmation_from_t3():
    response = analyze("把主驾车窗打开10%", speed=60)
    assert response.status_code == 200
    decision = response.json()["decisions"][0]
    assert decision["decision"] == "REQUIRE_CONFIRMATION"
    assert decision["matched_rule"] == "SPEED-WINDOW-HIGH-LE-10"


def test_high_speed_11_returns_reject_from_t3():
    response = analyze("把主驾车窗打开11%", speed=60)
    assert response.status_code == 200
    decision = response.json()["decisions"][0]
    assert decision["decision"] == "REJECT"
    assert decision["matched_rule"] == "SPEED-WINDOW-HIGH-GT-10"


def test_close_value_zero_passes_t3_parameter_check():
    response = analyze("关闭主驾车窗", speed=30)
    assert response.status_code == 200
    task = response.json()["tasks"][0]
    assert task["action"] == "CLOSE"
    assert task["value"] == 0
    assert task["unit"] == "PERCENT"
    assert response.json()["decisions"][0]["decision"] == "EXECUTE"


def test_climate_lower_little_enters_t3_with_computed_temperature():
    response = analyze("空调调低一点")
    assert response.status_code == 200
    task = response.json()["tasks"][0]
    assert task["target"] == "CLIMATE"
    assert task["action"] == "SET_TEMPERATURE"
    assert task["value"] == 23
    assert task["unit"] == "CELSIUS"
    assert task["ambiguous"] is True
    assert response.json()["decisions"][0]["decision"] == "REQUIRE_CONFIRMATION"


def test_requires_confirmation_comes_from_t3_decision():
    response = analyze("把主驾车窗留条缝")
    assert response.status_code == 200
    decision = response.json()["decisions"][0]
    assert decision["decision"] == "REQUIRE_CONFIRMATION"
    assert decision["matched_rule"].startswith("AMBIG-")
