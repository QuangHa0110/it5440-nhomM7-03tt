"""Dữ kiện về giá trị bị che của cảnh báo secret (bộ lọc v2).

Giá trị secret không được gửi cho mô hình, nhưng che hết thì mô hình không phân biệt được chuỗi
viết cứng với một biểu thức mã như `this.apiKey = apiKey`. Ở đây chỉ tính mô tả ngay tại máy.
Không dữ kiện nào chứa giá trị hoặc một phần của giá trị.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
import threading
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass, replace
from pathlib import Path, PurePosixPath

from pr_triage.context.token_facts import BCRYPT, bcrypt_facts, jwt_facts, pem_facts
from pr_triage.core.models import ContextBundle, Finding, Variant
from pr_triage.core.ports import ContextPort
from pr_triage.core.secrets import PATTERNS, is_reference

_CODE = {
    ".java", ".kt", ".kts", ".groovy", ".scala", ".js", ".jsx", ".mjs", ".cjs", ".ts", ".tsx",
    ".vue", ".py", ".go", ".rb", ".cs", ".php", ".c", ".cc", ".cpp", ".h", ".rs", ".swift",
}  # fmt: skip
_SKIP_DIRS = {".git", "node_modules", "target", "build", "dist", "vendor", ".gradle", ".venv"}
_MAX_BYTES = 1_000_000
_MAX_VALUES = 3
_PLACEHOLDER = re.compile(
    r"(?i)(change[-_]?me|example|sample|dummy|placeholder|your[-_]?|xxxx|\*{3,}|\.\.\.|<[^>]+>|"
    r"fake|mock|foobar|redacted|todo)"
)
_TEST = re.compile(r"(?i)(^|/)(tests?|__tests__|testdata|fixtures?|mocks?|e2e|it)(/|$)")
_TEST_FILE = re.compile(r"(Tests?|IT|ITCase|TestCase)\.\w+$|(^|[._-])(test|spec)s?\.\w+$|^test_")
_DOC = re.compile(r"(?i)(^|/)(docs?|examples?|samples?|demo)(/|$)|\.(md|adoc|rst|txt)$")
_DOC_STRICT = re.compile(r"(?i)(^|/)docs?(/|$)|\.(md|adoc|rst)$")
_EXAMPLE_DIR = re.compile(r"(?i)(^|/)(examples?|samples?|demo)(/|$)")
_I18N = re.compile(r"(?i)(^|/)(i18n|locales?|lang|messages[^/]*)(/|$|\.)")
_COMMENT = ("//", "#", "*", "/*", "<!--", "--")


@dataclass(frozen=True)
class _Value:
    kind: str
    key: str
    text: str
    literal: bool
    trailing: str


def _values(line: str, code: bool) -> list[_Value]:
    out: list[_Value] = []
    taken: list[tuple[int, int]] = []
    for p in PATTERNS:
        for m in p.regex.finditer(line):
            s, e = m.span(p.value_group)
            text = m.group(p.value_group)
            if any(s < b and a < e for a, b in taken):
                continue
            if p.value_group and is_reference(text):
                continue
            taken.append((s, e))
            head = line[:s]
            inside = any(head.count(q) % 2 for q in "\"'`")
            key = re.split(r"\s*[:=]", m.group(1))[0] if p.value_group else ""
            literal = inside or not code or not p.value_group
            out.append(_Value(p.kind, key, text, literal, line[e:]))
    return out


def file_role(rel: str, strict: bool = False) -> str:
    """Vai trò của tệp. `strict` (v3) sửa ba chỗ đoán sai của v2:

    - tệp `.txt` không mặc nhiên là tài liệu (nhiều tệp mật khẩu là `.txt`);
    - mã Java trong thư mục `lang` hay `messages` vẫn là mã chạy, không phải chuỗi giao diện;
    - thư mục `examples`, `samples`, `demo` được tách riêng, không coi là tài liệu.
    """
    code = PurePosixPath(rel).suffix.lower() in _CODE
    if _TEST.search(rel) or _TEST_FILE.search(PurePosixPath(rel).name):
        return "test code"
    if _I18N.search(rel) and not (strict and code):
        return "user-interface messages"
    if strict:
        if _DOC_STRICT.search(rel):
            return "documentation or example"
        if _EXAMPLE_DIR.search(rel):
            return "example or sample code"
    elif _DOC.search(rel):
        return "documentation or example"
    return "application source" if code else "configuration or other"


def _length(n: int) -> str:
    for top, name in ((7, "under 8"), (15, "8-15"), (31, "16-31")):
        if n <= top:
            return name
    return "32 or more"


def _randomness(v: str) -> str:
    """Mức ngẫu nhiên theo entropy trên ký tự, chỉ trả về ba mức."""
    h = -sum(c / len(v) * math.log2(c / len(v)) for c in Counter(v).values())
    classes = sum(bool(re.search(p, v)) for p in (r"[a-z]", r"[A-Z]", r"\d"))
    if len(v) >= 16 and h >= 3.5 and classes >= 2:
        return "high"
    return "medium" if len(v) >= 10 and h >= 3.0 and classes >= 2 else "low"


def _describe(v: _Value, strict: bool = False) -> list[str]:
    if not v.literal:
        what = "a method call or expression" if v.trailing.startswith(("(", ")")) else "code"
        if re.search(r"[(\[]", v.text):
            what = "a method call or expression"
        return [f"the hidden text is {what} (variable, call or keyword), not a string literal"]
    facts = [
        "the hidden text is a literal value",
        f"length {_length(len(v.text))} characters",
        f"randomness {_randomness(v.text)}",
    ]
    if v.kind != "credential-assignment":
        facts.append(f"matches the format of: {v.kind}")
    if _PLACEHOLDER.search(v.text):
        facts.append("contains placeholder wording")
    if re.fullmatch(r"[A-Z][A-Z0-9]*(_[A-Z0-9]+)+", v.text):
        facts.append("looks like the name of an environment variable or constant")
    # v2 bỏ cả chữ số nên `Password123` bị coi là trùng tên khóa `password`; v3 giữ chữ số.
    norm = re.compile(r"[^a-z0-9]" if strict else r"[^a-z]")
    if v.key and norm.sub("", v.text.lower()) == norm.sub("", v.key.lower()):
        facts.append("identical to the key name")
    if any(ord(c) > 127 and c.isalpha() for c in v.text) or re.match(
        r"\s+[^\W\d_]{2,}", v.trailing
    ):
        facts.append("reads like a sentence or message")
    return facts


def _files(root: Path) -> Iterator[tuple[str, str]]:
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if _SKIP_DIRS.intersection(rel.parts):
            continue
        try:
            if not path.is_file() or path.stat().st_size > _MAX_BYTES:
                continue
            data = path.read_bytes()
        except OSError:
            continue
        if b"\x00" not in data[:4096]:
            yield rel.as_posix(), data.decode("utf-8", "replace")


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()


def _is_comment(line: str, strict: bool) -> bool:
    s = line.lstrip()
    if strict and s.startswith("-----"):  # dòng PEM, không phải chú thích SQL
        return False
    return s.startswith(_COMMENT)


def _token_facts(v: _Value, lines: list[str], no: int, rel: str) -> list[str]:
    if v.kind == "jwt":
        return jwt_facts(v.text)
    if BCRYPT.fullmatch(v.text):
        return bcrypt_facts(v.text, lines[max(no - 3, 0) : no + 1], rel)
    return []


class SecretFacts:
    """Thêm dữ kiện vào ngữ cảnh của cảnh báo CWE-798; các cảnh báo khác giữ nguyên.

    `version="v3"` còn xử lý CWE-321 (JWT ghi trong mã), mã băm bcrypt và khóa riêng PEM, đồng thời
    sửa các chỗ đoán sai của v2 (xem `file_role`). Mặc định là v2 để các lượt chạy cũ tái lập.
    """

    def __init__(self, inner: ContextPort, version: str = "v2") -> None:
        self._inner = inner
        self.variant: Variant = inner.variant
        self._strict = version != "v2"
        self._cwes = {"CWE-798", "CWE-321"} if self._strict else {"CWE-798"}
        self._seen: dict[Path, dict[str, set[str]]] = {}
        self._lock = threading.Lock()

    def _index(self, root: Path) -> dict[str, set[str]]:
        """Mã băm giá trị -> các tệp có giá trị đó. Quét cả kho một lần."""
        with self._lock:
            if root not in self._seen:
                found: dict[str, set[str]] = {}
                for rel, text in _files(root):
                    code = PurePosixPath(rel).suffix.lower() in _CODE
                    for line in text.splitlines():
                        for v in _values(line, code):
                            if v.literal:
                                found.setdefault(_digest(v.text), set()).add(rel)
                self._seen[root] = found
            return self._seen[root]

    def _describe_value(
        self, v: _Value, f: Finding, root: Path, lines: list[str], no: int
    ) -> list[str]:
        pem = self._strict and v.kind == "private-key"
        if pem:
            desc = pem_facts(lines[no - 1 : no + 79]) or ["the hidden text is a private key"]
        else:
            desc = _describe(v, self._strict)
            if self._strict:
                desc += _token_facts(v, lines, no, f.file)
        if _is_comment(lines[no - 1], self._strict):
            desc.append("the line is commented out")
        if v.literal and not pem:  # đầu khối PEM giống nhau ở mọi khóa nên không đem so sánh
            others = self._index(root).get(_digest(v.text), set()) - {f.file}
            live = sum(file_role(o, self._strict) != "test code" for o in others)
            desc.append(f"same value found in {len(others)} other files, {live} of them not tests")
        return desc

    def facts(self, f: Finding, root: Path) -> tuple[str, ...]:
        if f.cwe not in self._cwes:
            return ()
        try:
            lines = (root / f.file).read_text("utf-8", errors="replace").splitlines()
        except OSError:
            return ()
        code = PurePosixPath(f.file).suffix.lower() in _CODE
        out = [f"file role: {file_role(f.file, self._strict)}"]
        n = 0
        for no in range(f.line_start, min(f.line_end, len(lines)) + 1):
            line = lines[no - 1]
            values = _values(line, code)
            for v in values:
                n += 1
                if n > _MAX_VALUES:
                    break
                out.append(f"line {no}: " + "; ".join(self._describe_value(v, f, root, lines, no)))
            if self._strict:  # mã băm bcrypt không có mẫu riêng trong core.secrets
                for m in BCRYPT.finditer(line):
                    if n < _MAX_VALUES and all(m.group(0) != v.text for v in values):
                        n += 1
                        desc = bcrypt_facts(m.group(0), lines[max(no - 3, 0) : no + 1], f.file)
                        out.append(f"line {no}: " + "; ".join(desc))
        return tuple(out) if n else ()

    def extract(self, finding: Finding, checkout: Path) -> ContextBundle:
        b = self._inner.extract(finding, checkout)
        facts = self.facts(finding, checkout)
        if not facts:
            return b
        raw = b.bundle_hash + json.dumps(facts)
        return replace(b, facts=facts, bundle_hash=hashlib.sha256(raw.encode()).hexdigest())
