# -*- coding: utf-8 -*-
"""ai_engine v2 — 第2层：核心算法

不依赖 LLM，纯确定性代码。
"""
from __future__ import annotations

from .engine_constants import (
    TARGET_DRIVER_WINDOW, TARGET_SEAT_HEATER, TARGET_CLIMATE,
    ACTION_OPEN, ACTION_CLOSE, ACTION_SET_LEVEL, ACTION_SET_TEMPERATURE,
    UNIT_NONE, UNIT_PERCENT,
    TARGET_KEYWORDS,
    WINDOW_ACTION_KEYWORDS,
    AMOUNT_NUMERIC_PATTERNS,
    QUANTIFIER_MAP,
    FUZZY_AMOUNT_MAP,
    DEFAULT_ACTION,
)


def match_target(raw_object: str) -> str | None:
    """自然语言对象 → 设备枚举

    Returns:
        枚举值 (str)，匹配不到返回 None
    """
    if not raw_object:
        return None
    obj = raw_object.strip()
    for target, keywords in TARGET_KEYWORDS.items():
        for kw in keywords:
            if kw in obj:
                return target
    return None


def match_action(target: str, raw_operation: str) -> tuple[str, str | None]:
    """自然语言操作 -> (action, warning)

    核心原则：方向保留。
    - 空调/座椅 -> action 写死（只有一个合法值）
    - 车窗 -> 关键词匹配 OPEN/CLOSE
    - 匹配失败 -> 返回默认 action + warning
    """
    op = raw_operation.strip() if raw_operation else ""

    if target == TARGET_CLIMATE:
        return ACTION_SET_TEMPERATURE, None
    if target == TARGET_SEAT_HEATER:
        return ACTION_SET_LEVEL, None

    if target == TARGET_DRIVER_WINDOW:
        for action, keywords in WINDOW_ACTION_KEYWORDS.items():
            for kw in keywords:
                if kw in op:
                    return action, None
        hint = f"无法确定操作方向（用户表达为「{op}」），默认假设为打开"
        return DEFAULT_ACTION[TARGET_DRIVER_WINDOW], hint

    return ACTION_OPEN, None


def parse_amount(raw_amount: str | None) -> tuple[int | None, str, bool]:
    """自然语言参数 -> (value, unit, ambiguous)

    4 级优先级：
    1. 数值正则提取
    2. 量词精确映射
    3. 模糊映射（子串匹配，兼容降级路径）
    4. 放弃 -> (None, NONE, True)
    """
    if not raw_amount or not str(raw_amount).strip():
        return None, UNIT_NONE, True

    amount = str(raw_amount).strip()

    # 1. 数值正则
    for pattern, extractor in AMOUNT_NUMERIC_PATTERNS:
        m = pattern.search(amount)
        if m:
            value, unit = extractor(m)
            return value, (unit if unit else UNIT_NONE), False

    # 2. 量词精确映射
    if amount in QUANTIFIER_MAP:
        value, unit = QUANTIFIER_MAP[amount]
        return value, unit, False

    # 3. 模糊映射（子串匹配）
    for keyword, (val, u) in FUZZY_AMOUNT_MAP.items():
        if keyword in amount:
            return val, u, True

    # 4. 放弃
    return None, UNIT_NONE, True


def apply_clear_overrides(tasks: list) -> list:
    """保留同一设备的明确后一任务，避免把清晰覆盖误标为冲突。"""
    if len(tasks) < 2:
        return tasks

    latest_by_target = {}
    for task in tasks:
        latest_by_target[task.target] = task

    kept = []
    seen = set()
    for task in tasks:
        if latest_by_target[task.target] is task and task.target not in seen:
            kept.append(task)
            seen.add(task.target)

    for index, task in enumerate(kept, start=1):
        task.task_id = f"task-{index:02d}"
        task.order = index
    return kept


def detect_conflicts(tasks: list) -> None:
    """只保留真正无法判断的冲突标记。

    当前可确定的同设备连续操作由 apply_clear_overrides 处理。
    """
    return None


def split_command(command: str) -> list[str]:
    """降级路径：将指令按标点和连接词切分为子句"""
    import re
    if not command or not command.strip():
        return []
    parts = re.split(r'[，,]|再把|然后|并|并且|而且|、', command)
    return [p.strip() for p in parts if p.strip()]
