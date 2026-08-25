from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
PLACEHOLDER_VALUES = {"", "???", "your_api_key", "your_key_here", "replace_me"}


def _load_env_file(path: Path) -> None:
    if not path.is_file():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        match = re.match(r"^([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$", line)
        if not match:
            continue
        key, value = match.group(1), match.group(2).strip()
        if (value.startswith('"') and value.endswith('"')) or (value.startswith("'") and value.endswith("'")):
            value = value[1:-1]
        os.environ.setdefault(key, value)


def load_env_files() -> None:
    # System environment wins. Local .env can override .env.example by being loaded first.
    for filename in (".env", ".env.example"):
        _load_env_file(PROJECT_ROOT / filename)


def _env(name: str, default: str = "") -> str:
    return os.environ.get(name, default).strip()


def _env_int(name: str, default: int) -> int:
    try:
        return int(_env(name, str(default)))
    except ValueError:
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(_env(name, str(default)))
    except ValueError:
        return default


def secret_loaded(value: str | None) -> bool:
    normalized = (value or "").strip()
    return normalized.lower() not in PLACEHOLDER_VALUES


@dataclass(frozen=True)
class LlmSettings:
    ai_mode: str
    api_key: str
    base_url: str
    model: str
    timeout: float
    max_retries: int

    @property
    def api_key_loaded(self) -> bool:
        return secret_loaded(self.api_key)

    @property
    def base_url_loaded(self) -> bool:
        return bool(self.base_url)


def get_llm_settings() -> LlmSettings:
    load_env_files()
    return LlmSettings(
        ai_mode=_env("AI_MODE", "mock").lower(),
        api_key=_env("MINIMAX_API_KEY") or _env("LLM_API_KEY"),
        base_url=_env("LLM_BASE_URL", "https://api.xiaomimimo.com/v1/chat/completions"),
        model=_env("LLM_MODEL", "mimo-v2.5"),
        timeout=_env_float("LLM_TIMEOUT", 60.0),
        max_retries=max(0, _env_int("LLM_MAX_RETRIES", 2)),
    )
