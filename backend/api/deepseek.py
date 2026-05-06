"""
DeepSeek API 封装 — 支持流式输出 + 调试日志
兼容 OpenAI SDK，可切换其他兼容模型
"""
import os
import sys
import json
from typing import Generator
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

_client: OpenAI | None = None

# ── 调试开关 ──────────────────────────────────────────────
DEBUG = os.getenv("MBTI_DEBUG", "1") == "1"


def _log(prefix: str, msg: str, color: str = "36"):
    """彩色日志输出到 stderr（不干扰 Gradio 流）"""
    if not DEBUG:
        return
    c = {"36": "\033[36m", "33": "\033[33m", "35": "\033[35m", "32": "\033[32m",
         "90": "\033[90m", "1": "\033[1m", "0": "\033[0m"}
    reset = c["0"]
    sys.stderr.write(f"{c.get(color, '')}[{prefix}]{reset} {msg}\n")
    sys.stderr.flush()


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        key = os.getenv("DEEPSEEK_API_KEY", "")
        url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com")
        _log("API", f"初始化 OpenAI client → {url}", "90")
        _client = OpenAI(api_key=key, base_url=url)
    return _client


def get_model() -> str:
    model = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
    _log("MODEL", model, "90")
    return model


def chat_stream(
    messages: list[dict],
    temperature: float = 0.8,
    max_tokens: int = 2048,
) -> Generator[str, None, None]:
    """
    流式对话生成器。
    逐 token yield 完整累积文本——Gradio generator 模式。
    """
    client = _get_client()
    model = get_model()

    if DEBUG:
        _log("STREAM", f"→ {len(messages)} messages, temp={temperature}, max_tok={max_tokens}", "33")
        # 打印最后一条 user message 的摘要
        last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        preview = last_user[:200].replace("\n", "\\n")
        _log("USER", preview + ("…" if len(last_user) > 200 else ""), "1")

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=True,
    )
    partial = ""
    thinking = ""
    thinking_done = False
    for chunk in response:
        delta = chunk.choices[0].delta

        # DeepSeek V3/R1 的 reasoning_content / thinking
        reasoning = getattr(delta, "reasoning_content", None) or ""
        if reasoning:
            thinking += reasoning
            if not thinking_done:
                _log("THINK", reasoning[:120].replace("\n", " "), "35")

        content = delta.content or ""
        if content:
            if thinking and not thinking_done:
                _log("THINK", f"… (total {len(thinking)} chars)", "35")
                thinking_done = True
            partial += content

        yield partial

    if DEBUG:
        preview = partial[:300].replace("\n", "\\n")
        _log("DONE", preview + ("…" if len(partial) > 300 else ""), "32")
        if thinking:
            _log("THINK", f"full: {thinking[:200].replace(chr(10), ' ')}…", "90")


def chat_complete(
    messages: list[dict],
    temperature: float = 0.3,
    max_tokens: int = 1024,
) -> str:
    """非流式完成——用于内部 JSON 解析等场景。"""
    client = _get_client()
    model = get_model()

    if DEBUG:
        _log("COMPLETE", f"→ {len(messages)} messages, temp={temperature}, max_tok={max_tokens}", "33")
        last_user = next((m["content"] for m in reversed(messages) if m["role"] == "user"), "")
        _log("PROMPT", last_user[:300].replace("\n", "\\n"), "90")

    response = client.chat.completions.create(
        model=model,
        messages=messages,
        temperature=temperature,
        max_tokens=max_tokens,
        stream=False,
    )
    result = response.choices[0].message.content or ""

    if DEBUG:
        _log("RESULT", result[:400].replace("\n", "\\n"), "32")

    return result
