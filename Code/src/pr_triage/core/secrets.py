"""Mẫu nhận diện secret, dùng chung cho bộ quét và bộ che trước khi gửi LLM (ADR 0013)."""

from __future__ import annotations

import math
import re
from collections import Counter
from dataclasses import dataclass

MASK = "[REDACTED]"


@dataclass(frozen=True)
class SecretPattern:
    kind: str
    regex: re.Pattern[str]
    value_group: int = 0  # nhóm chứa giá trị cần che; 0 là toàn bộ chuỗi khớp


PATTERNS: tuple[SecretPattern, ...] = (
    SecretPattern(
        "private-key",
        re.compile(
            r"-----BEGIN [A-Z ]*PRIVATE KEY-----(?:.*?-----END [A-Z ]*PRIVATE KEY-----)?", re.DOTALL
        ),
    ),
    SecretPattern("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    SecretPattern("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b")),
    SecretPattern("slack-token", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}\b")),
    SecretPattern("api-key", re.compile(r"\bsk-[A-Za-z0-9_-]{8,}\b")),
    SecretPattern(
        "jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\.[A-Za-z0-9_-]{8,}\b")
    ),
    SecretPattern(
        "credential-assignment",
        re.compile(
            r"(?i)((?:api[_-]?key|secret|token|passwd|password|pwd)[\w]*\s*[:=]\s*[\"']?)([^\s\"';,)]{6,})"
        ),
        value_group=2,
    ),
    # Mật khẩu trong chuỗi kết nối `scheme://user:mật-khẩu@host`. Chỗ giữ chỗ như `${VAR}`, `$VAR`,
    # `{password}`, `%s` hay `***` không phải secret.
    SecretPattern(
        "connection-string",
        re.compile(
            r"(\b[A-Za-z][A-Za-z0-9+.\-]*://[^\s/:@'\"]*:)"
            r"(?!(?:\$\{[^}]*\}|\$[A-Z_][A-Z0-9_]*|\{[\w.\-]*\}|%[sdv]|\*+)@)"
            r"([^\s/'\"]+)(?=@)"
        ),
        value_group=2,
    ),
)

_TEMPLATE = re.compile(r"^(\$\{|\$\(|\{\{|<|%\()|^(os\.|System\.|process\.env|getenv)")


def is_reference(value: str) -> bool:
    """Giá trị chỉ là tham chiếu biến môi trường hoặc mẫu, không phải secret."""
    return bool(_TEMPLATE.search(value))


def mask(text: str) -> tuple[str, int]:
    """Trả về (văn bản đã che, số chỗ đã che)."""
    total = 0
    for p in PATTERNS:
        if p.value_group:

            def repl(m: re.Match[str], g: int = p.value_group) -> str:
                nonlocal total
                if is_reference(m.group(g)):
                    return m.group(0)
                total += 1
                return m.group(1) + MASK

            text = p.regex.sub(repl, text)
        else:
            text, n = p.regex.subn(MASK, text)
            total += n
    return text, total


_RUN = re.compile(r"[A-Za-z0-9+/=_\-]{20,}")
_SEGMENT = re.compile(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+|[A-Z]+|\d+")
_IDENTIFIER = re.compile(r"[A-Za-z_][A-Za-z0-9_]*")
_VALUE_CONTEXT = re.compile(r"""["'=:]\s*$""")
# Tên thuật toán chuẩn của Java (JCA) dài trên 20 ký tự, hay nằm trong nháy: không phải secret.
_ALGORITHM_NAME = re.compile(r"(?:PBKDF2|PBE)With\w+")


def _entropy(token: str) -> float:
    counts = Counter(token)
    return -sum(n / len(token) * math.log2(n / len(token)) for n in counts.values())


def _word_like(token: str) -> bool:
    """Tên lớp hay hàm dài kiểu `OAuth2AuthorizedClientManager`: đoạn chữ dài, ít chữ số."""
    if not _IDENTIFIER.fullmatch(token):
        return False
    segments = _SEGMENT.findall(token)
    words = [s for s in segments if s.isalpha()]
    digits = [s for s in segments if s.isdigit()]
    return (
        bool(words)
        and sum(len(w) for w in words) / len(words) >= 3.0
        and len(digits) <= 3
        and all(len(d) <= 4 for d in digits)
    )


def _is_opaque(part: str, before: str) -> bool:
    if len(part) < 20 or "/" in part.strip("/") or _ALGORITHM_NAME.fullmatch(part):
        return False
    if not (any(c.isdigit() for c in part) and any(c.isalpha() for c in part)):
        return False
    if _entropy(part) < 3.8:
        return False
    return bool(_VALUE_CONTEXT.search(before)) or not _word_like(part)


def mask_opaque(text: str) -> tuple[str, int]:
    """Che chuỗi dài, lẫn chữ và số, entropy cao mà `mask` bỏ sót (bộ lọc v4).

    Một chuỗi như thế sau dấu nháy, `=` hay `:` thường là khóa hay mã định danh không có tên nhạy
    cảm. Che hết thì mô hình không mất thông tin nào cần để xét cảnh báo, và lớp chặn của cầu nối
    không còn thấy dấu vết secret. Tên định danh dài của mã (không sau dấu giá trị) được giữ.
    """
    out: list[str] = []
    last = total = 0
    for m in _RUN.finditer(text):
        core_end = m.start() + len(m.group(0).rstrip("="))  # `=` cuối chuỗi là đệm base64
        pos = m.start()
        for part in text[m.start() : core_end].split("="):
            start, pos = pos, pos + len(part) + 1
            line_start = text.rfind("\n", 0, start) + 1
            if _is_opaque(part, text[line_start:start]):
                out.append(text[last:start])
                out.append(MASK)
                last = start + len(part)
                total += 1
    out.append(text[last:])
    return "".join(out), total


def find_kinds(text: str) -> list[str]:
    """Các loại secret có trong `text` (bỏ qua tham chiếu biến môi trường)."""
    kinds: list[str] = []
    for p in PATTERNS:
        for m in p.regex.finditer(text):
            if p.value_group and is_reference(m.group(p.value_group)):
                continue
            kinds.append(p.kind)
    return kinds
