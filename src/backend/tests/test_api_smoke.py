import os
import sys

from fastapi.testclient import TestClient
import pytest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.main import app


client = TestClient(app)


def analyze_payload(command="把主驾车窗留条缝"):
    return {
        "command": command,
        "user_role": "OWNER",
        "vehicle_state": {"speed_kmh": 30},
        "device_faults": [],
    }


def test_health_ok():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.parametrize("origin", ["http://localhost:5173", "http://127.0.0.1:5173"])
def test_cors_allows_local_frontend_origins(origin):
    response = client.options(
        "/health",
        headers={
            "Origin": origin,
            "Access-Control-Request-Method": "GET",
        },
    )
    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == origin


def test_analyze_accepts_valid_request_and_returns_request_id():
    response = client.post("/api/command/analyze", json=analyze_payload())
    body = response.json()
    assert response.status_code == 200
    assert body["request_id"].startswith("req-")


def test_analyze_returns_tasks():
    response = client.post("/api/command/analyze", json=analyze_payload())
    body = response.json()
    assert body["tasks"]
    assert body["tasks"][0]["target"] == "DRIVER_WINDOW"


def test_analyze_decision_comes_from_t3():
    response = client.post("/api/command/analyze", json=analyze_payload())
    decision = response.json()["decisions"][0]
    assert decision["decision"] == "REQUIRE_CONFIRMATION"
    assert decision["matched_rule"] == "AMBIG-REQUIRE-CONFIRMATION"


def test_execute_by_request_id():
    analyze = client.post("/api/command/analyze", json=analyze_payload()).json()
    response = client.post(
        "/api/command/execute",
        json={
            "request_id": analyze["request_id"],
            "confirmations": [{"task_id": "task-01", "confirmed": True}],
            "current_vehicle_state": {"speed_kmh": 30},
        },
    )
    assert response.status_code == 200
    assert response.json()["results"][0]["final_status"] == "EXECUTE"
    assert response.json()["summary"]["success"] == 1


def test_cancel_confirmation_returns_reject():
    analyze = client.post("/api/command/analyze", json=analyze_payload()).json()
    response = client.post(
        "/api/command/execute",
        json={
            "request_id": analyze["request_id"],
            "confirmations": [{"task_id": "task-01", "confirmed": False}],
            "current_vehicle_state": {"speed_kmh": 30},
        },
    )
    result = response.json()["results"][0]
    assert result["final_status"] == "REJECT"
    assert result["matched_rule"] == "CONFIRMATION-USER-CANCEL"


def test_execute_rechecks_latest_speed():
    analyze = client.post("/api/command/analyze", json=analyze_payload("把主驾车窗打开 50%")).json()
    response = client.post(
        "/api/command/execute",
        json={
            "request_id": analyze["request_id"],
            "confirmations": [],
            "current_vehicle_state": {"speed_kmh": 60},
        },
    )
    result = response.json()["results"][0]
    assert result["final_status"] == "REJECT"
    assert result["matched_rule"] == "SPEED-WINDOW-HIGH-GT-10"


def test_unknown_request_id_returns_error():
    response = client.post(
        "/api/command/execute",
        json={
            "request_id": "req-missing",
            "confirmations": [],
            "current_vehicle_state": {"speed_kmh": 30},
        },
    )
    assert response.status_code == 404
    assert response.json()["detail"]["error_code"] == "REQUEST_NOT_FOUND"


def test_pydantic_rejects_invalid_enum():
    response = client.post(
        "/api/command/analyze",
        json={**analyze_payload(), "user_role": "guest"},
    )
    assert response.status_code == 422


def test_pydantic_rejects_missing_field():
    payload = analyze_payload()
    payload.pop("command")
    response = client.post("/api/command/analyze", json=payload)
    assert response.status_code == 422
