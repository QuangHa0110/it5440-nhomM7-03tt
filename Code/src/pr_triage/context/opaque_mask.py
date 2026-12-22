"""Che chuỗi giống khóa mà bộ che secret bỏ sót, trước khi gửi (bộ lọc v4).

`mask` chỉ che giá trị đi sau tên khóa nhạy cảm hay có định dạng token nổi tiếng. Một chuỗi dài
lẫn chữ và số nằm ở chỗ khác (hằng khóa, mã định danh) thì lọt qua. Lớp chặn của cầu nối chặn cả
lời gọi khi còn thấy chuỗi như thế, và cảnh báo đó thành "chưa rõ" dù mô hình chưa được hỏi. Che
sớm ở đây thì lời gọi đi được mà không gửi thêm gì ra ngoài: chỉ có ít hơn.
"""

from __future__ import annotations

import hashlib
from dataclasses import replace
from pathlib import Path

from pr_triage.core.models import ContextBundle, Finding, Variant
from pr_triage.core.ports import ContextPort
from pr_triage.core.secrets import mask_opaque


class OpaqueMask:
    """Bọc một nhà cung cấp ngữ cảnh và che chuỗi giống khóa trong các đoạn mã của gói."""

    def __init__(self, inner: ContextPort) -> None:
        self._inner = inner
        self.variant: Variant = inner.variant

    def extract(self, finding: Finding, checkout: Path) -> ContextBundle:
        bundle = self._inner.extract(finding, checkout)
        masked = 0
        slices = []
        for s in bundle.slices:
            text, n = mask_opaque(s.text)
            masked += n
            slices.append(replace(s, text=text) if n else s)
        if not masked:  # gói không đổi thì giữ nguyên mã băm, bộ nhớ đệm cũ vẫn dùng được
            return bundle
        digest = hashlib.sha256((bundle.bundle_hash + "|opaque").encode()).hexdigest()
        return replace(bundle, slices=tuple(slices), bundle_hash=digest)
