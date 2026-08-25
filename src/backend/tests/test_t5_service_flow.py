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
            "vehicle_state": {"speed_kmh": speed},
            "device_faults": faults or [],
        },
    )


def execute(request_id, confirmations=None, speed=30):
    return client.post(
        "/api/command/execute",
        json={
            "request_id": request_id,
            "confirmations": confirmations or [],
            "current_vehicle_state": {"speed_kmh": speed},
        },
    )


def test_normal_main_path_all_success():
    response = analyze("把主驾车窗打开 10%，座椅加热调到 2 档，再把空调调到 22 度")
    body = response.json()
    assert response.status_code == 200
    assert len(body["tasks"]) == 3

    final = execute(body["request_id"]).json()
    assert final["summary"]["total"] == 3
    assert final["summary"]["success"] == 3
    assert all(item["final_status"] == "EXECUTE" for item in final["results"])


def test_ambiguous_confirmation_then_success():
    body = analyze("把主驾车窗留条缝").json()
    assert body["decisions"][0]["decision"] == "REQUIRE_CONFIRMATION"

    final = execute(body["request_id"], [{"task_id": "task-01", "confirmed": True}], 30).json()
    assert final["results"][0]["final_status"] == "EXECUTE"
    assert final["results"][0]["matched_rule"] == "CONFIRMATION-USER-ACCEPT"


def test_user_cancel_rejects_current_task_and_independent_task_continues():
    body = analyze("把主驾车窗留条缝，再把空调调到22度").json()
    final = execute(body["request_id"], [{"task_id": "task-01", "confirmed": False}], 30).json()
    statuses = {item["task_id"]: item["final_status"] for item in final["results"]}
    assert statuses["task-01"] == "REJECT"
    assert statuses["task-02"] == "EXECUTE"


def test_permission_failure_initial_and_final_reject():
    body = analyze("打开主驾车窗", role="TEMPORARY_GUEST", speed=20).json()
    assert body["decisions"][0]["decision"] == "REJECT"
    final = execute(body["request_id"], [], 20).json()
    assert final["results"][0]["final_status"] == "REJECT"
    assert final["results"][0]["matched_rule"] == "PERM-WINDOW-GUEST-DENY"


def test_high_speed_10_percent_confirmed_can_execute_without_loop():
    body = analyze("把主驾车窗打开 10%", speed=60).json()
    assert body["decisions"][0]["decision"] == "REQUIRE_CONFIRMATION"
    final = execute(body["request_id"], [{"task_id": "task-01", "confirmed": True}], 60).json()
    assert final["results"][0]["final_status"] == "EXECUTE"
    assert final["results"][0]["matched_rule"] == "CONFIRMATION-USER-ACCEPT"


def test_high_speed_over_10_percent_rejects():
    body = analyze("把主驾车窗打开 11%", speed=60).json()
    assert body["decisions"][0]["decision"] == "REJECT"
    assert body["decisions"][0]["matched_rule"] == "SPEED-WINDOW-HIGH-GT-10"


def test_pre_execution_speed_change_rechecks_and_rejects():
    body = analyze("把主驾车窗打开 20%", speed=30).json()
    assert body["decisions"][0]["decision"] == "EXECUTE"
    final = execute(body["request_id"], [], 65).json()
    assert final["results"][0]["final_status"] == "REJECT"
    assert final["results"][0]["matched_rule"] == "SPEED-WINDOW-HIGH-GT-10"


def test_known_fault_failed_and_independent_task_continues():
    body = analyze("把空调调到22度，再把座椅加热调到2档", speed=30, faults=["SEAT_HEATER"]).json()
    final = execute(body["request_id"], [], 30).json()
    statuses = {item["task_id"]: item["final_status"] for item in final["results"]}
    assert "FAILED" in statuses.values()
    assert "EXECUTE" in statuses.values()
    assert final["summary"]["failed"] == 1
    assert final["summary"]["success"] == 1


def test_unknown_request_id_returns_clear_error():
    response = execute("req-missing")
    assert response.status_code == 404
    assert response.json()["detail"]["error_code"] == "REQUEST_NOT_FOUND"


def test_unknown_task_id_returns_clear_error():
    body = analyze("把主驾车窗留条缝").json()
    response = execute(body["request_id"], [{"task_id": "task-missing", "confirmed": True}], 30)
    assert response.status_code == 400
    assert response.json()["detail"]["error_code"] == "INVALID_CONFIRMATION"


def test_duplicate_confirmation_returns_clear_error():
    body = analyze("把主驾车窗留条缝").json()
    response = execute(
        body["request_id"],
        [
            {"task_id": "task-01", "confirmed": True},
            {"task_id": "task-01", "confirmed": False},
        ],
        30,
    )
    assert response.status_code == 400
    assert response.json()["detail"]["error_code"] == "INVALID_CONFIRMATION"


def test_process_log_contains_required_steps():
    body = analyze("把主驾车窗留条缝").json()
    final = execute(body["request_id"], [{"task_id": "task-01", "confirmed": True}], 30).json()
    steps = [item["step"] for item in final["process_log"]]
    assert "analyze.request_received" in steps
    assert "analyze.tasks_created" in steps
    assert "analyze.initial_decisions" in steps
    assert "execute.confirmations_received" in steps
    assert "execute.latest_vehicle_state" in steps
    assert "execute.final_results" in steps
