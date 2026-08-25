# -*- coding: utf-8 -*-
"""AI 解析引擎 — 成员A交付

使用方式：
    from backend.app.ai_parser import parse_command, set_llm_callback, ParseResult

说明：本文件为薄层重导出，全部实现在 ai_engine/ 包中。
"""
from .ai_engine.parser import (
    parse_command, set_llm_callback, ParseResult, LlmCallback,
)
from .ai_engine.fallback import parse_with_fallback
from .ai_engine.prompt import build_messages
from .ai_engine.mock_llm import mock_llm_callback
