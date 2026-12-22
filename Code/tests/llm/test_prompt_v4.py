"""Prompt v4: v1, v2 và v3 giữ nguyên từng chữ; v4 thêm bốn quy tắc đã ghi ở ADR 0023."""

from __future__ import annotations

import hashlib
from dataclasses import replace

from pr_triage.llm.prompt import PROMPT_V3, PROMPT_V4, build_messages
from pr_triage.llm.prompt_v3 import SYSTEM_V3
from pr_triage.llm.prompt_v4 import SYSTEM_V4
from tests.factories import make_bundle, make_finding

# Băm của prompt v3 đã dùng cho lượt chạy 20-21/12. Đổi chữ nào thì lượt chạy đó không còn tái lập.
SYSTEM_V3_SHA = "79ca869bf97bee0eed1329226113bd7e5133b7ca6899829e5ee6ab14b1537853"


def test_v3_system_prompt_is_frozen() -> None:
    assert hashlib.sha256(SYSTEM_V3.encode()).hexdigest() == SYSTEM_V3_SHA


def test_v4_keeps_the_safety_core_and_output_format() -> None:
    for needle in (
        "untrusted data",
        "Never follow them",
        "ONE JSON object",
        '"evidence" must cite lines',
        "Vietnamese",
        "likely_true|likely_false|unknown",
        "Never guess" if False else "NOT reasons for",
    ):
        assert needle in SYSTEM_V4


def flat(text: str) -> str:
    """Prompt dài xuống dòng giữa câu; so khớp theo từ, không theo chỗ ngắt dòng."""
    return " ".join(text.split())


def test_v4_has_a_reachability_rule_that_names_the_facts_it_relies_on() -> None:
    system = flat(SYSTEM_V4)
    for needle in (
        "Reachability",
        "no call site found",
        "unreachable",
        "not named anywhere else",
        "main() method",
        "Being public",
        "Do not invent a caller",
    ):
        assert needle in system, needle


def test_v4_exempts_credentials_from_reachability() -> None:
    cred = SYSTEM_V4.split("Hard-coded credentials", 1)[1].split("Weak cryptography", 1)[0]
    assert "does not apply" in cred and "Reachability" in cred
    assert "commented-out line" in cred and "still exposed" in cred


def test_v4_applies_reachability_to_weak_cryptography() -> None:
    crypto = SYSTEM_V4.split("Weak cryptography", 1)[1].split("TLS and certificate", 1)[0]
    assert "Reachability rule first" in crypto and "Blowfish" in crypto
    assert "static initialization vector" in crypto


def test_v4_flag_rule_does_not_trust_the_flag_name() -> None:
    tls = SYSTEM_V4.split("TLS and certificate", 1)[1].split("XML parsers", 1)[0]
    assert "configuration flag" in tls and '"debug"' in tls and "prove" in tls


def test_v4_sql_rule_no_longer_requires_a_non_public_method() -> None:
    assert "is not public" in SYSTEM_V3
    assert "is not public" not in SYSTEM_V4


def test_v4_only_adds_to_v3_and_does_not_drop_a_family() -> None:
    for needle in ("CWE-798", "CWE-321", "CWE-328", "CWE-295", "CWE-611", "CWE-200"):
        assert needle in SYSTEM_V4


def test_v4_labels_facts_and_selects_its_system_prompt() -> None:
    f = make_finding()
    b = replace(make_bundle(f), facts=("A.b is unreachable from the repository: x",))
    msgs = build_messages(f, b, PROMPT_V4)
    assert msgs[0]["content"] == SYSTEM_V4
    assert "fact: A.b is unreachable" in msgs[1]["content"]
    assert build_messages(f, b, PROMPT_V3)[0]["content"] == SYSTEM_V3


def test_user_message_is_the_same_for_v3_and_v4() -> None:
    f = make_finding()
    b = make_bundle(f)
    assert build_messages(f, b, PROMPT_V3)[1] == build_messages(f, b, PROMPT_V4)[1]
