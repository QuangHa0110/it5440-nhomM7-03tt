"""Truy vết nguyên nhân "chưa rõ" và nhận định yếu của B/C từ kết quả đã lưu (không cần nhãn người).

Đầu vào là các tệp `pr-NNN.json` của lượt chạy B/C trên các dự án của công ty Z. Dữ liệu này không
công khai, nên chương trình nhận đường dẫn qua tham số và không chứa đường dẫn hay dữ liệu nào.
Chỉ dùng thư viện chuẩn.

Ví dụ:
    python Experiments/evaluation_scripts/phan_loai_chua_ro.py \
        --bc R=<thư mục bc của đợt 13/12> --bc T=<thư mục bc của đợt 14/12> \
        --exclude T20,T25,T29 --catalog Code/configs/context/java.yml

Phần "mô hình tự khai thiếu gì" phân loại chữ trong trường `missing_context` bằng từ khóa. Đó là
lời của mô hình, không phải sự thật nền, và một ca có thể thuộc nhiều loại.
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

GROUPS = {
    "secret": {"detected-jwt-token", "detected-generic-secret", "detected-private-key",
               "detected-aws-access-key-id-value", "detected-sonarqube-docs-api-key",
               "detected-bcrypt-hash", "detected-telegram-bot-api-key"},
    "mật mã và TLS": {"use-of-md5", "use-of-sha1", "ecb-cipher", "use-of-aes-ecb", "use-of-blowfish",
                      "des-is-deprecated", "cbc-padding-oracle", "no-static-initialization-vector",
                      "bad-hexa-conversion", "insecure-trust-manager", "insecure-hostname-verifier",
                      "bypass-tls-verification", "weak-ssl-context", "ftp-request"},
    "injection, XML, giải tuần tự": {"documentbuilderfactory-disallow-doctype-decl-missing",
                                     "transformerfactory-dtds-not-disabled", "jdbc-sqli", "hibernate-sqli",
                                     "object-deserialization", "unsafe-reflection", "spel-injection",
                                     "tainted-file-path", "dynamic-urllib-use-detected"},
    "cấu hình": {"missing-user-entrypoint", "spring-actuator-fully-enabled", "spring-csrf-disabled",
                 "express-check-csurf-middleware-usage", "permissive-cors", "no-new-privileges",
                 "allow-privilege-escalation-no-securitycontext", "run-as-non-root",
                 "github-actions-mutable-action-tag"},
}  # fmt: skip

LOOKUPS = "nơi gọi / mục đích dùng"
SOURCE = "nguồn dữ liệu đầu vào"
CONFIG = "cấu hình bảo mật / phụ thuộc"
CATS = {
    "giá trị secret bị che": r"gi[aá] tr[ịi] (th[ựu]c|th[aậ]t|c[uủ]a|g[oố]c)|bị che|redacted|placeholder|gi[aá] tr[ịi] (m[aẫ]u|gi[aả]|test)",
    LOOKUPS: r"n[ơo]i g[ọo]i|n[ơo]i s[ửu] d[ụu]ng|caller|m[ụu]c đ[ií]ch s[ửu] d[ụu]ng|d[uù]ng l[aà]m g[iì]|được d[uù]ng|d[uù]ng cho",
    SOURCE: r"ngu[ôo]n g[ốo]c|ngu[ôo]n c[uủ]a|k[ẻe] t[ấa]n c[ôo]ng|đ[ầa]u v[àa]o|tham s[ốo]",
    CONFIG: r"spring security|securityfilterchain|pom\.xml|build\.gradle|management\.server|ingress|api gateway|networkpolicy|profile|application[-_.]|c[ấa]u h[ìi]nh|jaxp|system property|dependency",
    "môi trường / triển khai": r"production|m[ôo]i tr[ườu]ng|tri[ểe]n khai|\buat\b|\bprod\b|\bdev\b|\btest\b",
    "còn hiệu lực / công khai (không thấy trong mã)": r"c[òo]n hi[ệe]u l[ựu]c|h[ếe]t h[ạa]n|xoay v[òo]ng|thu h[ồo]i|c[ôo]ng khai|\bprivate\b|\bpublic\b|quy[ềe]n truy c[ậa]p|l[ịi]ch s[ửu] commit",
    "ràng buộc ngoài (đối tác/giao thức)": r"đ[ốo]i t[áa]c|giao th[ứu]c|b[ắa]t bu[ộo]c d[uù]ng",
}  # fmt: skip
CATS = {name: re.compile(rx, re.I) for name, rx in CATS.items()}
RETRIEVABLE = {LOOKUPS, SOURCE, CONFIG}
LABELS = ("likely_true", "likely_false", "unknown")


def rule_name(rule_id: str) -> str:
    return rule_id.split(".")[-1]


def group_of(rule: str) -> str:
    return next((g for g, names in GROUPS.items() if rule in names), "khác")


def categories(items: list[str]) -> set[str]:
    return {name for text in items for name, rx in CATS.items() if rx.search(text)}


def load(bc_dirs: dict[str, Path], exclude: set[str]) -> dict[tuple[str, str], dict]:
    rows: dict[tuple[str, str], dict] = {}
    for series, root in bc_dirs.items():
        for proj in sorted(os.listdir(root)):
            if not proj.startswith(series) or proj in exclude:
                continue
            for fp in sorted(glob.glob(str(root / proj / "pr-*.json"))):
                if fp.endswith(".meta.json"):
                    continue
                res = json.loads(Path(fp).read_text("utf-8"))["result"]
                for f in res["findings"]:
                    rows.setdefault((proj, f["finding_id"]), {"f": f, "V": {}})
                for v in res["verdicts"]:
                    row = rows.get((proj, v["finding_id"]))
                    if row is not None:
                        row["V"].setdefault(v["variant"], v)
    return rows


def no_dataflow_cwes(catalog: Path | None) -> set[str]:
    if catalog is None:
        return set()
    m = re.search(r"no_dataflow_cwes:\s*\[(.*?)\]", catalog.read_text("utf-8"), re.S)
    return set(re.findall(r"CWE-\d+", m.group(1))) if m else set()


def report(rows: dict, nodf: set[str]) -> None:
    n = len(rows)
    print(f"Cảnh báo: {n}; dự án có cảnh báo: {len({k[0] for k in rows})}")
    for var in ("B", "C"):
        c = Counter(r["V"][var]["label"] for r in rows.values())
        print(f"{var}: " + ", ".join(f"{k}={c[k]}" for k in LABELS))

    print("\n1. Chưa rõ theo nhóm luật (B, C)")
    for g in [*GROUPS, "khác"]:
        part = [r for r in rows.values() if group_of(rule_name(r["f"]["rule_ids"][0])) == g]
        if part:
            ub = sum(r["V"]["B"]["label"] == "unknown" for r in part)
            uc = sum(r["V"]["C"]["label"] == "unknown" for r in part)
            print(f"  {g:32} n={len(part):3d}  B chưa rõ={ub:3d}  C chưa rõ={uc:3d}")

    print("\n2. Luật có nhiều ca chưa rõ nhất (B) và so với C")
    tot, ub, uc = Counter(), Counter(), Counter()
    for r in rows.values():
        k = (r["f"].get("cwe") or "-", rule_name(r["f"]["rule_ids"][0]))
        tot[k] += 1
        ub[k] += r["V"]["B"]["label"] == "unknown"
        uc[k] += r["V"]["C"]["label"] == "unknown"
    for k, _ in sorted(tot.items(), key=lambda kv: -ub[kv[0]])[:14]:
        print(f"  {k[0]:8} {k[1][:50]:50} n={tot[k]:3d} B={ub[k]:3d} C={uc[k]:3d}")

    print("\n3. Mô hình tự khai thiếu gì (ca B chưa rõ; từ khóa trên missing_context)")
    unk = [r for r in rows.values() if r["V"]["B"]["label"] == "unknown"]
    cnt = Counter(c for r in unk for c in categories(r["V"]["B"]["missing_context"]))
    for name, k in cnt.most_common():
        print(f"  {k:4d}/{len(unk)}  {name}")
    got = sum(bool(categories(r["V"]["B"]["missing_context"]) & RETRIEVABLE) for r in unk)
    print(f"  Có ít nhất một mục lấy được từ repo (nơi gọi, nguồn, cấu hình): {got}/{len(unk)}")

    print("\n4. Nhận định likely_true của B vẫn khai thiếu ngữ cảnh lấy được từ repo")
    true_b = [r for r in rows.values() if r["V"]["B"]["label"] == "likely_true"]
    weak = Counter()
    seen = Counter()
    for r in true_b:
        rule = rule_name(r["f"]["rule_ids"][0])
        seen[rule] += 1
        weak[rule] += bool(categories(r["V"]["B"]["missing_context"]) & RETRIEVABLE)
    print(f"  {sum(weak.values())}/{len(true_b)} nhận định likely_true; theo luật:")
    for rule, k in sorted(seen.items(), key=lambda kv: -weak[kv[0]])[:8]:
        print(f"    {rule[:48]:48} {weak[rule]:3d}/{k:3d}")

    print("\n5. B (hàng) x C (cột)")
    cross = Counter((r["V"]["B"]["label"], r["V"]["C"]["label"]) for r in rows.values())
    for b in LABELS:
        print(f"  {b:13}" + "  ".join(f"{c}={cross[(b, c)]:3d}" for c in LABELS))

    if nodf:
        part = [r for r in rows.values() if r["f"].get("cwe") in nodf]
        print(f"\n6. Cảnh báo thuộc CWE 'không áp dụng luồng dữ liệu' (C chỉ gửi hàm chứa dòng báo): {len(part)}/{n}")
        for var in ("B", "C"):
            u = sum(r["V"][var]["label"] == "unknown" for r in part)
            print(f"  {var} chưa rõ: {u}/{len(part)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--bc", action="append", required=True, metavar="TIỀN_TỐ=THƯ_MỤC")
    ap.add_argument("--exclude", default="", help="mã dự án bỏ, cách nhau bằng dấu phẩy")
    ap.add_argument("--catalog", type=Path, help="Code/configs/context/java.yml, để lấy no_dataflow_cwes")
    args = ap.parse_args()
    dirs = {p: Path(d) for p, d in (a.split("=", 1) for a in args.bc)}
    sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[union-attr]
    report(load(dirs, {x for x in args.exclude.split(",") if x}), no_dataflow_cwes(args.catalog))


if __name__ == "__main__":
    main()
