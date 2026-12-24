"""Chỉ mục ký hiệu bằng tree-sitter-java: hàm bao quanh, thân hàm, lời gọi (ADR 0005).

Ý tưởng dựng ngữ cảnh tất định bằng tree-sitter lấy từ sift-sast (Apache-2.0).
Không sao chép mã.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass
from pathlib import Path

import tree_sitter_java
from tree_sitter import Language, Node, Parser

_LANG = Language(tree_sitter_java.language())
_METHOD_KINDS = {"method_declaration", "constructor_declaration"}
_TYPE_KINDS = {
    "class_declaration",
    "interface_declaration",
    "enum_declaration",
    "record_declaration",
}
_CONFIG_EXT = frozenset(
    {".xml", ".properties", ".yml", ".yaml", ".factories", ".json", ".conf", ".imports"}
)
_MAX_CONFIG_BYTES = 1_000_000


@dataclass(frozen=True)
class Method:
    qualified: str
    name: str
    file: str
    start: int
    end: int
    params: tuple[str, ...]


def _text(node: Node | None, src: bytes) -> str:
    return src[node.start_byte : node.end_byte].decode("utf-8", "replace") if node else ""


class JavaFile:
    def __init__(self, rel_path: str, source: bytes) -> None:
        self.rel_path = rel_path
        self.source = source
        self.tree = Parser(_LANG).parse(source)

    def _type_chain(self, node: Node) -> list[str]:
        names: list[str] = []
        cur: Node | None = node.parent
        while cur is not None:
            if cur.type in _TYPE_KINDS:
                names.append(_text(cur.child_by_field_name("name"), self.source))
            cur = cur.parent
        return list(reversed(names))

    def _method_of(self, node: Node) -> Method:
        name = _text(node.child_by_field_name("name"), self.source)
        params_node = node.child_by_field_name("parameters")
        params: list[str] = []
        if params_node is not None:
            for p in params_node.named_children:
                if p.type in ("formal_parameter", "spread_parameter"):
                    params.append(_text(p.child_by_field_name("name"), self.source))
        qualified = ".".join([*self._type_chain(node), name])
        return Method(
            qualified,
            name,
            self.rel_path,
            node.start_point[0] + 1,
            node.end_point[0] + 1,
            tuple(params),
        )

    def methods(self) -> list[Method]:
        out: list[Method] = []
        stack = [self.tree.root_node]
        while stack:
            n = stack.pop()
            if n.type in _METHOD_KINDS:
                out.append(self._method_of(n))
            stack.extend(n.children)
        return sorted(out, key=lambda m: m.start)

    def enclosing_method_node(self, line: int) -> Node | None:
        text = self.source.decode("utf-8", "replace").splitlines()
        row = max(min(line, len(text)) - 1, 0)
        col = len(text[row]) - len(text[row].lstrip()) if text else 0
        point = (row, col)
        node = self.tree.root_node.descendant_for_point_range(point, point)
        while node is not None and node.type not in _METHOD_KINDS:
            node = node.parent
        return node

    def enclosing_method(self, line: int) -> Method | None:
        """Hàm nhỏ nhất chứa dòng `line` (đánh số từ 1)."""
        node = self.enclosing_method_node(line)
        return self._method_of(node) if node is not None else None

    def method_info(self, node: Node) -> Method:
        return self._method_of(node)

    def text(self, node: Node | None) -> str:
        return _text(node, self.source)

    def line_text(self, start: int, end: int) -> str:
        lines = self.source.decode("utf-8", "replace").splitlines()
        return "\n".join(lines[max(start - 1, 0) : end])

    def method_nodes(self) -> list[Node]:
        out: list[Node] = []
        stack = [self.tree.root_node]
        while stack:
            n = stack.pop()
            if n.type in _METHOD_KINDS:
                out.append(n)
            stack.extend(n.children)
        return sorted(out, key=lambda n: n.start_byte)


class SymbolIndex:
    def __init__(self, root: Path) -> None:
        self._root = root
        self._cache: dict[str, JavaFile | None] = {}
        self._lock = threading.Lock()
        self._ready = False
        self._methods: dict[str, list[tuple[JavaFile, Node]]] = {}
        self._calls: dict[str, list[tuple[JavaFile, Node]]] = {}
        self._config: list[str] | None = None

    def file(self, rel_path: str) -> JavaFile | None:
        if rel_path not in self._cache:
            path = self._root / rel_path
            self._cache[rel_path] = (
                JavaFile(rel_path, path.read_bytes())
                if path.suffix == ".java" and path.exists()
                else None
            )
        return self._cache[rel_path]

    def files(self, limit: int = 20000) -> list[str]:
        skip = {".git", "target", "build", "node_modules", ".gradle"}
        out: list[str] = []
        for p in sorted(self._root.rglob("*.java")):
            rel = p.relative_to(self._root)
            if skip.intersection(rel.parts):
                continue
            out.append(rel.as_posix())
            if len(out) >= limit:
                break
        return out

    def warm(self) -> None:
        """Duyệt cả repo một lần để lập bảng tên hàm; các lần tra sau không đọc lại mã.

        Có khóa: luồng đến sau phải chờ luồng đang dựng xong. Trước đây cờ `_ready` bật ngay từ đầu,
        nên luồng thứ hai thấy bảng còn rỗng và báo "không thấy nơi gọi" dù có.
        """
        with self._lock:
            if self._ready:
                return
            self._build()
            self._ready = True

    def _build(self) -> None:
        for rel in self.files():
            jf = self.file(rel)
            if jf is None:
                continue
            stack = [jf.tree.root_node]
            while stack:
                n = stack.pop()
                if n.type in _METHOD_KINDS:
                    table = self._methods
                elif n.type == "method_invocation":
                    table = self._calls
                else:
                    stack.extend(reversed(n.children))
                    continue
                name = jf.text(n.child_by_field_name("name"))
                table.setdefault(name, []).append((jf, n))
                stack.extend(reversed(n.children))
        for found in self._calls.values():
            found.sort(key=lambda t: (t[0].rel_path, t[1].start_byte))

    def config_files(self, limit: int = 20000) -> list[str]:
        """Tệp cấu hình có thể nêu tên lớp: bean XML, web.xml, properties, YAML, META-INF/services.

        Dùng để biết một lớp có được nạp hoặc tạo bằng cấu hình không (bộ lọc v4).
        """
        if self._config is None:
            skip = {".git", "target", "build", "node_modules", ".gradle", "dist", "vendor"}
            out: list[str] = []
            for p in sorted(self._root.rglob("*")):
                rel = p.relative_to(self._root)
                if skip.intersection(rel.parts) or not p.is_file():
                    continue
                if p.suffix.lower() in _CONFIG_EXT or "services" in rel.parts[:-1]:
                    out.append(rel.as_posix())
                    if len(out) >= limit:
                        break
            self._config = out
        return list(self._config)

    def read_config(self, rel_path: str) -> bytes:
        """Nội dung tệp cấu hình; rỗng khi không đọc được hoặc quá lớn."""
        path = self._root / rel_path
        try:
            if path.stat().st_size > _MAX_CONFIG_BYTES:
                return b""
            return path.read_bytes()
        except OSError:
            return b""

    def methods_named(self, name: str) -> list[tuple[JavaFile, Node]]:
        self.warm()
        return list(self._methods.get(name, ()))

    def calls_of(self, name: str) -> list[tuple[JavaFile, Node]]:
        self.warm()
        return list(self._calls.get(name, ()))

    def enclosing_symbol(self, rel_path: str, line: int) -> str | None:
        f = self.file(rel_path)
        m = f.enclosing_method(line) if f else None
        return m.qualified if m else None
