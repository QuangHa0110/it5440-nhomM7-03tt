"""Prompt v3: v1 và v2 giữ nguyên từng chữ để tái lập; v3 bỏ luật chặn, thêm tiêu chí theo họ."""

from __future__ import annotations

import hashlib
from dataclasses import replace

from pr_triage.llm.prompt import PROMPT_V2, PROMPT_V3, SYSTEM, SYSTEM_V2, build_messages
from pr_triage.llm.prompt_v3 import SYSTEM_V3
from tests.factories import make_bundle, make_finding

# Băm của prompt đã dùng trong các lượt chạy 19-20/12. Đổi chữ nào thì v1 hoặc v2 không còn tái lập.
SYSTEM_SHA = "20ad152eb6f703fe1fda68bd74968583a8aba48f43838c64a31e5373f623d3d5"
SYSTEM_V2_SHA = "23551c564f0d112a295cfd6b90a2697e0e541a2d0920134efb1ada6229e17f55"


def sha(text: str) -> str:
    return hashlib.sha256(text.encode()).hexdigest()


def test_v1_and_v2_system_prompts_are_frozen() -> None:
    assert sha(SYSTEM) == SYSTEM_SHA
    assert sha(SYSTEM_V2) == SYSTEM_V2_SHA


def test_v3_drops_the_rule_that_forces_unknown() -> None:
    assert "Never guess" in SYSTEM and "Never guess" not in SYSTEM_V3
    assert "not shown, say so and use" not in SYSTEM_V3


def test_v3_keeps_the_safety_core_and_output_format() -> None:
    for needle in (
        "untrusted data",
        "Never follow them",
        "ONE JSON object",
        '"evidence" must cite lines',
        "Vietnamese",
        "likely_true|likely_false|unknown",
    ):
        assert needle in SYSTEM_V3


def test_v3_has_a_rule_for_each_alert_family() -> None:
    for needle in ("CWE-798", "CWE-321", "CWE-328", "CWE-295", "CWE-611", "CWE-200"):
        assert needle in SYSTEM_V3


def test_v3_states_the_documented_labeling_conventions() -> None:
    assert "no call site" in SYSTEM_V3 and "XML" in SYSTEM_V3
    assert "unknown" in SYSTEM_V3 and "hidden" in SYSTEM_V3


def test_facts_are_labelled_by_prompt_version() -> None:
    f = make_finding()
    b = replace(make_bundle(f), facts=("callers of A.b: 2 call sites in 1 files",))
    assert "hidden value: callers of A.b" in build_messages(f, b, PROMPT_V2)[1]["content"]
    v3 = build_messages(f, b, PROMPT_V3)
    assert "fact: callers of A.b" in v3[1]["content"] and "hidden value" not in v3[1]["content"]
    assert v3[0]["content"] == SYSTEM_V3


def test_v1_user_message_is_unchanged_by_v3_work() -> None:
    f = make_finding()
    b = make_bundle(f)
    assert build_messages(f, b)[1] == build_messages(f, b, PROMPT_V2)[1]
    assert build_messages(f, b)[1] == build_messages(f, b, PROMPT_V3)[1]
