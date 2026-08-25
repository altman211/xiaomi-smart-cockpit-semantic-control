# -*- coding: utf-8 -*-
"""ai_engine v2 — 显式降级入口

降级路径已内建在 parser.py 中。本文件提供显式降级入口。
调用后恢复原有回调，不污染全局状态。
"""
from __future__ import annotations
from . import parser
from .parser import ParseResult


def parse_with_fallback(command: str, current_climate_temperature: int | float | None = None) -> ParseResult:
    old = parser._llm_callback
    try:
        parser.set_llm_callback(None)
        return parser.parse_command(command, current_climate_temperature=current_climate_temperature)
    finally:
        parser.set_llm_callback(old)
