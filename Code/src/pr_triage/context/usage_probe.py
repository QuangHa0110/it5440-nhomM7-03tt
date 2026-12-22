"""Dò nơi gọi của hàm chứa dòng báo và nơi dùng của hằng số khai báo ở dòng báo (bộ lọc v3).

Người rà soát thật tìm cả repo để biết hàm bị báo có ai gọi không và hằng số bị báo dùng vào đâu.
Cách B chỉ có vài dòng quanh vị trí báo nên không trả lời được, và v1 buộc mô hình trả "chưa rõ".

Tìm bằng cú pháp (tree-sitter), khớp theo tên và số tham số. Lời gọi qua reflection, tham chiếu hàm
hay ngôn ngữ khác không thấy được, nên dữ kiện "không thấy nơi gọi" ghi rõ phạm vi đã tìm.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import PurePosixPath

from tree_sitter import Node

from pr_triage.context.call_receiver import (
    OTHER_TYPE,
    SAME_TYPE,
    UNRESOLVED,
    receiver_rank,
    target_of,
)
from pr_triage.context.secret_facts import file_role
from pr_triage.context.symbols import JavaFile, SymbolIndex
from pr_triage.core.models import ContextSlice, Finding

# Chú thích cho biết framework, không phải mã trong repo, là bên gọi hàm.
_ENTRY_ANNOTATIONS = frozenset(
    {
        "RequestMapping", "GetMapping", "PostMapping", "PutMapping", "DeleteMapping",
        "PatchMapping", "Path", "GET", "POST", "PUT", "DELETE", "ExceptionHandler",
        "InitBinder", "ModelAttribute", "Scheduled", "EventListener", "KafkaListener",
        "RabbitListener", "JmsListener", "StreamListener", "PostConstruct", "PreDestroy",
        "Bean", "Test", "ParameterizedTest", "BeforeEach", "AfterEach", "BeforeAll",
        "AfterAll", "Before", "After",
    }
)  # fmt: skip
_MAX_MATCHES = 400
_MAX_CLASSIFY = 300
_CALLER_WINDOW = (5, 3)  # số dòng lấy trước và sau lời gọi
_USAGE_WINDOW = (2, 2)


@dataclass(frozen=True)
class Site:
    file: str
    line: int
    test: bool
    rank: int = 1  # 0: đúng lớp hoặc kiểu cha của nó, 1: chưa biết kiểu người nhận, 2: kiểu khác


@dataclass(frozen=True)
class Usage:
    kind: str  # "callers" hoặc "usages"
    subject: str
    facts: tuple[str, ...]
    slices: tuple[ContextSlice, ...]


def _plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _site(rel: str, line: int, rank: int = 1) -> Site:
    return Site(rel, line, file_role(rel) == "test code", rank)


def _argc(call: Node) -> int:
    args = call.child_by_field_name("arguments")
    return len(args.named_children) if args is not None else 0


def _modifiers(jf: JavaFile, method: Node) -> tuple[list[str], str, bool]:
    """Tên chú thích (không có @), mức truy cập và việc hàm có static không."""
    annotations: list[str] = []
    visibility = "package-private"
    static = False
    for child in method.children:
        if child.type != "modifiers":
            continue
        for m in child.children:
            if m.type in ("marker_annotation", "annotation"):
                annotations.append(jf.text(m.child_by_field_name("name")).split(".")[-1])
            elif m.type in ("public", "private", "protected"):
                visibility = m.type
            elif m.type == "static":
                static = True
    return annotations, visibility, static


def _supertype_note(method: Node) -> str | None:
    """Hàm của lớp ẩn danh hay lớp có kiểu cha có thể được JDK, thư viện gọi qua kiểu cha."""
    node = method.parent
    while node is not None:
        if node.type == "class_body" and node.parent is not None:
            if node.parent.type == "object_creation_expression":
                return "an anonymous class"
        elif node.type in ("class_declaration", "enum_declaration", "record_declaration"):
            if node.child_by_field_name("superclass") or node.child_by_field_name("interfaces"):
                return "a class that extends or implements another type"
            return None
        node = node.parent
    return None


def _param_count(method: Node) -> int | None:
    """Số tham số, hoặc None khi hàm có tham số biến thiên (không so khớp theo số tham số)."""
    params = method.child_by_field_name("parameters")
    if params is None:
        return 0
    if any(p.type == "spread_parameter" for p in params.named_children):
        return None
    return sum(p.type == "formal_parameter" for p in params.named_children)


def _pick(sites: list[Site], limit: int) -> list[Site]:
    """Đúng kiểu trước, mã chạy trước mã kiểm thử, mỗi tệp một chỗ trước khi lấy chỗ thứ hai."""
    first: list[Site] = []
    rest: list[Site] = []
    seen: set[str] = set()
    for s in sorted(sites, key=lambda s: (s.rank, s.test, s.file, s.line)):
        (rest if s.file in seen else first).append(s)
        seen.add(s.file)
    return (first + rest)[:limit]


def _slices(
    index: SymbolIndex, sites: list[Site], role: str, window: tuple[int, int]
) -> list[ContextSlice]:
    out: list[ContextSlice] = []
    for s in sites:
        jf = index.file(s.file)
        if jf is None:
            continue
        total = jf.source.count(b"\n") + 1
        start, end = max(s.line - window[0], 1), min(s.line + window[1], total)
        out.append(ContextSlice(s.file, start, end, role, jf.line_text(start, end)))
    return out


def _summary(label: str, sites: list[Site], noun: str) -> str:
    files = len({s.file for s in sites})
    tests = sum(s.test for s in sites)
    return (
        f"{label}: {_plural(len(sites), noun, noun + 's')} in {files} files ({tests} in test code)"
    )


def _callers(
    index: SymbolIndex,
    jf: JavaFile,
    method: Node,
    entry_points: frozenset[str],
    max_sites: int,
) -> Usage:
    info = jf.method_info(method)
    argc = _param_count(method)
    inside = (method.start_byte, method.end_byte)
    target = target_of(jf, method)
    sites: list[Site] = []
    for cjf, c in index.calls_of(info.name):
        if (argc is not None and _argc(c) != argc) or (
            cjf is jf and inside[0] <= c.start_byte <= inside[1]
        ):
            continue
        # tên chung như `get`, `run` có hàng nghìn lời gọi: chỉ xếp loại số đầu, còn lại "chưa biết"
        rank = receiver_rank(cjf, c, target) if len(sites) < _MAX_CLASSIFY else UNRESOLVED
        sites.append(_site(cjf.rel_path, c.start_point[0] + 1, rank))
    annotations, visibility, static = _modifiers(jf, method)
    facts = [
        _summary(f"callers of {info.qualified}", sites, "call site")
        if sites
        else f"callers of {info.qualified}: no call site found in {len(index.files())} Java files "
        "(calls through reflection, method references or other languages are not detected)",
    ]
    if sites:
        facts.append(_by_receiver(sites, target.own))
    facts.append(f"{info.qualified} is {visibility}")
    entries = [f"@{a}" for a in annotations if a in _ENTRY_ANNOTATIONS]
    if info.name in entry_points:
        entries.append(info.name)
    if entries:
        facts.append(
            f"{info.qualified} is a framework entry point ({', '.join(entries)}); "
            "the framework, not repository code, calls it"
        )
    # hàm private hoặc static không thể cài đặt hàm của kiểu cha
    supertype = None if visibility == "private" or static else _supertype_note(method)
    if "Override" in annotations:
        facts.append(
            f"{info.qualified} overrides or implements a supertype method (@Override), "
            "so callers may use the supertype"
        )
    elif supertype is not None:
        facts.append(
            f"{info.qualified} is declared in {supertype}; if it implements a supertype method, "
            "a framework or library may call it through the supertype"
        )
    shared = len(index.methods_named(info.name))
    if shared > 1:
        facts.append(
            f"the name {info.name} is shared by {shared} methods, so call sites match by name "
            "and argument count only"
        )
    return Usage(
        "callers",
        info.qualified,
        tuple(facts),
        # lời gọi trên kiểu khác gần như chắc chắn là hàm cùng tên của lớp khác: không đưa vào gói
        tuple(
            _slices(
                index,
                _pick([s for s in sites if s.rank != OTHER_TYPE], max_sites),
                "caller",
                _CALLER_WINDOW,
            )
        ),
    )


def _by_receiver(sites: list[Site], own: str) -> str:
    """Chia các lời gọi tìm theo tên thành đúng lớp, chưa biết kiểu và kiểu khác."""
    same = sum(s.rank == SAME_TYPE for s in sites)
    unresolved = sum(s.rank == UNRESOLVED for s in sites)
    other = sum(s.rank == OTHER_TYPE for s in sites)
    parts = [f"{same} on {own} or in the same class"]
    if unresolved:
        parts.append(f"{unresolved} with an unresolved receiver")
    if other:
        parts.append(f"{other} on another declared type")
    return "call sites by receiver: " + ", ".join(parts)


def _declared_name(jf: JavaFile, line: int) -> str | None:
    """Tên biến hoặc hằng được khai báo ở dòng `line` (trường lớp hoặc biến cục bộ)."""
    lines = jf.source.decode("utf-8", "replace").splitlines()
    if not 1 <= line <= len(lines):
        return None
    row = line - 1
    col = len(lines[row]) - len(lines[row].lstrip())
    node: Node | None = jf.tree.root_node.descendant_for_point_range((row, col), (row, col))
    while node is not None and node.type not in ("field_declaration", "local_variable_declaration"):
        node = node.parent
    if node is None:
        return None
    for child in node.named_children:
        if child.type == "variable_declarator":
            return jf.text(child.child_by_field_name("name")) or None
    return None


def _usages(index: SymbolIndex, jf: JavaFile, name: str, decl_line: int, max_sites: int) -> Usage:
    index.warm()  # parse một lần cả repo; `file()` sau đó lấy từ bộ nhớ
    word = re.compile(rb"(?<![\w$])" + re.escape(name.encode()) + rb"(?![\w$])")
    sites: list[Site] = []
    for rel in index.files():
        other = index.file(rel)
        if other is None:
            continue
        for m in word.finditer(other.source):
            line = other.source.count(b"\n", 0, m.start()) + 1
            if other is jf and line == decl_line:
                continue
            sites.append(_site(rel, line))
            if len(sites) >= _MAX_MATCHES:
                break
        if len(sites) >= _MAX_MATCHES:
            break
    if sites:
        fact = _summary(f"usages of {name}", sites, "reference")
    else:
        fact = (
            f"usages of {name}: no reference found outside its declaration in "
            f"{len(index.files())} Java files"
        )
    return Usage(
        "usages",
        name,
        (fact,),
        tuple(_slices(index, _pick(sites, max_sites), "usage", _USAGE_WINDOW)),
    )


def find_usage(
    index: SymbolIndex,
    finding: Finding,
    entry_points: frozenset[str] = frozenset(),
    max_sites: int = 3,
) -> Usage | None:
    """Nơi gọi của hàm chứa dòng báo, hoặc nơi dùng của biến khai báo ở dòng báo.

    Trả None khi tệp không phải Java hoặc không có gì để dò.
    """
    if PurePosixPath(finding.file).suffix.lower() != ".java":
        return None
    jf = index.file(finding.file)
    if jf is None:
        return None
    method = jf.enclosing_method_node(finding.line_start)
    if method is not None:
        if method.type == "constructor_declaration":
            return None
        index.warm()
        return _callers(index, jf, method, entry_points, max_sites)
    name = _declared_name(jf, finding.line_start)
    return _usages(index, jf, name, finding.line_start, max_sites) if name else None
