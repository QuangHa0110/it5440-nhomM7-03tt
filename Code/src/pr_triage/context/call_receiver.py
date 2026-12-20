"""Lời gọi tìm theo tên có thật sự gọi hàm của lớp bị báo không (bộ lọc v3).

Tìm theo tên và số tham số bắt cả hàm cùng tên ở lớp khác (`parse`, `get`, `run`...), nên mô hình
có thể được cho xem một lời gọi của hàm khác. Ở đây xếp từng lời gọi theo kiểu khai báo của biến
người nhận, chỉ bằng cú pháp: tham số, biến cục bộ và trường khai báo trong cùng tệp. Không suy
kiểu qua lời gọi nối tiếp, import tĩnh hay trường thừa kế, nên các ca đó là "chưa biết", không
phải "sai".
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from tree_sitter import Node

from pr_triage.context.symbols import JavaFile

_TYPE_NODES = frozenset(
    {"class_declaration", "interface_declaration", "enum_declaration", "record_declaration"}
)
_IDENT = re.compile(r"[A-Za-z_$][\w$]*")
_GENERICS = re.compile(r"<[^<>]*>")
_KEYWORDS = frozenset({"extends", "implements", "permits"})

SAME_TYPE, UNRESOLVED, OTHER_TYPE = 0, 1, 2


@dataclass(frozen=True)
class Target:
    """Lớp chứa hàm bị báo: tên đơn và các kiểu cha khai báo ở đầu lớp."""

    own: str
    supers: frozenset[str]
    file: str


def target_of(jf: JavaFile, method: Node) -> Target:
    node = method.parent
    while node is not None and node.type not in _TYPE_NODES:
        node = node.parent
    if node is None:
        return Target("", frozenset(), jf.rel_path)
    heads = [node.child_by_field_name(f) for f in ("superclass", "interfaces")]
    heads += [c for c in node.children if c.type == "extends_interfaces"]
    supers = {w for h in heads for w in _IDENT.findall(jf.text(h))} - _KEYWORDS
    return Target(jf.text(node.child_by_field_name("name")), frozenset(supers), jf.rel_path)


def _simple_type(text: str) -> str:
    """`java.util.Map<String, List<X>>[]` thành `Map`."""
    prev = None
    while prev != text:
        prev, text = text, _GENERICS.sub("", text)
    return text.replace("[]", "").strip().rsplit(".", 1)[-1]


def _scope_declaration(jf: JavaFile, scope: Node, before: int, name: str) -> str | None:
    """Kiểu khai báo của `name` trong phạm vi `scope`, nhìn từ vị trí byte `before`."""
    if scope.type in ("method_declaration", "constructor_declaration"):
        params = scope.child_by_field_name("parameters")
        for p in params.named_children if params is not None else ():
            if p.type == "formal_parameter" and jf.text(p.child_by_field_name("name")) == name:
                return jf.text(p.child_by_field_name("type"))
        return None
    if (
        scope.type == "enhanced_for_statement"
        and jf.text(scope.child_by_field_name("name")) == name
    ):
        return jf.text(scope.child_by_field_name("type"))
    found: str | None = None
    for child in scope.children:
        if child.start_byte >= before and child.type != "field_declaration":
            break  # biến cục bộ khai báo sau lời gọi không có hiệu lực; trường thì ở đâu cũng được
        if child.type in ("local_variable_declaration", "field_declaration"):
            for d in child.children_by_field_name("declarator"):
                if jf.text(d.child_by_field_name("name")) == name:
                    found = jf.text(child.child_by_field_name("type"))
    return found


def _declared_type(jf: JavaFile, call: Node, name: str) -> str | None:
    node = call.parent
    while node is not None:
        found = _scope_declaration(jf, node, call.start_byte, name)
        if found is not None:
            return found
        node = node.parent
    return None


def _rank_of_type(type_name: str, target: Target) -> int:
    return SAME_TYPE if type_name == target.own or type_name in target.supers else OTHER_TYPE


def receiver_rank(jf: JavaFile, call: Node, target: Target) -> int:
    """0 gọi đúng lớp hoặc kiểu cha của nó, 1 chưa biết kiểu người nhận, 2 người nhận kiểu khác."""
    obj = call.child_by_field_name("object")
    same_file = jf.rel_path == target.file
    if obj is None or obj.type in ("this", "super"):
        return SAME_TYPE if same_file else UNRESOLVED
    if obj.type == "object_creation_expression":
        return _rank_of_type(_simple_type(jf.text(obj.child_by_field_name("type"))), target)
    if obj.type != "identifier":
        return UNRESOLVED
    name = jf.text(obj)
    declared = _declared_type(jf, call, name)
    if declared is None or declared == "var":
        return _rank_of_type(name, target) if name[:1].isupper() else UNRESOLVED  # `Lớp.hàm(...)`
    return _rank_of_type(_simple_type(declared), target)
