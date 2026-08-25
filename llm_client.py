# -*- coding: utf-8 -*-
"""ai_engine v2 — 真实 LLM 客户端（小米 MiMo / OpenAI 兼容）

通过 set_llm_callback(llm_callback) 注入到 parser.py。

用法:
  1. 在 .env.example 中填写 MINIMAX_API_KEY
  2. from ai_engine.llm_client import llm_callback
  3. from ai_engine.parser import set_llm_callback
  4. set_llm_callback(llm_callback)

切换其他 LLM 只需改 .env.example 中的 LLM_BASE_URL / LLM_MODEL。
"""
from __future__ import annotations
import os, json, logging, re
from typing import Optional

import requests

from ai_engine.prompt import build_messages

logger = logging.getLogger("ai_engine.llm")


# ============================================================
# .env 文件加载（优先级：系统 env > .env > .env.example）
# ============================================================

def _load_dotenv() -> None:
    """从 .env / .env.example 加载配置到 os.environ（不覆盖已有值）。"""
    here = os.path.dirname(os.path.abspath(__file__))
    for filename in (".env", ".env.example"):
        path = os.path.join(here, filename)
        if not os.path.isfile(path):
            continue
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith("#"):
                    continue
                m = re.match(r'^([A-Z_][A-Z0-9_]*)\s*=\s*(.*)$', line)
                if m:
                    key, val = m.group(1), m.group(2).strip()
                    os.environ.setdefault(key, val)


_load_dotenv()


# ============================================================
# 配置 — 换模型时只改这里或 .env.example
# ============================================================

# MiMo: https://api.xiaomimimo.com/v1  (OpenAI 兼容)
BASE_URL = os.environ.get("LLM_BASE_URL", "https://api.xiaomimimo.com/v1/chat/completions")
API_KEY = os.environ.get("LLM_API_KEY", os.environ.get("MINIMAX_API_KEY", ""))
# MiMo 可用模型: mimo-v2-flash / mimo-v2-pro / mimo-v2-omni / mimo-v2.5 / mimo-v2.5-pro
MODEL = os.environ.get("LLM_MODEL", "mimo-v2.5")
TIMEOUT = int(os.environ.get("LLM_TIMEOUT", "60"))
MAX_RETRIES = int(os.environ.get("LLM_MAX_RETRIES", "2"))
TEMPERATURE = 0.0  # 语义拆解是确定性任务，不需要随机性


# ============================================================
# 核心回调
# ============================================================

def llm_callback(command: str) -> str:
    """符合 parser.LlmCallback 签名的真实 LLM 回调。

    内部调用小米 MiMo API（OpenAI 兼容），
    返回 LLM 原始 JSON 文本给 parser 解析。
    """
    if not API_KEY:
        raise RuntimeError("未设置 LLM_API_KEY / MINIMAX_API_KEY 环境变量")

    messages = build_messages(command)
    return _call_with_retry(messages)


# ============================================================
# 内部实现
# ============================================================

def _call_with_retry(messages: list[dict]) -> str:
    last_error: Optional[Exception] = None

    for attempt in range(1 + MAX_RETRIES):
        try:
            return _call_api(messages)
        except Exception as exc:
            last_error = exc
            logger.warning("LLM 调用失败 (attempt=%d/%d): %s",
                           attempt + 1, 1 + MAX_RETRIES, exc)
            if attempt < MAX_RETRIES:
                import time
                time.sleep(0.5 * (attempt + 1))

    raise RuntimeError(f"LLM 调用 {1 + MAX_RETRIES} 次均失败: {last_error}")


def _call_api(messages: list[dict]) -> str:
    body = _build_request(messages)

    logger.debug("LLM 请求: model=%s messages_count=%d", MODEL, len(messages))

    resp = requests.post(
        BASE_URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
        },
        json=body,
        timeout=TIMEOUT,
    )

    if not resp.ok:
        text = resp.text[:800]
        raise RuntimeError(f"API 返回 {resp.status_code}: {text}")

    data = resp.json()
    return _extract_content(data)


def _build_request(messages: list[dict]) -> dict:
    """构建 OpenAI 兼容请求体。"""
    return {
        "model": MODEL,
        "messages": messages,
        "temperature": TEMPERATURE,
        "max_tokens": 4096,
    }


def _extract_content(data: dict) -> str:
    """从 OpenAI 兼容响应中提取文本内容。"""
    try:
        return data["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        # 也兼容 Anthropic 格式，方便切换
        try:
            content = data["content"]
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                return "\n".join(b["text"] for b in content if b.get("type") == "text")
        except (KeyError, IndexError):
            pass
        raise RuntimeError(
            f"无法从响应中提取 content: {exc}\n"
            f"原始响应: {json.dumps(data, ensure_ascii=False)[:800]}"
        )


# ============================================================
# 便捷测试
# ============================================================

def quick_test(command: str = "把主驾车窗留条缝，座椅加热调到2档"):
    """快速测试 LLM 语义分解，打印完整链路。"""
    from ai_engine.parser import set_llm_callback, parse_command

    set_llm_callback(llm_callback)

    print(f"指令: {command}")
    print("-" * 40)

    result = parse_command(command)

    print(f"是否走降级: {result.used_fallback}")
    print(f"LLM 原始输出:\n{result.raw_llm_output}")
    print(f"解析结果:")
    for t in result.tasks:
        flags = []
        if t.ambiguous:
            flags.append("模糊")
        if t.conflict:
            flags.append("冲突")
        flag_str = f" [{'|'.join(flags)}]" if flags else ""
        val = f"{t.value}{t.unit}" if t.value is not None else "?"
        print(f"  {t.task_id} | {t.target} | {t.action} | {val}{flag_str}")

    if result.errors:
        for e in result.errors:
            print(f"  [ERR] {e}")
    if result.warnings:
        for w in result.warnings:
            print(f"  [WARN] {w}")

    return result


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG, format="%(name)s: %(message)s")
    quick_test()
