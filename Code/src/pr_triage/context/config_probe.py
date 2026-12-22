"""Dữ kiện từ tệp cấu hình và cấu hình bảo mật Spring của cả repo (bộ lọc v3).

Người rà soát thật xem tệp cấu hình này thuộc profile nào, cùng khóa có bị ghi đè ở profile khác
bằng biến môi trường không, và ứng dụng có Spring Security không. Cách B chỉ có vài dòng quanh
vị trí báo nên không biết. Không dữ kiện nào chứa giá trị của khóa cấu hình.
"""

from __future__ import annotations

import os
import re
from collections.abc import Iterator, Sequence
from pathlib import Path, PurePosixPath

from pr_triage.core.models import Finding
from pr_triage.core.secrets import is_reference

_SKIP_DIRS = {".git", "node_modules", "target", "build", "dist", "vendor", ".gradle", ".venv"}
_CONFIG = {".yml", ".yaml", ".properties"}
_PROFILE = re.compile(r"^(?:application|bootstrap)(?:-([\w.\-]+))?\.(?:ya?ml|properties)$")
_YAML_KEY = re.compile(r"^(\s*)([^\s:#\-][^:#]*?)\s*:\s*(.*?)\s*$")
_PROP_KEY = re.compile(r"^\s*([\w.\-\[\]]+)\s*[=:]\s*(.*?)\s*$")
_SECURITY_CLASS = re.compile(
    r"@EnableWebSecurity|SecurityFilterChain|WebSecurityConfigurerAdapter|WebSecurityConfigurer\b"
)
_ACTUATOR = re.compile(r"actuator|EndpointRequest")
_MAX_BYTES = 1_000_000
_MAX_FILES = 3000


def profile_of(rel: str) -> str | None:
    """Tên profile Spring của tệp cấu hình ("default" nếu không có hậu tố), None nếu không phải."""
    m = _PROFILE.match(PurePosixPath(rel).name)
    return None if m is None else (m.group(1) or "default")


def _pairs(rel: str, lines: Sequence[str]) -> list[tuple[int, str, str]]:
    """(số dòng, khóa đầy đủ, giá trị) của từng khóa có giá trị trong tệp .yml hoặc .properties."""
    out: list[tuple[int, str, str]] = []
    if PurePosixPath(rel).suffix.lower() == ".properties":
        for no, line in enumerate(lines, 1):
            if line.lstrip().startswith(("#", "!")):
                continue
            m = _PROP_KEY.match(line)
            if m:
                out.append((no, m.group(1), m.group(2)))
        return out
    stack: list[tuple[int, str]] = []
    for no, line in enumerate(lines, 1):
        if line.strip() == "---":
            stack.clear()
            continue
        m = _YAML_KEY.match(line)
        if not m or line.lstrip().startswith("#"):
            continue
        indent, key, value = len(m.group(1)), m.group(2).strip("'\""), m.group(3)
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if value in ("", "|", ">", "|-", ">-"):
            stack.append((indent, key))
        else:
            out.append((no, ".".join([k for _, k in stack] + [key]), value))
    return out


def property_key(rel: str, lines: Sequence[str], line_no: int) -> str | None:
    """Khóa cấu hình đầy đủ (ví dụ `spring.datasource.password`) của dòng `line_no`."""
    if PurePosixPath(rel).suffix.lower() not in _CONFIG:
        return None
    return next((k for no, k, _ in _pairs(rel, lines) if no == line_no), None)


def _read(path: Path) -> list[str] | None:
    try:
        if path.stat().st_size > _MAX_BYTES:
            return None
        return path.read_text("utf-8", errors="replace").splitlines()
    except OSError:
        return None


def _walk(root: Path, suffixes: set[str], names: set[str] | None = None) -> Iterator[Path]:
    """Tệp có đuôi hoặc tên cần tìm, theo thứ tự cố định, không đi vào thư mục sinh ra khi build."""
    seen = 0
    for base, dirs, files in os.walk(root):
        dirs[:] = sorted(d for d in dirs if d not in _SKIP_DIRS)
        for name in sorted(files):
            p = Path(base) / name
            if p.suffix.lower() in suffixes or (names is not None and name in names):
                seen += 1
                if seen > _MAX_FILES:
                    return
                yield p


def _other_definitions(root: Path, rel: str, key: str) -> list[tuple[str, str]]:
    """(profile, giá trị) của cùng khóa ở các tệp cấu hình khác."""
    found: list[tuple[str, str]] = []
    for p in _walk(root, _CONFIG):
        other = p.relative_to(root).as_posix()
        if other == rel:
            continue
        lines = _read(p)
        if lines is None:
            continue
        for _, k, v in _pairs(other, lines):
            if k == key:
                found.append((profile_of(other) or "other", v.strip("'\"")))
    return found


def config_facts(root: Path, f: Finding) -> tuple[str, ...]:
    """Profile của tệp và nơi khác định nghĩa cùng khóa. Rỗng nếu không phải tệp cấu hình."""
    if PurePosixPath(f.file).suffix.lower() not in _CONFIG:
        return ()
    out: list[str] = []
    profile = profile_of(f.file)
    if profile is not None:
        out.append(f"config profile: {profile}")
    lines = _read(root / f.file)
    key = property_key(f.file, lines, f.line_start) if lines is not None else None
    if key is None:
        return tuple(out)
    others = _other_definitions(root, f.file, key)
    if not others:
        out.append("same property key defined in no other config file")
    else:
        profiles = ", ".join(sorted({p for p, _ in others}))
        env = sum(is_reference(v) for _, v in others)
        noun = "file" if len(others) == 1 else "files"
        out.append(
            f"same property key defined in {len(others)} other config {noun} "
            f"(profiles: {profiles}); {env} of them an environment reference"
        )
    return tuple(out)


def spring_security_facts(root: Path) -> tuple[str, ...]:
    """Ứng dụng có Spring Security, có lớp cấu hình bảo mật, có tách cổng quản trị hay không."""
    builds = list(_walk(root, set(), {"pom.xml", "build.gradle", "build.gradle.kts"}))
    with_security = sum(
        "spring-boot-starter-security" in text or "spring-security" in text
        for text in ("\n".join(_read(p) or []) for p in builds)
    )
    out = [
        f"spring-security dependency: found in {with_security} of {len(builds)} build files"
        if with_security
        else f"spring-security dependency: not found in {len(builds)} build files"
    ]
    classes = actuator = 0
    for p in _walk(root, {".java"}):
        text = "\n".join(_read(p) or [])
        if _SECURITY_CLASS.search(text):
            classes += 1
            actuator += bool(_ACTUATOR.search(text))
    out.append(
        f"security configuration classes: {classes} ({actuator} mention actuator)"
        if classes
        else "no security configuration class found"
    )
    port = any(
        k == "management.server.port"
        for p in _walk(root, _CONFIG)
        for _, k, _v in _pairs(p.relative_to(root).as_posix(), _read(p) or [])
    )
    out.append("management.server.port is set" if port else "management.server.port is not set")
    return tuple(out)
