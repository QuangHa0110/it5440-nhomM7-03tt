"""Dựng lại các số của đợt quét 13/12 từ tệp đã ẩn danh: trùng nhãn B/C, kappa và ba bảng.

Chỉ dùng thư viện chuẩn. Chạy: python Experiments/evaluation_scripts/bang_dot_13_12.py
"""

from __future__ import annotations

import csv
import sys
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "raw_results/2026-12-13/canh-bao-an-danh.tsv"
LABELS = ["giữ", "loại", "chưa rõ"]
CONTEXTS = {
    "cap_ham": "Lấy được hàm chứa cảnh báo đúng hạn",
    "cap_ham,het_thoi_gian": "Bị cắt do hết thời hạn",
    "cap_ham,khong_ap_dung_luong_du_lieu": "Luật không áp dụng luồng dữ liệu",
    "du_phong_pm10_dong": "Cửa sổ mã dự phòng",
}
GROUPS = {
    "Secret viết cứng": {"CWE-321", "CWE-798"},
    "Mật mã và TLS": {"CWE-295", "CWE-319", "CWE-326", "CWE-327", "CWE-328", "CWE-704"},
    "Injection, XML, deserialization, reflection": {"CWE-89", "CWE-470", "CWE-502", "CWE-611"},
    "Cấu hình": {"CWE-200", "CWE-269"},
}


def load(path: Path = DATA) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def agreement(rows: list[dict[str, str]]) -> tuple[int, float]:
    """Số cảnh báo B và C trùng nhãn, và Cohen's kappa."""
    n = len(rows)
    same = sum(r["nhan_dinh_B"] == r["nhan_dinh_C"] for r in rows)
    b = Counter(r["nhan_dinh_B"] for r in rows)
    c = Counter(r["nhan_dinh_C"] for r in rows)
    expected = sum(b[k] * c[k] for k in b) / n**2
    return same, (same / n - expected) / (1 - expected)


def split(rows: list[dict[str, str]], column: str) -> str:
    """Số giữ/loại/chưa rõ của một cách."""
    count = Counter(r[column] for r in rows)
    return "/".join(str(count[label]) for label in LABELS)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    rows = load()
    same, kappa = agreement(rows)
    print(f"Cảnh báo: {len(rows)}; B và C trùng nhãn: {same}; kappa = {kappa:.3f}")

    print("\nBảng chéo (hàng: B, cột: C)\n" + "\t".join(["", *LABELS, "tổng"]))
    pairs = Counter((r["nhan_dinh_B"], r["nhan_dinh_C"]) for r in rows)
    for b in LABELS:
        cells = [pairs[b, c] for c in LABELS]
        print("\t".join([b, *map(str, cells), str(sum(cells))]))

    print("\nTheo ngữ cảnh C nhận được: số cảnh báo, số khác nhãn")
    for key, name in CONTEXTS.items():
        part = [r for r in rows if r["ngu_canh_C"] == key]
        print(f"{name}\t{len(part)}\t{len(part) - agreement_count(part)}")

    print("\nTheo nhóm luật: số cảnh báo, B, C (giữ/loại/chưa rõ), số khác nhãn")
    for name, cwes in GROUPS.items():
        part = [r for r in rows if r["cwe"] in cwes]
        print(
            f"{name}\t{len(part)}\t{split(part, 'nhan_dinh_B')}\t{split(part, 'nhan_dinh_C')}"
            f"\t{len(part) - agreement_count(part)}"
        )


def agreement_count(rows: list[dict[str, str]]) -> int:
    return sum(r["nhan_dinh_B"] == r["nhan_dinh_C"] for r in rows)


if __name__ == "__main__":
    main()
