# -*- coding: utf-8 -*-
"""ai_engine v2 专属映射表

扩展 shared/constants.py（已冻结），不修改 shared 目录。
"""
from __future__ import annotations
import re as _re

TARGET_DRIVER_WINDOW = "DRIVER_WINDOW"
TARGET_SEAT_HEATER = "SEAT_HEATER"
TARGET_CLIMATE = "CLIMATE"

ACTION_OPEN = "OPEN"
ACTION_CLOSE = "CLOSE"
ACTION_SET_LEVEL = "SET_LEVEL"
ACTION_SET_TEMPERATURE = "SET_TEMPERATURE"

UNIT_PERCENT = "PERCENT"
UNIT_LEVEL = "LEVEL"
UNIT_CELSIUS = "CELSIUS"
UNIT_NONE = "NONE"

# match_target 按 dict 插入顺序遍历（Python 3.7+ 保证），顺序 = 匹配优先级
TARGET_KEYWORDS = {
    TARGET_DRIVER_WINDOW: ["主驾车窗", "车窗", "窗户", "驾驶座车窗"],
    TARGET_SEAT_HEATER: ["座椅加热", "座椅", "座垫加热", "座椅温度"],
    TARGET_CLIMATE: ["空调", "温度", "冷气", "暖气", "制冷", "制热", "空调温度"],
}

WINDOW_ACTION_KEYWORDS = {
    ACTION_OPEN: ["开", "打开", "降", "降下", "放下", "开大"],
    ACTION_CLOSE: ["关", "关闭", "升", "升起", "关上", "关小", "整小", "升上去"],
}

AMOUNT_NUMERIC_PATTERNS = [
    (_re.compile(r'(\d+)\s*[%％]'),          lambda m: (int(m.group(1)), UNIT_PERCENT)),
    (_re.compile(r'(\d+)\s*档'),             lambda m: (int(m.group(1)), UNIT_LEVEL)),
    (_re.compile(r'(\d+)\s*度'),             lambda m: (int(m.group(1)), UNIT_CELSIUS)),
    (_re.compile(r'(\d+)\s*°\s*[Cc]'),       lambda m: (int(m.group(1)), UNIT_CELSIUS)),
    (_re.compile(r'(\d+)'),                  lambda m: (int(m.group(1)), None)),
]

QUANTIFIER_MAP = {
    "一半":   (50, UNIT_PERCENT),
    "全开":   (100, UNIT_PERCENT),
    "全部打开": (100, UNIT_PERCENT),
    "关闭":   (0, UNIT_PERCENT),
    "关上":   (0, UNIT_PERCENT),
    "关掉":   (0, UNIT_LEVEL),
}

FUZZY_AMOUNT_MAP = {
    "留条缝":  (10, UNIT_PERCENT),
    "开一点":  (10, UNIT_PERCENT),
    "开条缝":  (10, UNIT_PERCENT),
    "留一点":  (10, UNIT_PERCENT),
    "加热一点": (1, UNIT_LEVEL),
    "座椅加热一点": (1, UNIT_LEVEL),
    "凉快点":  (None, UNIT_CELSIUS),
    "暖和点":  (None, UNIT_CELSIUS),
    "调低一点": (None, UNIT_CELSIUS),
}

DEFAULT_ACTION = {
    TARGET_DRIVER_WINDOW: ACTION_OPEN,
    TARGET_SEAT_HEATER: ACTION_SET_LEVEL,
    TARGET_CLIMATE: ACTION_SET_TEMPERATURE,
}
