"""In tiếng Việt không được làm hỏng lệnh khi đầu ra dùng bảng mã cp1252 (mặc định trên Windows)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize(
    "cmd",
    [
        ["-c", "from pr_triage.cli import main; main(['--help'])"],
        ["scripts/demo_repo.py", "--help"],
        ["scripts/fetch_semgrep_rules.py", "--help"],
    ],
)
def test_help_survives_cp1252_pipe(cmd: list[str]) -> None:
    env = {**os.environ, "PYTHONIOENCODING": "cp1252", "PYTHONUTF8": "0"}
    p = subprocess.run([sys.executable, *cmd], cwd=ROOT, env=env, capture_output=True, timeout=120)
    assert p.returncode == 0, p.stderr.decode("utf-8", "replace")
    p.stdout.decode("utf-8")
