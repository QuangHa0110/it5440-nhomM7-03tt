"""Đầu ra dòng lệnh luôn là UTF-8.

Trên Windows, khi đầu ra được chuyển hướng hoặc nối ống, Python dùng bảng mã của hệ thống
(thường là cp1252) và in tiếng Việt sẽ gây UnicodeEncodeError.
"""

from __future__ import annotations

import io
import sys


def use_utf8() -> None:
    for stream in (sys.stdout, sys.stderr):
        if isinstance(stream, io.TextIOWrapper):
            stream.reconfigure(encoding="utf-8")
