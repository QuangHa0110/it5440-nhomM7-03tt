"""Cách B có thêm ngữ cảnh lấy từ cả repo (bộ lọc v3).

Cách B chỉ có vài dòng quanh vị trí báo. Người rà soát thật còn tìm xem hàm có ai gọi, hằng số
được dùng vào việc gì, tệp cấu hình thuộc profile nào và ứng dụng có Spring Security không.
`RepoContext` bọc một nhà cung cấp B và thêm đúng những thứ đó, có trần dung lượng. Nơi gọi và
nơi dùng đi vào gói dưới dạng đoạn mã (để mô hình trích dòng làm bằng chứng), phần còn lại dưới
dạng dữ kiện do công cụ tính.

Đoạn mã thêm vào đi qua `make_bundle` nên bị che secret như mọi đoạn khác (ADR 0013, 0020 D4).
"""

from __future__ import annotations

import hashlib
import json
import re
import threading
from dataclasses import replace
from pathlib import Path, PurePosixPath

from pr_triage.context.bundle import make_bundle
from pr_triage.context.config_probe import config_facts, spring_security_facts
from pr_triage.context.local_helpers import local_helper_slices
from pr_triage.context.symbols import SymbolIndex
from pr_triage.context.usage_probe import find_usage
from pr_triage.core.models import ContextBundle, ContextSlice, Finding, Variant
from pr_triage.core.ports import ContextPort

_SECURITY_RULE = re.compile(r"(?i)actuator|csrf|cors|spring-?security|permit-?all")
# Khóa viết cứng lộ cho ai đọc được kho, mã có chạy hay không. Prompt v4 loại thông tin xác thực
# khỏi quy tắc "không ai chạy được", nên gói cũng không mang dữ kiện đó để khỏi mâu thuẫn.
_CREDENTIAL_CWES = frozenset({"CWE-798", "CWE-321"})


class RepoContext:
    variant: Variant

    def __init__(
        self,
        inner: ContextPort,
        *,
        entry_points: frozenset[str] = frozenset(),
        max_sites: int = 3,
        max_chars: int = 6000,
        reachability: bool = False,
        local_helpers: bool = False,
    ) -> None:
        self._inner = inner
        self.variant = inner.variant
        self._entry_points = entry_points
        self._max_sites = max_sites
        self._max_chars = max_chars
        self._reachability = reachability  # v4: dữ kiện hàm/lớp không ai chạy được
        self._local_helpers = local_helpers  # v5: thân hàm cùng tệp mà dòng bị báo dùng tới
        self._indexes: dict[Path, SymbolIndex] = {}
        self._lock = threading.Lock()

    def _index(self, root: Path) -> SymbolIndex:
        """Mỗi lần chạy một repo; sang repo khác thì bỏ chỉ mục cũ để không phình bộ nhớ."""
        with self._lock:
            if root not in self._indexes:
                self._indexes.clear()
                self._indexes[root] = SymbolIndex(root)
            return self._indexes[root]

    def _extra(
        self, f: Finding, root: Path, shown: tuple[ContextSlice, ...]
    ) -> tuple[list[ContextSlice], list[str]]:
        slices: list[ContextSlice] = []
        facts: list[str] = []
        if PurePosixPath(f.file).suffix.lower() == ".java":
            reach = self._reachability and f.cwe not in _CREDENTIAL_CWES
            usage = find_usage(self._index(root), f, self._entry_points, self._max_sites, reach)
            if usage is not None:
                facts += usage.facts
                slices += usage.slices
            if self._local_helpers and f.cwe not in _CREDENTIAL_CWES:
                jf = self._index(root).file(f.file)
                if jf is not None:  # đặt trước để trần dung lượng không cắt mất
                    slices = local_helper_slices(jf, f, (*shown, *slices)) + slices
        else:
            facts += config_facts(root, f)
        if _SECURITY_RULE.search(" ".join(f.rule_ids) + " " + f.message):
            facts += spring_security_facts(root)
        return slices, facts

    def _within_budget(self, slices: list[ContextSlice]) -> list[ContextSlice]:
        """Giữ các đoạn thêm theo thứ tự cho tới khi hết trần; dữ kiện không bị cắt."""
        kept: list[ContextSlice] = []
        used = 0
        for s in slices:
            if used + len(s.text) > self._max_chars:
                break
            kept.append(s)
            used += len(s.text)
        return kept

    def extract(self, finding: Finding, checkout: Path) -> ContextBundle:
        base = self._inner.extract(finding, checkout)
        try:
            slices, facts = self._extra(finding, checkout, base.slices)
        except Exception as exc:
            # Phần thêm chỉ bổ sung cho gói B. Lỗi bất ngờ (cây cú pháp quá sâu, tệp lạ) không được
            # làm hỏng cả lượt chạy, nên giữ gói gốc và ghi lỗi vào `missing` để dễ thấy.
            note = f"ngữ cảnh thêm của v3 lỗi: {type(exc).__name__}"
            return replace(base, missing=(*base.missing, note))
        slices = self._within_budget(slices)
        if not slices and not facts:
            return base
        merged = make_bundle(
            base.variant,
            base.finding_id,
            [*base.slices, *slices],
            base.source,
            base.sink,
            base.sanitizers,
            base.missing,
            base.extract_ms,
        )
        all_facts = (*base.facts, *facts)
        digest = hashlib.sha256((merged.bundle_hash + json.dumps(all_facts)).encode()).hexdigest()
        return replace(merged, facts=all_facts, bundle_hash=digest)
