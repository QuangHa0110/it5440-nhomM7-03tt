import json
import subprocess
from pathlib import Path

import pytest

from pr_triage.core.errors import LlmError
from pr_triage.llm.claude_cli import ClaudeCliClient
from pr_triage.llm.config import LlmConfig
from pr_triage.pipeline import build
from pr_triage.pipeline.build import BuildOptions

CFG = LlmConfig(base_url="", model="claude-cli:claude-x", allow_external=True)
MSGS = [{"role": "system", "content": "dòng 1\ndòng 2"}, {"role": "user", "content": "dữ liệu"}]


class FakeRunner:
    def __init__(self, *outs: object) -> None:
        self.outs = list(outs)
        self.calls: list[tuple[list[str], str]] = []
        self.system = ""
        self.cwd_files: list[str] = []

    def __call__(
        self, cmd: list[str], stdin: str, cwd: str, timeout: float
    ) -> "subprocess.CompletedProcess[str]":
        self.calls.append((cmd, stdin))
        self.system = Path(cmd[cmd.index("--system-prompt-file") + 1]).read_text("utf-8")
        self.cwd_files = [p.name for p in Path(cwd).iterdir()]
        out = self.outs.pop(0)
        if isinstance(out, Exception):
            raise out
        return subprocess.CompletedProcess(cmd, 0, out if isinstance(out, str) else json.dumps(out))


def reply(**kw: object) -> dict[str, object]:
    usage = {"input_tokens": 2, "cache_creation_input_tokens": 90, "cache_read_input_tokens": 8,
             "output_tokens": 5}  # fmt: skip
    return {"result": "{}", "is_error": False, "stop_reason": "end_turn", "usage": usage,
            "modelUsage": {"claude-x": {}}, **kw}  # fmt: skip


def client(runner: FakeRunner, cfg: LlmConfig = CFG) -> ClaudeCliClient:
    return ClaudeCliClient(cfg, runner=runner, executable="claude", backoff_s=0)


def test_call_is_isolated_and_counts_all_input_tokens() -> None:
    r = FakeRunner(reply())
    res = client(r).chat(MSGS)
    cmd, stdin = r.calls[0]
    assert cmd[cmd.index("--model") + 1] == "claude-x"
    assert cmd[cmd.index("--tools") + 1] == "" and cmd[cmd.index("--setting-sources") + 1] == ""
    assert "--strict-mcp-config" in cmd and r.cwd_files == []
    assert r.system == "dòng 1\ndòng 2" and stdin == "dữ liệu"
    assert (res.tokens_in, res.tokens_out, res.model) == (100, 5, "claude-x")


def test_repair_turn_keeps_previous_answer() -> None:
    r = FakeRunner(reply())
    client(r).chat(
        [*MSGS, {"role": "assistant", "content": "sai"}, {"role": "user", "content": "sửa"}]
    )
    assert "[assistant]\nsai" in r.calls[0][1] and r.calls[0][1].endswith("sửa")


def test_truncated_output_is_reported_as_length() -> None:
    assert client(FakeRunner(reply(stop_reason="max_tokens"))).chat(MSGS).finish_reason == "length"


def test_retries_then_succeeds() -> None:
    r = FakeRunner(subprocess.TimeoutExpired("claude", 1), "không phải json", reply())
    assert client(r).chat(MSGS).text == "{}"
    assert len(r.calls) == 3


def test_error_result_raises() -> None:
    bad = reply(is_error=True, result="hết hạn mức")
    with pytest.raises(LlmError, match="hết hạn mức"):
        client(FakeRunner(bad, bad, bad)).chat(MSGS)


def test_needs_external_permission() -> None:
    r = FakeRunner()
    cfg = LlmConfig(base_url="", model=CFG.model)
    with pytest.raises(LlmError, match="ALLOW_EXTERNAL"):
        client(r, cfg).chat(MSGS)
    assert r.calls == []


def test_pipeline_selects_cli_by_model_prefix() -> None:
    engine = build._engine(BuildOptions(engine="plain"), CFG)
    assert isinstance(engine.steps.client, ClaudeCliClient)  # type: ignore[attr-defined]
