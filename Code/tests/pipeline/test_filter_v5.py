"""Bộ lọc v5: v4 cộng thân hàm cùng tệp mà dòng bị báo dùng tới."""

from __future__ import annotations

from pathlib import Path

import pytest

from pr_triage import cli
from pr_triage.context import OpaqueMask, RepoContext
from pr_triage.core.models import Variant
from pr_triage.llm.prompt import PROMPT_V4
from pr_triage.pipeline import build
from pr_triage.pipeline.build import LlmCacheError, build_pipeline
from tests.fakes import FakeLlm
from tests.pipeline.test_filter_v4 import CFG, opts


def test_v5_needs_both_variants_and_display_b(tmp_path: Path) -> None:
    with pytest.raises(LlmCacheError):
        build_pipeline(opts(tmp_path, "v5", variants=(Variant.B,)), llm=FakeLlm())
    with pytest.raises(LlmCacheError):
        build_pipeline(opts(tmp_path, "v5", display=Variant.C), llm=FakeLlm())


def test_v5_is_v4_with_local_helpers_on_for_b(tmp_path: Path) -> None:
    pipe, store = build_pipeline(opts(tmp_path, "v5"), llm=FakeLlm())
    try:
        b, c = pipe.contexts[Variant.B], pipe.contexts[Variant.C]
        assert isinstance(b, OpaqueMask) and isinstance(c, OpaqueMask)
        inner_b = b._inner
        assert isinstance(inner_b, RepoContext)
        assert inner_b._reachability is True and inner_b._local_helpers is True
        assert pipe.cascade is True and pipe.policy.fallback is Variant.C
    finally:
        store.close()


def test_v4_wiring_is_unchanged_by_v5(tmp_path: Path) -> None:
    pipe, store = build_pipeline(opts(tmp_path, "v4"), llm=FakeLlm())
    try:
        assert pipe.contexts[Variant.B]._inner._local_helpers is False  # type: ignore[attr-defined]
    finally:
        store.close()


def test_v5_uses_the_v4_prompt_and_its_own_manifest_hash(tmp_path: Path) -> None:
    engine = build._engine(opts(tmp_path, "v5", engine="plain"), CFG)
    assert engine.steps.prompt_version == PROMPT_V4  # type: ignore[attr-defined]
    versions = ("v1", "v2", "v3", "v4", "v5")
    hashes = {v: build.manifest_hash(opts(tmp_path, v), CFG) for v in versions}
    assert len(set(hashes.values())) == 5


def test_cli_accepts_filter_v5() -> None:
    args = cli.parser().parse_args(
        ["run", "--repo", ".", "--base", "a", "--head", "b", "--pr", "1", "--filter", "v5"]
    )
    assert args.filter_version == "v5"
