"""Dữ kiện về token JWT, khóa riêng PEM và mã băm bcrypt bị che (bộ lọc v3).

Giá trị không được gửi cho mô hình. Ở đây chỉ mô tả: thuật toán, tên các claim (không có giá trị),
độ dài đời sống của token, loại khóa, khóa có mã hóa hay không. Không dữ kiện nào chứa giá trị gốc.
"""

from __future__ import annotations

import base64
import json
import re
from collections.abc import Sequence
from typing import Any

BCRYPT = re.compile(r"\$2[abxy]?\$(\d{2})\$[./A-Za-z0-9]{53}")
_PEM_BEGIN = re.compile(r"-----BEGIN ([A-Z ]*)PRIVATE KEY-----")
_PEM_END = re.compile(r"-----END [A-Z ]*PRIVATE KEY-----")
_SAFE_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_:.\-]{0,23}$")
_SAFE_ALG = re.compile(r"^[A-Za-z0-9_\-]{1,12}$")
_SQL = re.compile(r"(?i)\b(insert\s+into|update\s+\w+\s+set|values\s*\()")
_SEED_FILE = re.compile(
    r"(?i)(migration|flyway|liquibase|changelog|seed|import|fixtures?|/data)[^/]*\.(sql|xml|ya?ml|json)$"
    r"|(^|/)db/(migration|changelog)/"
)
# Token mẫu trên trang tài liệu JWT, hay bị chép vào mã và cấu hình.
_SAMPLE_PAYLOAD = {"sub": "1234567890", "name": "John Doe", "iat": 1516239022}
_DAY = 86_400


def _decode(segment: str) -> Any:
    try:
        raw = base64.urlsafe_b64decode(segment + "=" * (-len(segment) % 4))
        return json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        return None


def _number(v: Any) -> float | None:
    return float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else None


def jwt_facts(token: str) -> list[str]:
    parts = token.split(".")
    header = _decode(parts[0]) if len(parts) == 3 else None
    payload = _decode(parts[1]) if len(parts) == 3 else None
    if not isinstance(header, dict) or not isinstance(payload, dict):
        return ["the hidden text is a token-shaped string that is not decodable"]
    alg = str(header.get("alg", ""))
    out: list[str] = []
    if alg.lower() == "none" or not parts[2]:
        out.append("the token is unsigned (algorithm none or empty signature)")
    elif _SAFE_ALG.match(alg):
        out.append(f"algorithm {alg}")
    names = sorted(k for k in payload if isinstance(k, str) and _SAFE_NAME.match(k))[:8]
    if names:
        out.append("claims: " + ", ".join(names))
    exp, iat = _number(payload.get("exp")), _number(payload.get("iat"))
    if exp is None:
        out.append("no expiry claim")
    elif iat is None:
        out.append("has an expiry claim")
    else:
        life = exp - iat
        label = (
            "under 1 day" if life < _DAY else "1-30 days" if life <= 30 * _DAY else "over 30 days"
        )
        out.append(f"lifetime {label}")
    if payload == _SAMPLE_PAYLOAD:
        out.append("the payload equals the well-known sample token from the JWT documentation")
    return out


def bcrypt_facts(value: str, lines: Sequence[str] = (), rel: str = "") -> list[str]:
    m = BCRYPT.search(value)
    cost = f" with cost {int(m.group(1))}" if m else ""
    out = [f"the hidden text is a bcrypt hash{cost}: a password hash, not a password"]
    if lines and _SQL.search(" ".join(lines)):
        out.append("the line is part of an SQL statement")
    if rel and _SEED_FILE.search(rel):
        out.append("the file looks like a seed or migration script")
    return out


def pem_facts(lines: Sequence[str]) -> list[str]:
    """Mô tả khối khóa riêng bắt đầu ở dòng đầu của `lines`; không lặp lại phần thân khóa."""
    block: list[str] = []
    kind = ""
    for line in lines:
        m = _PEM_BEGIN.search(line)
        if m and not block:
            kind = m.group(1).strip()
        if block or m:
            block.append(line)
        if _PEM_END.search(line) and block:
            complete = True
            break
    else:
        complete = False
    if not block:
        return []
    encrypted = kind == "ENCRYPTED" or any("Proc-Type" in x and "ENCRYPTED" in x for x in block)
    label = {"RSA": "RSA", "EC": "EC", "DSA": "DSA", "OPENSSH": "OpenSSH", "": "PKCS#8"}.get(
        kind, "PKCS#8" if kind == "ENCRYPTED" else kind.title()
    )
    return [
        f"the hidden text is a {label} private key",
        "encrypted with a passphrase" if encrypted else "not encrypted",
        "the key block is complete" if complete else "the key block is incomplete (no end marker)",
    ]
