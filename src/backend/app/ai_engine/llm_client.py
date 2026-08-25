from __future__ import annotations

import json
import logging
import time
from dataclasses import dataclass
from typing import Any

import httpx

from ..config import LlmSettings, get_llm_settings
from .prompt import build_messages


logger = logging.getLogger("app.ai_engine.llm_client")


class LlmClientError(RuntimeError):
    pass


@dataclass(frozen=True)
class LlmCallStats:
    success: bool
    elapsed_ms: int
    retries: int
    error_type: str | None = None


LAST_CALL_STATS: LlmCallStats | None = None


def is_real_mode() -> bool:
    return get_llm_settings().ai_mode == "real"


def llm_callback(command: str, current_climate_temperature: int | float | None = None) -> str:
    settings = get_llm_settings()
    if settings.ai_mode != "real":
        raise LlmClientError("AI_MODE_NOT_REAL")
    if not settings.api_key_loaded:
        raise LlmClientError("API_KEY_NOT_LOADED")
    if not settings.base_url_loaded:
        raise LlmClientError("LLM_BASE_URL_NOT_LOADED")

    messages = build_messages(command, current_climate_temperature=current_climate_temperature)
    return call_llm_api(messages, settings)


def call_llm_api(messages: list[dict[str, str]], settings: LlmSettings | None = None) -> str:
    global LAST_CALL_STATS
    settings = settings or get_llm_settings()
    start = time.monotonic()
    last_error: Exception | None = None

    for attempt in range(settings.max_retries + 1):
        try:
            data = _post_chat_completion(messages, settings)
            content = _extract_content(data)
            LAST_CALL_STATS = LlmCallStats(
                success=True,
                elapsed_ms=int((time.monotonic() - start) * 1000),
                retries=attempt,
            )
            logger.info(
                "LLM call succeeded: mode=%s model=%s elapsed_ms=%s retries=%s fallback=%s",
                settings.ai_mode,
                settings.model,
                LAST_CALL_STATS.elapsed_ms,
                attempt,
                False,
            )
            return content
        except (httpx.TimeoutException, httpx.HTTPStatusError, httpx.RequestError, LlmClientError) as exc:
            last_error = exc
            if not _should_retry(exc) or attempt >= settings.max_retries:
                break
            time.sleep(0.2 * (attempt + 1))

    LAST_CALL_STATS = LlmCallStats(
        success=False,
        elapsed_ms=int((time.monotonic() - start) * 1000),
        retries=settings.max_retries,
        error_type=type(last_error).__name__ if last_error else "UnknownError",
    )
    logger.warning(
        "LLM call failed: mode=%s model=%s elapsed_ms=%s retries=%s error_type=%s fallback=%s",
        settings.ai_mode,
        settings.model,
        LAST_CALL_STATS.elapsed_ms,
        LAST_CALL_STATS.retries,
        LAST_CALL_STATS.error_type,
        True,
    )
    raise LlmClientError(LAST_CALL_STATS.error_type or "LLM_CALL_FAILED") from last_error


def _post_chat_completion(messages: list[dict[str, str]], settings: LlmSettings) -> dict[str, Any]:
    body = {
        "model": settings.model,
        "messages": messages,
        "temperature": 0,
        "max_tokens": 2048,
    }
    headers = {
        "Authorization": f"Bearer {settings.api_key}",
        "Content-Type": "application/json",
    }

    with httpx.Client(timeout=settings.timeout) as client:
        response = client.post(settings.base_url, headers=headers, json=body)
        response.raise_for_status()
        try:
            return response.json()
        except json.JSONDecodeError as exc:
            raise LlmClientError("HTTP_RESPONSE_NOT_JSON") from exc


def _extract_content(data: dict[str, Any]) -> str:
    choices = data.get("choices")
    if isinstance(choices, list) and choices:
        first = choices[0]
        if isinstance(first, dict):
            message = first.get("message")
            if isinstance(message, dict) and isinstance(message.get("content"), str):
                return message["content"]
            if isinstance(first.get("text"), str):
                return first["text"]

    content = data.get("content")
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [item.get("text", "") for item in content if isinstance(item, dict)]
        text = "\n".join(part for part in parts if part)
        if text:
            return text

    if isinstance(data.get("reply"), str):
        return data["reply"]

    raise LlmClientError("LLM_RESPONSE_CONTENT_MISSING")


def _should_retry(exc: Exception) -> bool:
    if isinstance(exc, httpx.TimeoutException):
        return True
    if isinstance(exc, httpx.HTTPStatusError):
        return exc.response.status_code in {429, 500, 502, 503, 504}
    if isinstance(exc, httpx.RequestError):
        return True
    return False
