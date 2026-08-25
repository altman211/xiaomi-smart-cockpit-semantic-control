# -*- coding: utf-8 -*-
"""ai_engine v2 — 主解析器

LLM可用: 用户输入 -> [第1层] LLM -> Intent -> [第2层] 算法 -> Task
LLM不可用: 用户输入 -> split_command() -> [第2层] 算法 -> Task (used_fallback=True)
"""
from __future__ import annotations
import inspect
import json, re
from typing import Callable, Optional

from ..schemas import Action, StructuredTask as Task, Target, Unit
from .engine_constants import (
    ACTION_CLOSE,
    ACTION_OPEN,
    ACTION_SET_LEVEL,
    ACTION_SET_TEMPERATURE,
    TARGET_DRIVER_WINDOW,
    TARGET_CLIMATE,
    TARGET_SEAT_HEATER,
    UNIT_CELSIUS,
    UNIT_LEVEL,
    UNIT_NONE,
    UNIT_PERCENT,
)
from .layer2 import (
    match_target, match_action, parse_amount,
    apply_clear_overrides, detect_conflicts, split_command,
)

MAX_TASK_COUNT = 5

LlmCallback = Callable[..., str]
_llm_callback: Optional[LlmCallback] = None


def set_llm_callback(callback: Optional[LlmCallback]) -> None:
    global _llm_callback
    _llm_callback = callback


# ================================================================
# ParseResult
# ================================================================

class ParseResult:
    tasks: list[Task]
    errors: list[str]
    warnings: list[str]
    used_fallback: bool
    raw_llm_output: Optional[str]

    def __init__(self):
        self.tasks = []
        self.errors = []
        self.warnings = []
        self.used_fallback = False
        self.raw_llm_output = None

    @property
    def is_valid(self) -> bool:
        return len(self.errors) == 0 and len(self.tasks) > 0

    @property
    def requires_confirmation(self) -> bool:
        return any(t.ambiguous or t.conflict for t in self.tasks)

    def to_dict(self) -> dict:
        return {
            "tasks": [t.model_dump(mode="json") for t in self.tasks],
            "errors": self.errors,
            "warnings": self.warnings,
            "used_fallback": self.used_fallback,
        }


# ================================================================
# 主入口
# ================================================================

def parse_command(command: str, current_climate_temperature: int | float | None = None) -> ParseResult:
    result = ParseResult()

    if not command or not command.strip():
        result.errors.append("指令为空")
        return result

    if len(command) > 500:
        result.errors.append(f"指令过长（{len(command)} 字符），上限 500 字符")
        return result

    intents, intent_errors, raw_output = _call_layer1(command, current_climate_temperature)
    result.raw_llm_output = raw_output

    if intents == [] and intent_errors and any("上限" in e for e in intent_errors):
        result.errors.extend(intent_errors)
        return result

    if intents is None:
        if intent_errors:
            result.warnings.extend(intent_errors)
        result.warnings.append("LLM 不可用或输出不可用，进入降级路径")
        intents, fallback_errors = _degradation_layer1(command)
        result.used_fallback = True
        result.raw_llm_output = command  # 降级路径下保留原始输入便于调试
        intent_errors = fallback_errors

    tasks, layer2_warnings, layer2_errors = _call_layer2(intents, current_climate_temperature)

    if not tasks and layer2_errors and not result.used_fallback and raw_output is not None:
        result.warnings.extend(intent_errors)
        result.warnings.extend(layer2_errors)
        result.warnings.append("LLM 结构化结果无法映射到当前枚举，进入降级路径")
        intents, intent_errors = _degradation_layer1(command)
        result.used_fallback = True
        result.raw_llm_output = command
        tasks, layer2_warnings, layer2_errors = _call_layer2(intents, current_climate_temperature)

    result.tasks = tasks
    result.warnings.extend(layer2_warnings)
    result.errors.extend(intent_errors)
    result.errors.extend(layer2_errors)

    if not result.used_fallback:
        result.warnings.extend([e for e in intent_errors if e not in result.errors])

    return result


# ================================================================
# 第1层：LLM 调用
# ================================================================

def _call_layer1(command: str, current_climate_temperature: int | float | None = None) -> tuple[list[dict] | None, list[str], str | None]:
    if not _llm_callback:
        return None, [], None
    try:
        if _callback_accepts_context(_llm_callback):
            raw_output = _llm_callback(command, current_climate_temperature=current_climate_temperature)
        else:
            raw_output = _llm_callback(command)
        intents, errors = _parse_intent_json(raw_output)
        return intents, errors, raw_output
    except Exception as e:
        return None, [f"LLM 调用异常: {e}"], None


def _callback_accepts_context(callback: LlmCallback) -> bool:
    try:
        signature = inspect.signature(callback)
    except (TypeError, ValueError):
        return False
    return "current_climate_temperature" in signature.parameters


def _parse_intent_json(raw_text: str) -> tuple[list[dict] | None, list[str]]:
    if not raw_text or not raw_text.strip():
        return None, ["AI 输出为空"]

    text = raw_text.strip()

    m = re.search(r'```(?:json)?\s*\n?(.*?)\n?```', text, re.DOTALL)
    if m:
        text = m.group(1).strip()

    first = text.find('{')
    last = text.rfind('}')
    if first != -1 and last != -1 and last > first:
        text = text[first:last + 1]

    try:
        data = json.loads(text)
    except json.JSONDecodeError as e:
        return None, [f"AI 输出 JSON 解析失败: {e}"]

    if "tasks" in data:
        tasks = data.get("tasks", [])
        errors = data.get("errors", [])
        if not isinstance(tasks, list):
            return None, ["AI 输出中 tasks 不是数组"]
        if not tasks:
            return None, ["AI 输出 tasks 为空"]
        if len(tasks) > MAX_TASK_COUNT:
            return [], [f"指令包含 {len(tasks)} 个任务（上限 {MAX_TASK_COUNT}），请拆分指令"]
        return [_normalize_llm_task(item, index + 1) for index, item in enumerate(tasks)], list(errors) if isinstance(errors, list) else []

    intents = data.get("intents", [])
    errors = data.get("errors", [])

    if not isinstance(intents, list):
        return None, ["AI 输出中 intents 不是数组"]

    if len(intents) > MAX_TASK_COUNT:
        return [], [f"指令包含 {len(intents)} 个意图（上限 {MAX_TASK_COUNT}），请拆分指令"]

    return intents, list(errors) if isinstance(errors, list) else []


def _normalize_llm_task(item: dict, order: int) -> dict:
    if not isinstance(item, dict):
        return {"order": order, "target": None, "action": None, "value": None, "unit": None}
    return {
        "__structured_task__": True,
        "order": item.get("order", order),
        "target": item.get("target"),
        "action": item.get("action"),
        "value": item.get("value"),
        "unit": item.get("unit"),
        "ambiguous": bool(item.get("ambiguous", False)),
        "conflict": bool(item.get("conflict", False)),
    }


# ================================================================
# 降级路径
# ================================================================

def _degradation_layer1(command: str) -> tuple[list[dict], list[str]]:
    segments = split_command(command)
    if not segments:
        return [], ["指令为空或无法解析"]

    intents = []
    for i, seg in enumerate(segments):
        intents.append({
            "order": i + 1,
            "object": seg,
            "operation": seg,
            "amount": seg,
        })

    if len(intents) > MAX_TASK_COUNT:
        return [], [f"指令包含 {len(intents)} 个意图（上限 {MAX_TASK_COUNT}），请拆分指令"]

    return intents, []


# ================================================================
# 第2层：算法处理 Intent -> Task
# ================================================================

def _build_structured_task(
    intent: dict,
    task_id: str,
    order: int,
    current_climate_temperature: int | float | None = None,
) -> tuple[Task | None, str | None]:
    try:
        target = Target(intent.get("target")).value
        action = Action(intent.get("action")).value
        unit = Unit(intent.get("unit")).value
    except ValueError as exc:
        return None, f"intent[{order}]: 未知枚举，已跳过: {exc}"

    value = intent.get("value")
    ambiguous = bool(intent.get("ambiguous", False))
    conflict = bool(intent.get("conflict", False))

    if target == TARGET_CLIMATE and action == ACTION_SET_TEMPERATURE and unit == UNIT_CELSIUS and value is None:
        if current_climate_temperature is None:
            return None, f"intent[{order}]: 空调相对温度需要 current_climate_temperature"
        value = current_climate_temperature - 1
        ambiguous = True

    if target == TARGET_DRIVER_WINDOW and action == ACTION_CLOSE:
        value = 0
        unit = UNIT_PERCENT
        ambiguous = False

    allowed_units = {
        (TARGET_DRIVER_WINDOW, ACTION_OPEN): UNIT_PERCENT,
        (TARGET_DRIVER_WINDOW, ACTION_CLOSE): UNIT_PERCENT,
        (TARGET_SEAT_HEATER, ACTION_SET_LEVEL): UNIT_LEVEL,
        (TARGET_CLIMATE, ACTION_SET_TEMPERATURE): UNIT_CELSIUS,
    }
    expected_unit = allowed_units.get((target, action))
    if expected_unit is None:
        return None, f"intent[{order}]: target/action 不匹配，已跳过"
    if unit != expected_unit:
        return None, f"intent[{order}]: value/unit 不匹配，已跳过"
    if value is None:
        return None, f"intent[{order}]: 缺少可执行参数，已跳过"

    try:
        task = Task(
            task_id=task_id,
            target=target,
            action=action,
            value=value,
            unit=unit,
            order=order,
            ambiguous=ambiguous,
            conflict=conflict,
        )
    except Exception as exc:
        return None, f"intent[{order}]: 结构化任务校验失败，已跳过: {exc}"
    return task, None


def _call_layer2(intents: list[dict], current_climate_temperature: int | float | None = None) -> tuple[list[Task], list[str], list[str]]:
    tasks = []
    warnings = []
    errors = []

    for intent in intents:
        try:
            order = int(intent.get("order", len(tasks) + 1))
        except (ValueError, TypeError):
            order = len(tasks) + 1

        if intent.get("__structured_task__"):
            task, error = _build_structured_task(intent, f"task-{len(tasks) + 1:02d}", order, current_climate_temperature)
            if error:
                errors.append(error)
                continue
            tasks.append(task)
            continue

        raw_object = str(intent.get("object", ""))
        raw_operation = str(intent.get("operation", ""))
        raw_amount = intent.get("amount")

        target = match_target(raw_object)
        if target is None:
            errors.append(f"intent[{order}]: 无法识别的控制对象 '{raw_object}'，已跳过")
            continue

        action, action_warning = match_action(target, raw_operation)
        uncertain_conflict = (
            target == TARGET_DRIVER_WINDOW
            and ("还是" in raw_operation or "或者" in raw_operation)
            and any(word in raw_operation for word in ["开", "打开"])
            and any(word in raw_operation for word in ["关", "关闭"])
        )
        # task_id 保持连续编号（跳过失败的 intent 不留空号）
        task_id = f"task-{len(tasks) + 1:02d}"
        if action_warning:
            warnings.append(f"{task_id}: {action_warning}")

        value, unit, ambiguous = parse_amount(raw_amount)

        if target == TARGET_CLIMATE and unit == UNIT_CELSIUS and value is None:
            if current_climate_temperature is None:
                errors.append(f"intent[{order}]: 空调模糊温度需要 current_climate_temperature")
                continue
            value = current_climate_temperature - 1
            ambiguous = True

        if action == ACTION_CLOSE:
            value = 0
            unit = UNIT_PERCENT
            ambiguous = False

        if target == TARGET_DRIVER_WINDOW and action == ACTION_OPEN and value is None:
            value = 50
            unit = UNIT_PERCENT
            ambiguous = False

        if value is None:
            errors.append(f"intent[{order}]: 缺少可执行参数，已跳过")
            continue

        if action_warning:
            ambiguous = True

        task = Task(
            task_id=task_id, target=target, action=action,
            value=value, unit=unit if unit else UNIT_NONE,
            order=order, ambiguous=ambiguous or uncertain_conflict, conflict=uncertain_conflict,
        )
        tasks.append(task)

    tasks = apply_clear_overrides(tasks)
    detect_conflicts(tasks)
    return tasks, warnings, errors
