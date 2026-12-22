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
# v4: hàm do bộ chứa phụ thuộc (DI) hay bộ nhận tin gọi, không có lời gọi nào trong mã.
_DI_ANNOTATIONS = frozenset(
    {"Autowired", "Inject", "Resource", "Provides", "Subscribe", "OnMessage", "WebMethod"}
)
# v4: chú thích ở đầu lớp cho biết framework tạo lớp mà không cần `new` trong mã.
_CLASS_ENTRY_ANNOTATIONS = frozenset(
    {
        "Component", "Service", "Repository", "Controller", "RestController", "Configuration",
        "ControllerAdvice", "RestControllerAdvice", "SpringBootApplication",
        "ConfigurationProperties", "Entity", "Embeddable", "MappedSuperclass", "WebServlet",
        "WebFilter", "WebListener", "Path", "Provider", "ManagedBean", "Named", "Singleton",
        "Stateless", "Stateful", "MessageDriven", "Mapper", "FeignClient",
    }
)  # fmt: skip
_CLASS_KINDS = ("class_declaration", "enum_declaration", "record_declaration")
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
    in_main: bool = False  # v4: lời gọi nằm trong `static ... main(String[])`


@dataclass(frozen=True)
class Usage:
    kind: str  # "callers" hoặc "usages"
    subject: str
    facts: tuple[str, ...]
    slices: tuple[ContextSlice, ...]


def _plural(n: int, one: str, many: str) -> str:
    return f"{n} {one if n == 1 else many}"


def _site(rel: str, line: int, rank: int = 1, in_main: bool = False) -> Site:
    return Site(rel, line, file_role(rel) == "test code", rank, in_main)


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


def _in_main(jf: JavaFile, call: Node) -> bool:
    """Lời gọi nằm trong `static ... main(...)`: chạy tay hoặc dòng lệnh, không phải mã ứng dụng."""
    node = call.parent
    while node is not None and node.type not in ("method_declaration", "constructor_declaration"):
        node = node.parent
    if node is None or node.type != "method_declaration":
        return False
    if jf.text(node.child_by_field_name("name")) != "main":
        return False
    return _modifiers(jf, node)[2] and _param_count(node) == 1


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
    reachability: bool = False,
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
        in_main = reachability and _in_main(cjf, c)
        sites.append(_site(cjf.rel_path, c.start_point[0] + 1, rank, in_main))
    annotations, visibility, static = _modifiers(jf, method)
    facts = [
        _summary(f"callers of {info.qualified}", sites, "call site")
        if sites
        else f"callers of {info.qualified}: no call site found in {len(index.files())} Java files "
        "(calls through reflection, method references or other languages are not detected)",
    ]
    if sites:
        facts.append(_by_receiver(sites, target.own))
        if reachability and not [s for s in sites if not s.test and not s.in_main]:
            facts.append(
                f"no call site of {info.qualified} is application code: "
                f"{sum(s.test for s in sites)} in test code, "
                f"{sum(s.in_main and not s.test for s in sites)} inside main() methods "
                "(manual demos or command-line tools)"
            )
    facts.append(f"{info.qualified} is {visibility}")
    entries = [
        f"@{a}"
        for a in annotations
        if a in _ENTRY_ANNOTATIONS or (reachability and a in _DI_ANNOTATIONS)
    ]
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
    if (
        reachability
        and not sites
        and not entries
        and "Override" not in annotations
        and (supertype is None)
    ):
        facts.append(
            f"{info.qualified} is unreachable from the repository: no call site, not a framework "
            "entry point, and no supertype method that it could implement"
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


def _initializer_of(jf: JavaFile, line: int) -> tuple[Node, str] | None:
    """Khối `static { }` hoặc khối khởi tạo của lớp chứa dòng `line`; hàm hay lớp con thì không."""
    text = jf.source.decode("utf-8", "replace").splitlines()
    row = max(min(line, len(text)) - 1, 0)
    col = len(text[row]) - len(text[row].lstrip()) if text else 0
    node: Node | None = jf.tree.root_node.descendant_for_point_range((row, col), (row, col))
    while node is not None:
        if node.type == "static_initializer":
            return node, "static initializer"
        if node.type == "block" and node.parent is not None and node.parent.type == "class_body":
            return node, "initializer block"
        if node.type in ("method_declaration", "constructor_declaration", *_CLASS_KINDS):
            return None
        node = node.parent
    return None


def _class_usage(index: SymbolIndex, jf: JavaFile, node: Node, kind: str) -> Usage | None:
    """Lớp chứa khối khởi tạo hay hàm tạo bị báo có ai tạo, nạp hay nêu tên nó không (bộ lọc v4).

    Khối `static { }` chạy khi lớp được nạp, hàm tạo chạy khi có `new`. Lớp mà cả mã Java lẫn tệp
    cấu hình đều không nhắc tới thì không bao giờ được nạp, trừ khi framework tìm lớp theo chú
    thích hay kiểu cha, hoặc nạp bằng reflection từ một chuỗi tên lớp (chuỗi đó cũng được đếm).
    """
    cls: Node | None = node.parent
    while cls is not None and cls.type not in _CLASS_KINDS:
        cls = cls.parent
    if cls is None:
        return None
    name = jf.text(cls.child_by_field_name("name"))
    if not name:
        return None
    index.warm()
    word = re.compile(rb"(?<![\w$])" + re.escape(name.encode()) + rb"(?![\w$])")
    java_files = index.files()
    in_java = 0
    for rel in java_files:
        other = index.file(rel)
        if other is None:
            continue
        source = other.source
        if other is jf:  # chính thân lớp không tính là có người dùng nó
            source = source[: cls.start_byte] + source[cls.end_byte :]
        if word.search(source):
            in_java += 1
    config_files = index.config_files()
    in_config = sum(bool(word.search(index.read_config(rel))) for rel in config_files)
    searched = f"{len(java_files)} Java files and {len(config_files)} configuration files"
    annotations = [a for a in _modifiers(jf, cls)[0] if a in _CLASS_ENTRY_ANNOTATIONS]
    has_super = bool(cls.child_by_field_name("superclass") or cls.child_by_field_name("interfaces"))
    body = jf.source[cls.start_byte : cls.end_byte]
    has_main = bool(re.search(rb"static\s+void\s+main\s*\(", body))
    facts: list[str] = []
    framework = bool(annotations) or has_super or has_main
    if in_java + in_config:
        facts.append(
            f"class {name} is named in {in_java} other Java files and {in_config} configuration "
            f"files ({searched} searched)"
        )
    elif framework:
        facts.append(
            f"class {name} is not named anywhere else in the repository ({searched} searched)"
        )
    else:
        facts.append(
            f"class {name} is not named anywhere else in the repository ({searched} searched): "
            f"nothing creates or loads it, so its {kind} does not run "
            "(loading through reflection from a computed name is not detected)"
        )
    if annotations:
        facts.append(
            f"class {name} is managed by a framework ({', '.join('@' + a for a in annotations)})"
        )
    if has_super:
        facts.append(
            f"class {name} extends or implements another type, so a framework or library may "
            "create it through the supertype"
        )
    if has_main:
        facts.append(f"class {name} has a main() method, so it is a program entry point")
    return Usage("class", name, tuple(facts), ())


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
    reachability: bool = False,
) -> Usage | None:
    """Nơi gọi của hàm chứa dòng báo, hoặc nơi dùng của biến khai báo ở dòng báo.

    `reachability` (bộ lọc v4) thêm: lời gọi chỉ nằm trong test hay `main()`, hàm không ai chạy
    được, và lớp chứa khối khởi tạo hoặc hàm tạo mà không ai nhắc tới.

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
            return _class_usage(index, jf, method, "constructor") if reachability else None
        index.warm()
        return _callers(index, jf, method, entry_points, max_sites, reachability)
    if reachability:
        init = _initializer_of(jf, finding.line_start)
        if init is not None:
            return _class_usage(index, jf, init[0], init[1])
    name = _declared_name(jf, finding.line_start)
    return _usages(index, jf, name, finding.line_start, max_sites) if name else None
