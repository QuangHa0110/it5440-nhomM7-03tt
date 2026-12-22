"""Hàm dựng kho Java và cảnh báo nhỏ cho các test của bộ lọc v3."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from pr_triage.core.models import Finding
from tests.factories import make_finding


def write(root: Path, rel: str, text: str) -> Path:
    p = root / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, "utf-8")
    return p


def line_of(text: str, needle: str) -> int:
    """Số dòng (từ 1) đầu tiên chứa `needle`."""
    for no, line in enumerate(text.splitlines(), 1):
        if needle in line:
            return no
    raise AssertionError(f"không thấy {needle!r}")


def finding_at(
    path: str, line: int, cwe: str | None = "CWE-328", rule: str = "java.use-of-md5"
) -> Finding:
    return replace(make_finding(rule, path, "x", None, line=line), cwe=cwe, symbol=None)
