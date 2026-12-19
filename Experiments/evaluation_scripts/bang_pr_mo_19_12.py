"""Tính lại các số của đợt mã nguồn mở ngày 19/12/2026 từ dữ liệu trong kho.

Nhận định từng cảnh báo chưa công bố vì hai người gán nhãn chưa nộp phiếu, nên phần nhận định
chỉ đọc lại từ tệp tổng hợp. Mốc không có bot, trích ngữ cảnh, thời gian và chi phí tính từ
từng dòng dữ liệu.
Chạy: python Experiments/evaluation_scripts/bang_pr_mo_19_12.py
"""

import csv
import json
import random
import sys
from collections import Counter
from pathlib import Path
from statistics import median

DATA = Path(__file__).resolve().parents[1] / "raw_results" / "2026-12-19-pr-mo"


def doc(ten: str) -> list[dict]:
    with (DATA / ten).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def bootstrap_theo_pr(dong: list[dict]) -> tuple[int, int, float, float, int]:
    """Số biến mất, tổng số, hai đầu khoảng 95% khi lấy mẫu lại theo PR, số PR."""
    pr: dict[str, list[int]] = {}
    for r in dong:
        pr.setdefault(f"{r['kho']}#{r['pr']}", []).append(int(r["bien_mat"]))
    cum = list(pr.values())
    rnd, bs = random.Random(20261219), []
    for _ in range(10000):
        s = [rnd.choice(cum) for _ in cum]
        bs.append(sum(map(sum, s)) / sum(map(len, s)))
    bs.sort()
    return sum(map(sum, cum)), sum(map(len, cum)), bs[250], bs[9749], len(cum)


def phan_tram(x: float) -> str:
    return f"{100 * x:.1f}%".replace(".", ",")


def main() -> None:
    pr = doc("pr-da-quet.tsv")
    cuoi, dau = doc("canh-bao-commit-cuoi.tsv"), doc("canh-bao-commit-dau.tsv")
    khac: dict[tuple, dict] = {}
    for r in cuoi:
        khac.setdefault((r["kho"], r["dau_van_tay"]), r)
    print("1. Cảnh báo mới trên PR")
    print(f"   PR đã quét: {len(pr)} ở {len({r['kho'] for r in pr})} dự án")
    print(f"   Cảnh báo mới: {len(khac)} khác nhau ({len(cuoi)} nếu tính cả trùng giữa các PR)")
    print(f"   Theo nguồn: {dict(sorted(Counter(r['nguon'] for r in khac.values()).items()))}")
    chay = Counter(r["nguon"] for r in khac.values() if r["loai_tep"] == "mã chạy")
    print(f"   Trong mã chạy: {sum(chay.values())} {dict(sorted(chay.items()))}")

    print("\n2. Mốc không có bot: cảnh báo ở commit đầu không còn ở commit cuối")
    print(f"   PR có ít nhất hai commit: {sum(r['co_quet_commit_dau'] == '1' for r in pr)}")
    for ten, loc in (
        ("Tất cả", lambda r: True),
        ("Mã chạy", lambda r: r["loai_tep"] == "mã chạy"),
        ("Mã chạy, Semgrep", lambda r: r["loai_tep"] == "mã chạy" and r["nguon"] == "semgrep"),
        ("Mã chạy, secret", lambda r: r["loai_tep"] == "mã chạy" and r["nguon"] == "secret"),
    ):
        k, n, a, b, m = bootstrap_theo_pr([r for r in dau if loc(r)])
        khoang = f"{phan_tram(a)}–{phan_tram(b)}"
        print(f"   {ten}: {k}/{n} = {phan_tram(k / n)} (bootstrap theo {m} PR: {khoang})")

    uv = doc("ung-vien-luong-du-lieu.tsv")
    print(f"\n3. Trích ngữ cảnh C trên {len(uv)} cảnh báo có CWE luồng dữ liệu")
    for ten, hau in (("Trước khi sửa chỉ mục", "truoc"), ("Sau khi sửa chỉ mục", "sau")):
        het, them = (sum(int(r[cot + hau]) for r in uv) for cot in ("het_gio_", "them_ngu_canh_"))
        print(f"   {ten}: hết thời gian {het}, thêm được ngữ cảnh {them}")
    mau = Counter(r["cwe"] for r in uv if r["ma_ca"])
    print(f"   Mẫu so sánh B và C: {sum(mau.values())} cảnh báo, {dict(mau.most_common())}")

    print("\n4. Nhận định của B và C qua ba lượt (đọc từ tệp tổng hợp)")
    for ten, t in json.loads((DATA / "tong-hop-nhan-dinh.json").read_text("utf-8")).items():
        n, cheo, giu = t["so_canh_bao"], t["da_so_cheo_B_C"], t["giu_nguyen_ca_ba_luot"]
        print(f"   {ten}: cùng nhận định cả ba lượt B {giu['B']}/{n}, C {giu['C']}/{n}")
        cap = [(*k.split(" | "), v) for k, v in cheo.items()]
        kl = [sum(x[2] for x in cap if x[i] != "unknown") for i in (0, 1)]
        khac_nhau = sum(v for b, c, v in cap if b != c)
        print("      Đa số ba lượt, B | C:")
        print(f"      có kết luận B {kl[0]}/{n}, C {kl[1]}/{n}; B khác C {khac_nhau}/{n}")
        for k, v in cheo.items():
            print(f"      {k}: {v}")

    print("\n5. Thời gian và chi phí mỗi lượt gọi (giá niêm yết do CLI báo)")
    goi = doc("luot-goi.tsv")
    for ten in sorted({r["mau"] for r in goi}):
        for c in "BC":
            g = [r for r in goi if r["mau"] == ten and r["cach"] == c]
            usd, ms = sum(float(r["usd"]) for r in g), sorted(int(r["ms"]) for r in g)
            p95 = ms[int(0.95 * (len(ms) - 1))]
            loi = sum(int(r["loi"]) for r in g)
            print(
                f"   {ten}, {c}: {len(g)} lượt, lỗi {loi}, {usd:.4f} USD ({usd / len(g):.4f}/lượt)"
            )
            print(f"      trung vị {median(ms) / 1000:.1f} giây, p95 {p95 / 1000:.1f} giây")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
