import json
import os
import sys

import httpx
import pytest
from fastapi.testclient import TestClient

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.ai_engine import llm_client
from app.ai_parser import parse_command, set_llm_callback
from app.config import LlmSettings
from app.main import app
from app.store import clear_store


client = TestClient(app)


def teardown_function():
    set_llm_callback(None)
    clear_store()


def _settings(max_retries=0):
    return LlmSettings(
        ai_mode="real",
        api_key="secret-test-key",
        base_url="https://example.test/v1/chat/completions",
        model="test-model",
        timeout=0.1,
        max_retries=max_retries,
    )


def _task_json(extra=None):
    task = {
        "target": "DRIVER_WINDOW",
        "action": "OPEN",
        "value": 10,
        "unit": "PERCENT",
        "order": 1,
        "ambiguous": False,
        "conflict": False,
    }
    if extra:
        task.update(extra)
    return json.dumps({"tasks": [task]}, ensure_ascii=False)


def test_ai_mode_mock_does_not_call_external_api(monkeypatch):
    monkeypatch.setenv("AI_MODE", "mock")
    monkeypatch.setenv("MINIMAX_API_KEY", "secret-test-key")
    monkeypatch.setattr(llm_client, "_post_chat_completion", lambda *_: pytest.fail("external API called"))

    with pytest.raises(llm_client.LlmClientError, match="AI_MODE_NOT_REAL"):
        llm_client.llm_callback("把主驾车窗打开10%")


def test_ai_mode_real_callback_returns_content(monkeypatch):
    monkeypatch.setenv("AI_MODE", "real")
    monkeypatch.setenv("MINIMAX_API_KEY", "secret-test-key")
    monkeypatch.setattr(
        llm_client,
        "_post_chat_completion",
        lambda *_: {"choices": [{"message": {"content": _task_json()}}]},
    )

    assert "DRIVER_WINDOW" in llm_client.llm_callback("把主驾车窗打开10%")


def test_markdown_json_tasks_are_parsed():
    set_llm_callback(lambda command: f"```json\n{_task_json()}\n```")

    result = parse_command("把主驾车窗打开10%")

    assert result.errors == []
    assert result.tasks[0].target.value == "DRIVER_WINDOW"
    assert result.tasks[0].action.value == "OPEN"


def test_invalid_json_enters_fallback():
    set_llm_callback(lambda command: "not json")

    result = parse_command("把主驾车窗打开10%")

    assert result.used_fallback is True
    assert result.errors == []
    assert result.tasks[0].target.value == "DRIVER_WINDOW"


def test_timeout_enters_fallback():
    set_llm_callback(lambda command: (_ for _ in ()).throw(httpx.TimeoutException("timeout")))

    result = parse_command("把主驾车窗打开10%")

    assert result.used_fallback is True
    assert result.tasks


def test_http_401_enters_fallback():
    set_llm_callback(lambda command: (_ for _ in ()).throw(llm_client.LlmClientError("HTTPStatusError")))

    result = parse_command("把主驾车窗打开10%")

    assert result.used_fallback is True
    assert result.tasks


def test_http_429_retries_then_succeeds(monkeypatch):
    calls = {"count": 0}
    request = httpx.Request("POST", "https://example.test")
    response = httpx.Response(429, request=request)

    def fake_post(*_):
        calls["count"] += 1
        if calls["count"] == 1:
            raise httpx.HTTPStatusError("rate limited", request=request, response=response)
        return {"choices": [{"message": {"content": _task_json()}}]}

    monkeypatch.setattr(llm_client, "_post_chat_completion", fake_post)

    assert "DRIVER_WINDOW" in llm_client.call_llm_api([], _settings(max_retries=1))
    assert calls["count"] == 2


def test_http_500_retries_then_fallback(monkeypatch):
    request = httpx.Request("POST", "https://example.test")
    response = httpx.Response(500, request=request)
    monkeypatch.setattr(
        llm_client,
        "_post_chat_completion",
        lambda *_: (_ for _ in ()).throw(httpx.HTTPStatusError("server error", request=request, response=response)),
    )

    with pytest.raises(llm_client.LlmClientError):
        llm_client.call_llm_api([], _settings(max_retries=1))
    assert llm_client.LAST_CALL_STATS is not None
    assert llm_client.LAST_CALL_STATS.success is False


def test_missing_api_key_enters_fallback(monkeypatch):
    monkeypatch.setenv("AI_MODE", "real")
    monkeypatch.setenv("MINIMAX_API_KEY", "")
    set_llm_callback(llm_client.llm_callback)

    result = parse_command("把主驾车窗打开10%")

    assert result.used_fallback is True
    assert result.tasks


def test_log_does_not_contain_api_key(monkeypatch, caplog):
    monkeypatch.setattr(
        llm_client,
        "_post_chat_completion",
        lambda *_: (_ for _ in ()).throw(llm_client.LlmClientError("boom")),
    )

    with pytest.raises(llm_client.LlmClientError):
        llm_client.call_llm_api([], _settings())

    assert "secret-test-key" not in caplog.text


def test_model_decision_is_ignored_and_t3_decides():
    set_llm_callback(lambda command: _task_json({"decision": "REJECT", "matched_rule": "MODEL-RULE"}))

    response = client.post(
        "/api/command/analyze",
        json={
            "command": "把主驾车窗打开10%",
            "user_role": "OWNER",
            "vehicle_state": {"speed_kmh": 30, "current_climate_temperature": 24},
            "device_faults": [],
        },
    )

    assert response.status_code == 200
    assert response.json()["decisions"][0]["decision"] == "EXECUTE"
    assert response.json()["decisions"][0]["matched_rule"] == "RULE-EXECUTE"


def test_unknown_enum_enters_fallback():
    set_llm_callback(lambda command: json.dumps({"tasks": [{**json.loads(_task_json())["tasks"][0], "target": "SUNROOF"}]}))

    result = parse_command("把主驾车窗打开10%")

    assert result.used_fallback is True
    assert result.errors == []
    assert result.tasks[0].target.value == "DRIVER_WINDOW"
