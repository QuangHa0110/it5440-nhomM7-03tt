"""Thân hàm cùng tệp mà dòng bị báo dùng tới (bộ lọc v5).

Cách B chỉ có ±10 dòng. Khi dòng bị báo dùng giá trị do một hàm cùng tệp tạo ra, hoặc gọi thẳng
một hàm cùng tệp, mà hàm đó nằm ngoài cửa sổ, mô hình phải đoán hàm làm gì. Thêm đúng thân hàm
đó, tối đa hai hàm, không đi sang tệp khác.
"""

from __future__ import annotations

from collections.abc import Sequence

from tree_sitter import Node

from pr_triage.context.dataflow import _args, _line, _params, _walk
from pr_triage.context.symbols import JavaFile
from pr_triage.core.models import ContextSlice, Finding

_MAX_HELPERS = 2
_MAX_HELPER_LINES = 40


def _used_nodes(jf: JavaFile, method: Node, first: int, last: int) -> list[Node]:
    """Nút trên dòng bị báo, cộng biểu thức gán cho các biến mà những dòng đó dùng."""
    nodes = _walk(method)
    flagged = [n for n in nodes if first <= _line(n) <= last]
    used = {jf.text(n) for n in flagged if n.type == "identifier"}
    values: list[Node] = []
    for n in nodes:
        if _line(n) > last:
            continue
        if n.type == "variable_declarator":
            name, value = n.child_by_field_name("name"), n.child_by_field_name("value")
        elif n.type == "assignment_expression":
            name, value = n.child_by_field_name("left"), n.child_by_field_name("right")
        else:
            continue
        if value is not None and jf.text(name) in used:
            values += _walk(value)
    return flagged + values


def _is_own_call(jf: JavaFile, call: Node, own_types: list[str]) -> bool:
    """`f()`, `this.f()` hoặc `LớpNày.f()`; lời gọi trên đối tượng khác không tính."""
    receiver = call.child_by_field_name("object")
    return receiver is None or receiver.type == "this" or jf.text(receiver) in own_types


def local_helper_slices(
    jf: JavaFile, finding: Finding, shown: Sequence[ContextSlice]
) -> list[ContextSlice]:
    method = jf.enclosing_method_node(finding.line_start)
    if method is None:
        return []
    own_types = jf.method_info(method).qualified.split(".")[:-1]
    bodies = [m for m in jf.method_nodes() if m.child_by_field_name("body") is not None]
    out: list[ContextSlice] = []
    seen = {method.start_byte}
    for call in _used_nodes(jf, method, finding.line_start, finding.line_end):
        if call.type != "method_invocation" or not _is_own_call(jf, call, own_types):
            continue
        name, argc = jf.text(call.child_by_field_name("name")), len(_args(call))
        target = next(
            (m for m in bodies if jf.method_info(m).name == name and len(_params(jf, m)) == argc),
            None,
        )
        if target is None or target.start_byte in seen:
            continue
        seen.add(target.start_byte)
        info = jf.method_info(target)
        visible = any(
            s.file == jf.rel_path and s.start <= info.start and s.end >= info.end for s in shown
        )
        if visible or info.end - info.start >= _MAX_HELPER_LINES:
            continue
        text = jf.line_text(info.start, info.end)
        out.append(ContextSlice(jf.rel_path, info.start, info.end, "local-helper", text))
        if len(out) == _MAX_HELPERS:
            break
    return out
