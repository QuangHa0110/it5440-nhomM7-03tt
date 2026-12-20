"""Client gọi `claude -p` (Claude Code CLI), dùng khi có tài khoản Claude mà không có khóa API.

CLI không cho đặt temperature và seed, nên hai giá trị đó trong cấu hình không có tác dụng.
Mỗi lần gọi chạy trong thư mục tạm rỗng, không công cụ, không nạp cấu hình hay MCP của người dùng.
"""

from __future__ import annotations

import json
import logging
import shutil
import subprocess
import tempfile
import time
from collections.abc import Callable
from pathlib import Path

from pr_triage.core.errors import LlmError
from pr_triage.llm.client import ChatResult
from pr_triage.llm.config import CLAUDE_CLI_PREFIX, LlmConfig

log = logging.getLogger("pr_triage.llm")

Runner = Callable[[list[str], str, str, float], "subprocess.CompletedProcess[str]"]


def _run(cmd: list[str], stdin: str, cwd: str, timeout: float) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        cmd, input=stdin, cwd=cwd, timeout=timeout, capture_output=True, text=True, encoding="utf-8"
    )


def _prompt(messages: list[dict[str, str]]) -> str:
    """CLI nhận một lượt: lượt sửa định dạng được nối vào sau, có ghi vai."""
    turns = [m for m in messages if m["role"] != "system"]
    if len(turns) == 1:
        return turns[0]["content"]
    return "\n\n".join(f"[{m['role']}]\n{m['content']}" for m in turns)


class ClaudeCliClient:
    def __init__(
        self,
        config: LlmConfig,
        runner: Runner = _run,
        executable: str | None = None,
        max_attempts: int = 3,
        backoff_s: float = 2.0,
    ) -> None:
        self._cfg = config
        self._runner = runner
        self._exe = executable or shutil.which("claude") or ""
        self._max_attempts = max_attempts
        self._backoff = backoff_s

    @property
    def config(self) -> LlmConfig:
        return self._cfg

    def chat(self, messages: list[dict[str, str]]) -> ChatResult:
        if not self._cfg.allow_external:
            raise LlmError("claude -p gửi mã ra ngoài: cần PR_TRIAGE_LLM_ALLOW_EXTERNAL=1")
        if not self._exe:
            raise LlmError("không tìm thấy lệnh claude trên PATH")
        system = "\n\n".join(m["content"] for m in messages if m["role"] == "system")
        last = ""
        for attempt in range(1, self._max_attempts + 1):
            start = time.monotonic()
            try:
                proc = self._call(system, _prompt(messages))
                return self._parse(proc, int((time.monotonic() - start) * 1000))
            except subprocess.TimeoutExpired:
                last = f"claude -p quá {self._cfg.timeout_s:.0f} giây"
            except (OSError, LlmError) as exc:
                last = str(exc)
            log.warning("claude -p lần %d/%d lỗi: %s", attempt, self._max_attempts, last)
            if attempt < self._max_attempts:
                time.sleep(self._backoff * attempt)
        raise LlmError(last)

    def _call(self, system: str, prompt: str) -> subprocess.CompletedProcess[str]:
        with (
            tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as work,
            tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as conf,
        ):
            # Truyền bằng tệp: claude.cmd trên Windows cắt đối số có xuống dòng.
            sys_file = Path(conf) / "system.txt"
            sys_file.write_text(system, "utf-8")
            cmd = [
                self._exe, "-p", "--output-format", "json",
                "--model", self._cfg.model.removeprefix(CLAUDE_CLI_PREFIX),
                "--system-prompt-file", str(sys_file),
                "--tools", "", "--setting-sources", "", "--strict-mcp-config",
                "--no-session-persistence", "--disable-slash-commands",
            ]  # fmt: skip
            return self._runner(cmd, prompt, work, self._cfg.timeout_s)

    def _parse(self, proc: subprocess.CompletedProcess[str], latency_ms: int) -> ChatResult:
        try:
            data = json.loads(proc.stdout)
            if proc.returncode != 0 or data.get("is_error"):
                raise LlmError(f"claude -p báo lỗi: {str(data.get('result', ''))[:200]}")
            usage = data.get("usage", {})
            # Token đọc và ghi bộ đệm prompt vẫn là đầu vào; cộng cả ba để không đếm thiếu.
            tokens_in = sum(
                int(usage.get(k) or 0)
                for k in (
                    "input_tokens",
                    "cache_creation_input_tokens",
                    "cache_read_input_tokens",
                )
            )
            stop = str(data.get("stop_reason") or "")
            return ChatResult(
                text=str(data["result"]),
                tokens_in=tokens_in,
                tokens_out=int(usage.get("output_tokens") or 0),
                latency_ms=latency_ms,
                finish_reason="length" if stop == "max_tokens" else stop,
                model=",".join(data.get("modelUsage") or {}) or self._cfg.model,
            )
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            detail = (proc.stderr or proc.stdout or "")[:200]
            raise LlmError(
                f"claude -p trả về sai định dạng (mã {proc.returncode}): {detail}"
            ) from exc
