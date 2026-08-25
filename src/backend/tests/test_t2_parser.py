import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from app.ai_engine import parser
from app.ai_parser import mock_llm_callback, parse_command, parse_with_fallback, set_llm_callback


def teardown_function():
    set_llm_callback(None)


def assert_task(task, target, action, value, unit, ambiguous=False, conflict=False):
    assert task.target.value == target or task.target == target
    assert task.action.value == action or task.action == action
    assert task.value == value
    assert task.unit.value == unit or task.unit == unit
    assert task.ambiguous is ambiguous
    assert task.conflict is conflict


def test_parse_normal_three_tasks():
    result = parse_command("把主驾车窗打开 10%，座椅加热调到 2 档，再把空调调到 22 度")
    assert result.errors == []
    assert len(result.tasks) == 3
    assert_task(result.tasks[0], "DRIVER_WINDOW", "OPEN", 10, "PERCENT")
    assert_task(result.tasks[1], "SEAT_HEATER", "SET_LEVEL", 2, "LEVEL")
    assert_task(result.tasks[2], "CLIMATE", "SET_TEMPERATURE", 22, "CELSIUS")


def test_window_gap_maps_to_10_percent_ambiguous():
    result = parse_command("把主驾车窗留条缝")
    assert result.errors == []
    assert_task(result.tasks[0], "DRIVER_WINDOW", "OPEN", 10, "PERCENT", ambiguous=True)


def test_window_open_little_maps_to_10_percent_ambiguous():
    result = parse_command("把车窗开一点")
    assert result.errors == []
    assert_task(result.tasks[0], "DRIVER_WINDOW", "OPEN", 10, "PERCENT", ambiguous=True)


def test_close_driver_window_uses_zero_percent():
    result = parse_command("关闭主驾车窗")
    assert result.errors == []
    assert_task(result.tasks[0], "DRIVER_WINDOW", "CLOSE", 0, "PERCENT", ambiguous=False)


def test_seat_heater_little_maps_to_level_1_ambiguous():
    result = parse_command("座椅加热一点")
    assert result.errors == []
    assert_task(result.tasks[0], "SEAT_HEATER", "SET_LEVEL", 1, "LEVEL", ambiguous=True)


def test_climate_lower_little_uses_current_temperature():
    result = parse_command("空调调低一点", current_climate_temperature=24)
    assert result.errors == []
    assert_task(result.tasks[0], "CLIMATE", "SET_TEMPERATURE", 23, "CELSIUS", ambiguous=True)


def test_climate_lower_little_requires_temperature_when_missing():
    result = parse_command("空调调低一点")
    assert result.tasks == []
    assert "current_climate_temperature" in result.errors[0]


def test_too_many_tasks_returns_error():
    result = parse_command("车窗打开，座椅加热2档，空调22度，车窗开一点，座椅加热一点，空调23度")
    assert result.tasks == []
    assert "上限 5" in result.errors[0]


def test_unsupported_device_returns_error():
    result = parse_command("打开天窗")
    assert result.tasks == []
    assert "无法识别的控制对象" in result.errors[0]


def test_invalid_llm_json_enters_fallback():
    set_llm_callback(lambda command: "not json")
    result = parse_command("把主驾车窗打开10%")
    assert result.tasks
    assert result.errors == []
    assert result.used_fallback is True


def test_llm_missing_required_fields_enters_fallback():
    set_llm_callback(lambda command: '{"intents":[{"order":1}],"errors":[]}')
    result = parse_command("把主驾车窗打开10%")
    assert result.tasks
    assert result.errors == []
    assert result.used_fallback is True


def test_llm_unavailable_uses_fallback():
    set_llm_callback(lambda command: (_ for _ in ()).throw(RuntimeError("down")))
    result = parse_command("把主驾车窗打开10%")
    assert result.used_fallback is True
    assert result.tasks


def test_parse_with_fallback_restores_old_callback():
    old_callback = mock_llm_callback
    set_llm_callback(old_callback)
    parse_with_fallback("把主驾车窗打开10%")
    assert parser._llm_callback is old_callback


def test_clear_later_task_overrides_previous_task():
    result = parse_command("先打开主驾车窗 10%，然后关闭主驾车窗")
    assert result.errors == []
    assert len(result.tasks) == 1
    assert_task(result.tasks[0], "DRIVER_WINDOW", "CLOSE", 0, "PERCENT")


def test_unclear_conflict_is_marked():
    result = parse_command("打开还是关闭主驾车窗")
    assert result.errors == []
    assert result.tasks[0].conflict is True
    assert result.tasks[0].ambiguous is True


def test_same_input_is_stable():
    first = parse_command("把主驾车窗留条缝").to_dict()
    second = parse_command("把主驾车窗留条缝").to_dict()
    assert first == second
