"""Bộ lọc v2: B trước, chỉ gọi C khi B trả "chưa rõ"."""

from dataclasses import replace
from pathlib import Path

import pytest

from pr_triage.core.models import (
    ContextBundle,
    ContextSlice,
    Finding,
    ShownAs,
    Variant,
    Verdict,
    VerdictLabel,
)
from pr_triage.llm.engine import PlainTriageEngine
from pr_triage.llm.prompt import PROMPT_V2, build_messages
from pr_triage.pipeline.build import BuildOptions, LlmCacheError, build_pipeline
from pr_triage.pipeline.policy import DisplayPolicy
from pr_triage.store import SqlStore
from tests.factories import make_bundle, make_finding
from tests.llm.fakes_llm import ScriptedClient
from tests.pipeline.test_runner import add_vuln, pipeline, repo  # noqa: F401

U, T, F = VerdictLabel.UNKNOWN, VerdictLabel.LIKELY_TRUE, VerdictLabel.LIKELY_FALSE


class ByVariant:
    def __init__(self, b: VerdictLabel, c: VerdictLabel, error: str | None = None) -> None:
        self.labels = {Variant.B: b, Variant.C: c}
        self.error = error
        self.asked: list[Variant] = []

    def triage(self, f: Finding, b: ContextBundle) -> Verdict:
        self.asked.append(b.variant)
        err = self.error if b.variant is Variant.B else None
        return Verdict(
            f"v{b.variant}", f.finding_id, b.variant, "m", "p", self.labels[b.variant], error=err
        )


class Wide:
    """Ngữ cảnh C: `extra` quyết định có thêm dòng mã so với B hay không."""

    variant = Variant.C

    def __init__(self, extra: bool) -> None:
        self.extra = extra

    def extract(self, f: Finding, checkout: Path) -> ContextBundle:
        b = make_bundle(f, Variant.C)
        more = (ContextSlice("src/Other.java", 1, 9, "caller", "x"),) if self.extra else ()
        return replace(b, bundle_hash="c" * 64, slices=b.slices + more)


def run(repo: Path, llm: ByVariant, extra: bool = True):  # type: ignore[no-untyped-def]  # noqa: F811
    add_vuln(repo)
    p = pipeline(SqlStore(":memory:"), llm, policy=DisplayPolicy(fallback=Variant.C))
    p.cascade = True
    p.contexts[Variant.C] = Wide(extra)
    return p.run(repo, "main", "feature", 1).displayed[0]


@pytest.mark.parametrize(
    ("b", "c", "asked", "shown", "used"),
    [
        (T, F, [Variant.B], ShownAs.EXPANDED, Variant.B),
        (F, T, [Variant.B], ShownAs.COLLAPSED, Variant.B),
        (U, F, [Variant.B, Variant.C], ShownAs.COLLAPSED, Variant.C),
        (U, T, [Variant.B, Variant.C], ShownAs.EXPANDED, Variant.C),
        (U, U, [Variant.B, Variant.C], ShownAs.EXPANDED, Variant.B),
    ],
)
def test_cascade(repo, b, c, asked, shown, used) -> None:  # type: ignore[no-untyped-def]  # noqa: F811
    llm = ByVariant(b, c)
    d = run(repo, llm)
    assert (llm.asked, d.shown_as, d.displayed_variant) == (asked, shown, used)


def test_no_second_call_without_more_code_or_after_error(repo: Path) -> None:  # noqa: F811
    llm = ByVariant(U, F)
    assert run(repo, llm, extra=False).shown_as is ShownAs.EXPANDED and llm.asked == [Variant.B]


def test_llm_error_is_not_unknown(repo: Path) -> None:  # noqa: F811
    llm = ByVariant(U, F, error="budget")
    assert run(repo, llm).shown_as is ShownAs.EXPANDED and llm.asked == [Variant.B]


def test_prompt_v1_unchanged_and_v2_has_secret_rules() -> None:
    f = make_finding()
    b = make_bundle(f)
    v1, v2 = build_messages(f, b), build_messages(f, b, PROMPT_V2)
    assert "CWE-798" not in v1[0]["content"] and "CWE-798" in v2[0]["content"]
    assert v1[1] == v2[1] and "hidden value" not in v1[1]["content"]
    shown = build_messages(f, replace(b, facts=("length 8-15 characters",)), PROMPT_V2)
    assert "hidden value: length 8-15 characters" in shown[1]["content"]


def test_engine_records_prompt_version() -> None:
    f = make_finding()
    e = PlainTriageEngine(ScriptedClient([RuntimeError("x")]), prompt_version=PROMPT_V2)
    assert e.steps.prompt_version == PROMPT_V2
    assert (
        e.steps.lookup_cache({"finding": f, "bundle": make_bundle(f)})["key"]
        != (
            PlainTriageEngine(ScriptedClient([])).steps.lookup_cache(
                {"finding": f, "bundle": make_bundle(f)}
            )["key"]
        )
    )


def test_v2_needs_both_variants() -> None:
    with pytest.raises(LlmCacheError):
        build_pipeline(BuildOptions(filter_version="v2", variants=(Variant.B,)))
