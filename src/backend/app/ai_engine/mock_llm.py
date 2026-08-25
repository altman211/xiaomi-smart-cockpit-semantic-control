# -*- coding: utf-8 -*-
"""ai_engine v2 — Mock LLM test stub

Simulates LLM returning Intent JSON for offline verification.
"""
from __future__ import annotations
import json, re


def mock_llm_callback(command: str) -> str:
    """Simulate LLM returning Intent JSON"""
    if not command or not command.strip():
        return json.dumps({"intents": [], "errors": ["指令为空"]}, ensure_ascii=False)

    segments = _split(command)

    if len(segments) > 5:
        return json.dumps({"intents": [], "errors": ["指令包含超过5个意图，请拆分指令"]}, ensure_ascii=False)

    intents: list[dict] = []
    for i, seg in enumerate(segments):
        obj = _detect_object(seg)
        op = _detect_operation(seg) or "设置"
        amount = _detect_amount(seg)
        intents.append({"order": i + 1, "object": obj, "operation": op, "amount": amount})

    return json.dumps({"intents": intents, "errors": []}, ensure_ascii=False)


def _split(command: str) -> list[str]:
    """Split command by punctuation and connectors"""
    return [s.strip() for s in re.split(r'[，,]|再把|然后|并|并且|而且|、', command) if s.strip()]


def _detect_object(seg: str) -> str:
    """Detect target device from segment — returns natural language name"""
    for kw in ["主驾车窗", "车窗", "窗户"]:
        if kw in seg: return "主驾车窗"
    for kw in ["座椅加热", "座椅", "座垫"]:
        if kw in seg: return "座椅加热"
    for kw in ["空调", "温度", "冷气", "暖气"]:
        if kw in seg: return "空调"
    return seg


def _detect_operation(seg: str) -> str | None:
    """Detect operation direction from segment"""
    for kw in ["关闭", "关上", "关"]:
        if kw in seg: return "关闭"
    for kw in ["打开", "开"]:
        if kw in seg: return "打开"
    for kw in ["调低", "降温", "制冷"]:
        if kw in seg: return "调低"
    for kw in ["调高", "升温", "制热"]:
        if kw in seg: return "调高"
    return None


def _detect_amount(seg: str) -> str | None:
    """Extract amount expression from segment"""
    m = re.search(r'(\d+\s*[%％档度])', seg)
    if m: return m.group(1)
    for kw in ["留条缝", "开一点", "开条缝", "一半", "全开", "加热一点", "座椅加热一点", "调低一点", "凉快点", "暖和点"]:
        if kw in seg: return kw
    return None
