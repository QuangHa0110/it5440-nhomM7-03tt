"""Tính lại khoảng Wilson 95% và McNemar chính xác từ các số đếm ghi trong báo cáo.

Chỉ kiểm phép tính: số đếm gốc được chép tay từ báo cáo và bài báo, không tái tạo từ dữ liệu thô.
Chạy: python Experiments/evaluation_scripts/tinh_lai_thong_ke.py
"""

import sys
from math import comb, sqrt

Z = 1.959964

COUNTS = [
    ("Đợt thử: cảnh báo biến mất trước merge", 14, 17),
    ("Đợt thử: báo sai hiệu dụng", 3, 17),
    ("BenchmarkJava: B phân loại đúng", 122, 163),
    ("BenchmarkJava: C phân loại đúng", 152, 163),
    ("BenchmarkJava: B loại cảnh báo sai", 51, 74),
    ("BenchmarkJava: C loại cảnh báo sai", 68, 74),
    ("BenchmarkJava: B loại nhầm cảnh báo thật", 1, 89),
    ("BenchmarkJava: C loại nhầm cảnh báo thật", 3, 89),
    ("Mã nguồn mở: B và C loại cảnh báo sai", 73, 99),
    ("Mã nguồn mở: B và C loại nhầm cảnh báo thật", 0, 13),
]

# (tên, số ca chỉ bên thứ nhất đúng, số ca chỉ bên thứ hai đúng)
PAIRS = [
    ("BenchmarkJava: B so với C", 8, 38),
    ("Mã nguồn mở: B so với C", 9, 10),
]


def wilson(k: int, n: int) -> tuple[float, float]:
    p = k / n
    d = 1 + Z * Z / n
    mid = (p + Z * Z / (2 * n)) / d
    half = Z * sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return max(0.0, mid - half), min(1.0, mid + half)


def mcnemar_exact(b: int, c: int) -> float:
    n = b + c
    tail = sum(comb(n, i) for i in range(min(b, c) + 1)) / 2**n
    return min(1.0, 2 * tail)


def so_ca_that_can(nham: int, nguong: float = 0.1) -> int:
    """Số ca Thật ít nhất để cận trên Wilson không quá ngưỡng khi loại nhầm `nham` ca."""
    n = nham + 1
    while wilson(nham, n)[1] > nguong:
        n += 1
    return n


def xac_suat_dat(n: int, ti_le: float, nguong: float = 0.1) -> float:
    """Xác suất cận trên Wilson không quá ngưỡng nếu tỉ lệ loại nhầm thật là `ti_le`."""
    dat = [k for k in range(n + 1) if wilson(k, n)[1] <= nguong]
    return sum(comb(n, k) * ti_le**k * (1 - ti_le) ** (n - k) for k in dat)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    print("Tỉ lệ (khoảng Wilson 95%)")
    for name, k, n in COUNTS:
        lo, hi = wilson(k, n)
        print(f"  {name}: {k}/{n} = {k / n:.1%} ({lo:.1%}–{hi:.1%})")
    print("McNemar chính xác hai phía")
    for name, b, c in PAIRS:
        print(f"  {name}: {b} so với {c}, p = {mcnemar_exact(b, c):.3g}")
    print("Cỡ mẫu để cận trên Wilson của tỉ lệ loại nhầm không quá 10%")
    for k in range(5):
        print(f"  Loại nhầm {k} ca: cần ít nhất {so_ca_that_can(k)} ca Thật")
    for n in (35, 53, 113):
        x = ", ".join(f"{p:.0%}: {xac_suat_dat(n, p):.0%}" for p in (0.01, 0.02, 0.03, 0.05))
        print(f"  {n} ca Thật, xác suất đạt theo tỉ lệ loại nhầm thật: {x}")


if __name__ == "__main__":
    main()
