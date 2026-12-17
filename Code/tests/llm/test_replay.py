import json
from pathlib import Path

import pytest

from pr_triage.cli import main
from pr_triage.core.models import Variant, VerdictLabel
from pr_triage.llm.config import LlmConfig
from pr_triage.pipeline import build
from pr_triage.pipeline.build import BuildOptions
from tests.factories import make_bundle, make_finding
from tests.llm.fakes_llm import ScriptedClient

F = make_finding()
B = make_bundle(F, Variant.B)
GOOD = json.dumps(
    {
        "label": "likely_false",
        "explanation": "ok",
        "evidence": [{"file": F.file, "line": 42}],
        "missing_context": [],
    }
)
LIVE_CFG = LlmConfig(base_url="http://localhost:1/v1", model="test-model")


def _record(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(build, "OpenAICompatClient", lambda cfg: ScriptedClient([GOOD]))
    opts = BuildOptions(llm_cache=str(tmp_path))
    build._engine(opts, build._llm_config(opts, LIVE_CFG)).triage(F, B)


def test_replay_returns_saved_verdict_without_env(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    _record(tmp_path, monkeypatch)
    opts = BuildOptions(llm_cache=str(tmp_path), llm_replay=True)
    cfg = build._llm_config(opts, LlmConfig(base_url="", model=""))
    v = build._engine(opts, cfg).triage(F, B)
    assert cfg.model == "test-model"
    assert v.label is VerdictLabel.LIKELY_FALSE and v.cached


def test_replay_miss_is_unknown(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _record(tmp_path, monkeypatch)
    opts = BuildOptions(llm_cache=str(tmp_path), llm_replay=True)
    other = make_finding(rule="java.other")
    v = build._engine(opts, build._llm_config(opts, LIVE_CFG)).triage(other, B)
    assert v.label is VerdictLabel.UNKNOWN and v.error and "replay" in v.error


def test_replay_needs_recorded_cache(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="live"):
        build._llm_config(BuildOptions(llm_cache=str(tmp_path), llm_replay=True), LIVE_CFG)
    with pytest.raises(ValueError, match="--llm-cache"):
        build._llm_config(BuildOptions(llm_replay=True), LIVE_CFG)


def test_cache_cannot_mix_models(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    _record(tmp_path, monkeypatch)
    other = LlmConfig(base_url="http://localhost:1/v1", model="other-model")
    with pytest.raises(ValueError, match="khác"):
        build._llm_config(BuildOptions(llm_cache=str(tmp_path)), other)


def test_cli_reports_replay_error_without_traceback(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setenv("PR_TRIAGE_NO_DOTENV", "1")
    monkeypatch.setattr(build, "verify_rules", lambda rules, lock: None)
    code = main(
        [
            "run",
            "--base",
            "a",
            "--head",
            "b",
            "--pr",
            "1",
            "--llm-replay",
            "--db",
            str(tmp_path / "s"),
        ]
    )
    assert code == 2 and "--llm-cache" in capsys.readouterr().err
