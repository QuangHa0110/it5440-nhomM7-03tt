"""Bộ lọc v4: lắp ráp, băm cấu hình và dòng lệnh."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from pr_triage import cli
from pr_triage.context import DataflowProvider, OpaqueMask, RepoContext, SecretFacts
from pr_triage.core.models import Variant
from pr_triage.llm.config import LlmConfig
from pr_triage.llm.prompt import PROMPT_V4
from pr_triage.pipeline import build
from pr_triage.pipeline.build import BuildOptions, LlmCacheError, build_pipeline
from tests.fakes import FakeLlm
from tests.helpers import REPO_ROOT
from tests.pipeline.test_build_rules_lock import _setup

CFG = LlmConfig(base_url="http://localhost:1/v1", model="m")


def opts(tmp: Path, version: str, **kw: Any) -> BuildOptions:
    rules, lock = _setup(tmp)
    return BuildOptions(
        rules=[str(rules)],
        rules_lock=str(lock),
        db=str(tmp / "s.sqlite"),
        catalog=str(REPO_ROOT / "configs/context/java.yml"),
        filter_version=version,
        **kw,
    )


def test_v4_needs_both_variants_and_display_b(tmp_path: Path) -> None:
    with pytest.raises(LlmCacheError):
        build_pipeline(opts(tmp_path, "v4", variants=(Variant.B,)), llm=FakeLlm())
    with pytest.raises(LlmCacheError):
        build_pipeline(opts(tmp_path, "v4", display=Variant.C), llm=FakeLlm())


def test_v4_masks_last_and_turns_reachability_on_for_b(tmp_path: Path) -> None:
    pipe, store = build_pipeline(opts(tmp_path, "v4"), llm=FakeLlm())
    try:
        b, c = pipe.contexts[Variant.B], pipe.contexts[Variant.C]
        assert isinstance(b, OpaqueMask) and isinstance(c, OpaqueMask)
        inner_b = b._inner
        assert isinstance(inner_b, RepoContext) and inner_b._reachability is True
        inner_c = c._inner
        assert isinstance(inner_c, SecretFacts) and isinstance(inner_c._inner, DataflowProvider)
        assert pipe.cascade is True and pipe.policy.fallback is Variant.C
    finally:
        store.close()


def test_v3_wiring_is_unchanged_by_v4(tmp_path: Path) -> None:
    pipe, store = build_pipeline(opts(tmp_path, "v3"), llm=FakeLlm())
    try:
        b = pipe.contexts[Variant.B]
        assert isinstance(b, RepoContext) and b._reachability is False
        assert not isinstance(pipe.contexts[Variant.C], OpaqueMask)
    finally:
        store.close()


def test_manifest_hash_differs_between_all_versions(tmp_path: Path) -> None:
    hashes = {v: build.manifest_hash(opts(tmp_path, v), CFG) for v in ("v1", "v2", "v3", "v4")}
    assert len(set(hashes.values())) == 4


def test_engine_uses_prompt_v4(tmp_path: Path) -> None:
    engine = build._engine(opts(tmp_path, "v4", engine="plain"), CFG)
    assert engine.steps.prompt_version == PROMPT_V4  # type: ignore[attr-defined]


def test_cli_accepts_filter_v4() -> None:
    args = cli.parser().parse_args(
        ["run", "--repo", ".", "--base", "a", "--head", "b", "--pr", "1", "--filter", "v4"]
    )
    assert args.filter_version == "v4"
