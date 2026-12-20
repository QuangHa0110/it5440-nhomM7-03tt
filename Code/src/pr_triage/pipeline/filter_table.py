"""Bảng so sánh các cấu hình bộ lọc (v1, v2, v3...) với nhãn người trên cùng một tập cảnh báo.

Cách tính giống bảng v1 và v2 ở `Experiments/raw_results/2026-12-20-v1-v2`:

- Nhận định hiển thị của một cảnh báo theo `DisplayPolicy`: cách chính (`--display`), và cách
  dự phòng (`--fallback`) khi cách chính "chưa rõ" còn cách dự phòng có kết luận.
- Kết luận đúng: giữ cảnh báo thật (likely_true) hoặc thu gọn cảnh báo sai (likely_false).
  "Chưa rõ", lỗi gọi mô hình và đầu ra không hợp lệ không được tính là đúng. Kết luận sai là kết
  luận ngược nhãn.
- Một cấu hình có thể gồm nhiều lượt chạy: nhận định của cảnh báo là nhãn chiếm quá nửa số lượt,
  không có thì "chưa rõ".

Đầu vào:
  --labels  TSV có cột project, finding_id, nhan_cuoi (Thật hoặc Sai); ca khác bị bỏ, đếm riêng
  --run     TEN=THUMUC[,THUMUC...]; mỗi THUMUC chứa <project>/pr-NNN.json do `pr-triage` ghi

Chạy: python -m pr_triage.pipeline.filter_table --labels nhan.tsv --run v1=out/v1 \
        --run v3=out/v3a,out/v3b,out/v3c --fallback C --target 0.75
Đầu ra chỉ là số tổng hợp. Số liệu của Z vẫn phải được Z duyệt trước khi đưa vào báo cáo.
"""

from __future__ import annotations

import argparse
import csv
import sys
import unicodedata
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

from pr_triage.core.models import Variant, Verdict, VerdictLabel
from pr_triage.evaluation.metrics import bootstrap_by_group, wilson
from pr_triage.pipeline import result_io
from pr_triage.pipeline.policy import conclusive, unresolved

KEPT, COLLAPSED, UNKNOWN = "giữ", "thu gọn", "chưa rõ"
_FAMILY = {
    **dict.fromkeys(("CWE-798", "CWE-321", "CWE-259"), "secret"),
    **dict.fromkeys(
        ("CWE-327", "CWE-328", "CWE-326", "CWE-295", "CWE-297", "CWE-319", "CWE-780"), "mật mã, TLS"
    ),
    **dict.fromkeys(
        ("CWE-611", "CWE-89", "CWE-502", "CWE-470", "CWE-78", "CWE-22", "CWE-79"), "XML, injection"
    ),
}
Key = tuple[str, str]  # (project, finding_id)


def family_of(cwe: str | None) -> str:
    return _FAMILY.get(cwe or "", "cấu hình, khác")


def shown_label(
    by_variant: Mapping[Variant, Verdict], display: Variant, fallback: Variant | None
) -> str:
    """Nhận định người đọc thấy: giữ, thu gọn hay chưa rõ (cùng luật với `DisplayPolicy.decide`)."""
    v = by_variant.get(display)
    alt = by_variant.get(fallback) if fallback is not None else None
    if v is not None and alt is not None and unresolved(v) and conclusive(alt):
        v = alt
    if v is None or not conclusive(v):
        return UNKNOWN
    return KEPT if v.label is VerdictLabel.LIKELY_TRUE else COLLAPSED


def majority(labels: Sequence[str]) -> str:
    """Nhãn chiếm quá nửa số lượt; không có thì chưa rõ."""
    top, k = Counter(labels).most_common(1)[0]
    return top if 2 * k > len(labels) else UNKNOWN


@dataclass(frozen=True)
class Run:
    labels: dict[Key, list[str]]  # nhận định từng lượt của mỗi cảnh báo
    cwe: dict[Key, str | None]


def load_run(dirs: Sequence[Path], display: Variant, fallback: Variant | None) -> Run:
    labels: dict[Key, list[str]] = {}
    cwe: dict[Key, str | None] = {}
    for d in dirs:
        seen: set[Key] = set()
        for path in sorted(d.glob("*/pr-*.json")):
            if path.name.endswith(".meta.json"):
                continue
            res = result_io.read(path)
            by_finding: dict[str, dict[Variant, Verdict]] = {}
            for v in res.verdicts:
                by_finding.setdefault(v.finding_id, {})[v.variant] = v
            for f in res.findings:
                key = (path.parent.name, f.finding_id)
                if key in seen:
                    continue  # cảnh báo thuộc hai PR: lấy lần đầu, như bc_run
                seen.add(key)
                labels.setdefault(key, []).append(
                    shown_label(by_finding.get(f.finding_id, {}), display, fallback)
                )
                cwe.setdefault(key, f.cwe)
    return Run(labels, cwe)


def _norm(s: str) -> str:
    return unicodedata.normalize("NFC", s).strip().lower()


def load_labels(path: Path) -> tuple[dict[Key, bool], int]:
    """(nhãn người: True là thật, số ca bỏ qua vì không phải Thật hoặc Sai)."""
    out: dict[Key, bool] = {}
    skipped = 0
    with path.open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f, delimiter="\t"):
            human = _norm(r["nhan_cuoi"])
            if human not in ("thật", "sai"):
                skipped += 1
                continue
            key = (r["project"], r["finding_id"])
            if key in out:
                raise ValueError(f"cảnh báo trùng trong file nhãn: {key[0]}")
            out[key] = human == "thật"
    return out, skipped


@dataclass(frozen=True)
class Case:
    project: str
    real: bool
    family: str
    label: str  # nhận định đa số của các lượt
    stable: bool  # mọi lượt cùng một nhận định


def build_cases(labels: Mapping[Key, bool], run: Run) -> list[Case]:
    cases: list[Case] = []
    for key, real in sorted(labels.items()):
        seen = run.labels.get(key) or [UNKNOWN]  # cảnh báo vắng trong lượt chạy tính là chưa rõ
        cases.append(
            Case(key[0], real, family_of(run.cwe.get(key)), majority(seen), len(set(seen)) == 1)
        )
    return cases


def _correct(c: Case) -> bool:
    return c.label == (KEPT if c.real else COLLAPSED)


def _wrong(c: Case) -> bool:
    return c.label == (COLLAPSED if c.real else KEPT)


def counts(cases: Sequence[Case]) -> dict[str, int]:
    real = [c for c in cases if c.real]
    false = [c for c in cases if not c.real]
    return {
        "chua_ro": sum(c.label == UNKNOWN for c in cases),
        "ket_luan_dung": sum(map(_correct, cases)),
        "ket_luan_sai": sum(map(_wrong, cases)),
        "canh_bao_sai_bi_thu_gon": sum(c.label == COLLAPSED for c in false),
        "canh_bao_that_bi_thu_gon_nham": sum(c.label == COLLAPSED for c in real),
        "giu_nguyen_nhan_dinh_cac_luot": sum(c.stable for c in cases),
        # Chỉ số phụ: "chưa rõ" vẫn hiển thị nên không làm mất lỗi thật. KHÔNG phải chỉ số mục tiêu.
        "hien_thi_dung_neu_chua_ro_van_hien_thi": sum(c.label == COLLAPSED for c in false)
        + sum(c.label != COLLAPSED for c in real),
    }


def _rate(cases: Sequence[Case]) -> float | None:
    return sum(map(_correct, cases)) / len(cases) if cases else None


def render(runs: Mapping[str, Sequence[Case]], skipped: int, target: float, rounds: int) -> str:
    names = list(runs)
    first = runs[names[0]]
    n, n_false = len(first), sum(not c.real for c in first)
    sizes = {
        "chua_ro": n,
        "ket_luan_dung": n,
        "ket_luan_sai": n,
        "canh_bao_sai_bi_thu_gon": n_false,
        "canh_bao_that_bi_thu_gon_nham": n - n_false,
        "giu_nguyen_nhan_dinh_cac_luot": n,
        "hien_thi_dung_neu_chua_ro_van_hien_thi": n,
    }
    table = {name: counts(cases) for name, cases in runs.items()}
    out = ["chi_so\tmau_so\t" + "\t".join(names)]
    for metric, size in sizes.items():
        out.append(f"{metric}\t{size}\t" + "\t".join(str(table[nm][metric]) for nm in names))
    out.append(f"\nCa người gán không phải Thật hoặc Sai, bị bỏ: {skipped}")
    out.append(f"Tỉ lệ kết luận đúng (chưa rõ không tính là đúng); mục tiêu {target:.0%}:")
    for name, cases in runs.items():
        k = sum(map(_correct, cases))
        w = wilson(k, len(cases))
        boot = bootstrap_by_group(cases, lambda c: c.project, _rate, rounds=rounds)
        ci = f", bootstrap theo project {boot[0]:.1%} đến {boot[1]:.1%}" if boot else ""
        verdict = "đạt" if k / len(cases) >= target else "chưa đạt"
        out.append(
            f"  {name}: {k}/{len(cases)} = {k / len(cases):.1%} (Wilson {w.low:.1%} đến "
            f"{w.high:.1%}{ci}); {verdict} theo ước tính điểm"
        )
    out.append("\nTheo họ cảnh báo (kết luận đúng/số ca):")
    for fam in sorted({c.family for c in first}):
        cells = []
        for name, cases in runs.items():
            sub = [c for c in cases if c.family == fam]
            cells.append(f"{name} {sum(map(_correct, sub))}/{len(sub)}")
        out.append(f"  {fam}: " + "; ".join(cells))
    return "\n".join(out)


def _parse_run(spec: str) -> tuple[str, list[Path]]:
    name, _, dirs = spec.partition("=")
    if not name or not dirs:
        raise argparse.ArgumentTypeError(f"--run cần dạng TEN=THUMUC[,THUMUC...]: {spec!r}")
    return name, [Path(d) for d in dirs.split(",")]


def main(argv: Sequence[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--labels", type=Path, required=True)
    ap.add_argument("--run", type=_parse_run, action="append", required=True)
    ap.add_argument("--display", choices=["A", "B", "C"], default="B")
    ap.add_argument("--fallback", choices=["B", "C", "none"], default="none")
    ap.add_argument("--target", type=float, default=0.75)
    ap.add_argument("--rounds", type=int, default=1000)
    a = ap.parse_args(argv)
    labels, skipped = load_labels(a.labels)
    if not labels:
        print("file nhãn không có ca Thật hoặc Sai", file=sys.stderr)
        return 2
    fallback = None if a.fallback == "none" else Variant(a.fallback)
    runs: dict[str, list[Case]] = {}
    for name, dirs in a.run:
        data = load_run(dirs, Variant(a.display), fallback)
        absent = sum(1 for k in labels if k not in data.labels)
        if absent:
            print(
                f"cảnh báo: {name} thiếu {absent}/{len(labels)} cảnh báo có nhãn", file=sys.stderr
            )
        runs[name] = build_cases(labels, data)
    print(render(runs, skipped, a.target, a.rounds))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
