"""规划 Agent 入参上下文压缩（主题 C）：缩短子 Agent 原始长文，控制 token 与延迟。"""

from __future__ import annotations

import re
from typing import Iterable, List, Sequence

_TOOL_CALL_LINE = re.compile(r"^\s*\[TOOL_CALL:")


def _normalize_line(line: str) -> str:
    return " ".join(line.strip().split())


def _drop_noise_lines(lines: Iterable[str]) -> List[str]:
    out: List[str] = []
    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        if _TOOL_CALL_LINE.match(s):
            continue
        out.append(s)
    return out


def _order_by_preferences(
    lines: Sequence[str],
    preferences: Sequence[str],
    boost: bool,
) -> List[str]:
    if not boost or not preferences:
        return list(lines)
    keys = [p.strip() for p in preferences if p and p.strip()]
    if not keys:
        return list(lines)
    preferred: List[str] = []
    rest: List[str] = []
    for ln in lines:
        if any(k in ln for k in keys):
            preferred.append(ln)
        else:
            rest.append(ln)
    return preferred + rest


def _dedupe_preserve_order(lines: Sequence[str]) -> List[str]:
    seen: set[str] = set()
    out: List[str] = []
    for ln in lines:
        key = _normalize_line(ln)
        if not key or key in seen:
            continue
        seen.add(key)
        out.append(ln)
    return out


def compress_for_planner_context(
    text: str,
    preferences: Sequence[str],
    *,
    max_chars: int,
    max_lines: int,
    preference_boost: bool,
) -> str:
    """
    将单段子 Agent 原文压缩为「有限行数 + 总字符上限」的摘要文本。

    - 去掉空行与 ``[TOOL_CALL:...]`` 行，减轻规划提示中的工具语法噪声。
    - 可选：优先保留包含 ``preferences`` 关键词的行（C-2）。
    """
    if not text or not text.strip():
        return text
    # 失败占位等短文本不再压
    if len(text) <= 120 and "不可用" in text:
        return text

    lines = _drop_noise_lines(text.splitlines())
    lines = _dedupe_preserve_order(lines)
    lines = _order_by_preferences(lines, preferences, preference_boost)
    if max_lines > 0:
        lines = lines[:max_lines]

    body = "\n".join(lines).strip()
    if max_chars > 0 and len(body) > max_chars:
        body = body[: max_chars - 20].rstrip() + "\n…（上下文已截断，请据此合理规划）"

    return body or text.strip()
