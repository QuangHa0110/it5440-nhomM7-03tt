"""Lập bảng v1, v2, v3, v4 trên 35 cảnh báo mã nguồn mở có nhãn cuối.

v1 và v2 lấy đa số ba lượt trong nhan-35-ca.tsv; v3 và v4 là một lượt trong nhan-dinh-v3-v4.tsv.
Kết luận đúng: cảnh báo Thật được likely_true, cảnh báo Sai được likely_false;
unknown không tính là đúng.

    python Experiments/evaluation_scripts/bang_pr_mo_v3_v4.py
"""

from __future__ import annotations

import collections
import csv
from pathlib import Path

RAW = Path(__file__).resolve().parents[1] / "raw_results"
LABELLED = RAW / "2026-12-19-pr-mo" / "nhan-35-ca.tsv"
NEW = RAW / "2026-12-22-v3-v4-ma-nguon-mo" / "nhan-dinh-v3-v4.tsv"


def read(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def majority(votes: list[str]) -> str:
    label, count = collections.Counter(votes).most_common(1)[0]
    return label if count * 2 > len(votes) else "unknown"


def row(name: str, ok_false: int, false: int, ok_real: int, real: int, unknown: int) -> None:
    right = f"{ok_false + ok_real:>7}/{false + real}"
    print(f"{name:<20}{right}{ok_false:>11}/{false}{ok_real:>9}/{real}{unknown:>10}")


def main() -> None:
    labelled = read(LABELLED)
    new = {row["ma_ca"]: row for row in read(NEW)}
    truth = {row["ma_ca"]: row["nhan_cuoi"] for row in labelled}
    runs: dict[str, dict[str, str]] = {}
    for name, prefix in (
        ("v1, chỉ B", "B_v1_luot_"),
        ("v1, chỉ C", "C_v1_luot_"),
        ("v2", "v2_luot_"),
    ):
        runs[name] = {
            r["ma_ca"]: majority([r[f"{prefix}{i}"] for i in (1, 2, 3)]) for r in labelled
        }
    for name in ("v3", "v4"):
        runs[name] = {ma: new[ma][name] for ma in truth}
    real = [ma for ma, t in truth.items() if t == "Thật"]
    false = [ma for ma, t in truth.items() if t == "Sai"]
    print(f"35 cảnh báo mã nguồn mở: {len(false)} Sai, {len(real)} Thật")
    print(f"{'cấu hình':<20}{'đúng':>10}{'Sai thu gọn':>14}{'Thật giữ':>11}{'chưa rõ':>10}")
    for name, got in runs.items():
        ok_false = sum(got[m] == "likely_false" for m in false)
        ok_real = sum(got[m] == "likely_true" for m in real)
        unknown = sum(v == "unknown" for v in got.values())
        row(name, ok_false, len(false), ok_real, len(real), unknown)
    row("thu gọn tất cả", len(false), len(false), 0, len(real), 0)
    differ = [m for m in truth if runs["v3"][m] != runs["v4"][m]]
    print(f"v3 và v4 khác nhận định: {len(differ)} ca")


if __name__ == "__main__":
    main()
