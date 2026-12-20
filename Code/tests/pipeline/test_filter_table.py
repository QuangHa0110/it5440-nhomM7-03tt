"""Bảng so sánh các cấu hình bộ lọc với nhãn người (v1, v2, v3)."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

import pytest

from pr_triage.core.models import Finding, ShownAs, TriageResult, Variant, Verdict, VerdictLabel
from pr_triage.pipeline import result_io
from pr_triage.pipeline.filter_table import (
    COLLAPSED,
    KEPT,
    UNKNOWN,
    Case,
    build_cases,
    counts,
    load_labels,
    load_run,
    main,
    majority,
    shown_label,
)
from pr_triage.pipeline.policy import DisplayPolicy
from tests.factories import make_finding, make_run, make_verdict

T, F, U, X = (
    VerdictLabel.LIKELY_TRUE,
    VerdictLabel.LIKELY_FALSE,
    VerdictLabel.UNKNOWN,
    VerdictLabel.INVALID,
)


def verdict(f: Finding, variant: Variant, label: VerdictLabel, error: str | None = None) -> Verdict:
    return replace(make_verdict(f, variant), label=label, error=error)


def pair(f: Finding, b: VerdictLabel, c: VerdictLabel) -> dict[Variant, Verdict]:
    return {Variant.B: verdict(f, Variant.B, b), Variant.C: verdict(f, Variant.C, c)}


def test_shown_label_takes_the_fallback_only_when_the_main_variant_is_unknown() -> None:
    f = make_finding()
    assert shown_label(pair(f, T, F), Variant.B, Variant.C) == KEPT
    assert shown_label(pair(f, U, F), Variant.B, Variant.C) == COLLAPSED
    assert shown_label(pair(f, U, U), Variant.B, Variant.C) == UNKNOWN
    assert shown_label(pair(f, U, F), Variant.B, None) == UNKNOWN
    assert shown_label({}, Variant.B, Variant.C) == UNKNOWN


def test_a_model_error_is_not_a_conclusion() -> None:
    f = make_finding()
    failed = {Variant.B: verdict(f, Variant.B, F, error="timeout")}
    assert shown_label(failed, Variant.B, None) == UNKNOWN


@pytest.mark.parametrize("fallback", [None, Variant.C])
def test_collapsing_matches_the_product_display_policy(fallback: Variant | None) -> None:
    """Bảng đếm đúng những cảnh báo mà bot thật sự thu gọn."""
    f = make_finding()
    for b in (T, F, U, X):
        for c in (T, F, U, X):
            by_variant = pair(f, b, c)
            alert = DisplayPolicy(Variant.B, fallback=fallback).decide(
                "r", [f], list(by_variant.values())
            )[0]
            collapsed = alert.shown_as is ShownAs.COLLAPSED
            assert collapsed == (shown_label(by_variant, Variant.B, fallback) == COLLAPSED)


def test_majority_needs_more_than_half_of_the_runs() -> None:
    assert majority([KEPT, KEPT, COLLAPSED]) == KEPT
    assert majority([KEPT, COLLAPSED, UNKNOWN]) == UNKNOWN
    assert majority([KEPT, COLLAPSED]) == UNKNOWN
    assert majority([COLLAPSED]) == COLLAPSED


def case(real: bool, label: str, stable: bool = True) -> Case:
    return Case("P", real, "secret", label, stable)


def test_counts_do_not_treat_unknown_as_correct() -> None:
    cases = [
        case(True, KEPT),
        case(True, UNKNOWN),
        case(True, COLLAPSED),
        case(False, COLLAPSED),
        case(False, KEPT),
        case(False, UNKNOWN, stable=False),
    ]
    got = counts(cases)
    assert got["ket_luan_dung"] == 2  # thật được giữ, sai bị thu gọn
    assert got["ket_luan_sai"] == 2  # thật bị thu gọn, sai được giữ
    assert got["chua_ro"] == 2
    assert got["canh_bao_sai_bi_thu_gon"] == 1 and got["canh_bao_that_bi_thu_gon_nham"] == 1
    assert got["giu_nguyen_nhan_dinh_cac_luot"] == 5
    # chỉ số phụ: ca thật "chưa rõ" vẫn hiển thị nên không bị mất
    assert got["hien_thi_dung_neu_chua_ro_van_hien_thi"] == 3


def _write_run(
    root: Path, project: str, findings: list[Finding], verdicts: list[Verdict], name: str = "pr-001"
) -> None:
    result = TriageResult(run=make_run(), findings=tuple(findings), verdicts=tuple(verdicts))
    result_io.write(result, root / project / f"{name}.json")
    (root / project / f"{name}.meta.json").write_text("{}", "utf-8")  # tệp phụ phải bị bỏ qua


def _setup(tmp: Path) -> tuple[Path, list[Finding]]:
    f1, f2, f3, f4 = (make_finding(path=f"src/A{i}.java", ordinal=i) for i in range(4))
    rows = [
        ("P1", f1.finding_id, "Thật"),
        ("P1", f2.finding_id, "Sai"),
        ("P2", f3.finding_id, "Sai"),
        ("P2", f4.finding_id, "Không xác định"),
    ]
    labels = tmp / "nhan.tsv"
    labels.write_text(
        "project\tfinding_id\tnhan_cuoi\n" + "\n".join("\t".join(r) for r in rows), "utf-8"
    )
    return labels, [f1, f2, f3, f4]


def _run_a(root: Path, fs: list[Finding]) -> None:
    f1, f2, f3, f4 = fs
    _write_run(
        root,
        "P1",
        [f1, f2],
        [*pair(f1, T, T).values(), *pair(f2, U, F).values()],
    )
    _write_run(root, "P2", [f3, f4], [*pair(f3, U, U).values(), *pair(f4, T, T).values()])


def test_labels_skip_cases_that_are_not_true_or_false(tmp_path: Path) -> None:
    labels, fs = _setup(tmp_path)
    got, skipped = load_labels(labels)
    assert skipped == 1 and len(got) == 3
    assert got[("P1", fs[0].finding_id)] is True and got[("P1", fs[1].finding_id)] is False


def test_duplicate_labelled_alert_is_rejected(tmp_path: Path) -> None:
    f = make_finding()
    path = tmp_path / "nhan.tsv"
    row = f"P1\t{f.finding_id}\tThật\n"
    path.write_text("project\tfinding_id\tnhan_cuoi\n" + row * 2, "utf-8")
    with pytest.raises(ValueError, match="trùng"):
        load_labels(path)


def test_end_to_end_table_with_fallback(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    labels, fs = _setup(tmp_path)
    _run_a(tmp_path / "a", fs)
    code = main(
        [
            "--labels",
            str(labels),
            "--run",
            f"v2={tmp_path / 'a'}",
            "--fallback",
            "C",
            "--rounds",
            "20",
        ]
    )
    out = capsys.readouterr().out
    assert code == 0
    lines = {ln.split("\t")[0]: ln.split("\t")[1:] for ln in out.splitlines() if "\t" in ln}
    assert lines["ket_luan_dung"] == ["3", "2"]  # f1 giữ đúng, f2 thu gọn đúng (nhờ C), f3 chưa rõ
    assert lines["chua_ro"] == ["3", "1"]
    assert lines["canh_bao_sai_bi_thu_gon"] == ["2", "1"]
    assert "Ca người gán không phải Thật hoặc Sai, bị bỏ: 1" in out
    assert "v2: 2/3 = 66.7%" in out and "chưa đạt" in out


def test_without_fallback_the_unknown_stays_unknown(tmp_path: Path) -> None:
    labels, fs = _setup(tmp_path)
    _run_a(tmp_path / "a", fs)
    data = load_run([tmp_path / "a"], Variant.B, None)
    labelled, _ = load_labels(labels)
    got = counts(build_cases(labelled, data))
    assert got["ket_luan_dung"] == 1 and got["chua_ro"] == 2


def test_repeated_runs_use_the_majority_and_report_stability(tmp_path: Path) -> None:
    labels, fs = _setup(tmp_path)
    f1, f2, f3, _ = fs
    for i, b in enumerate((T, T, F)):  # f1: hai lượt giữ, một lượt thu gọn
        root = tmp_path / f"r{i}"
        _write_run(root, "P1", [f1, f2], [verdict(f1, Variant.B, b), verdict(f2, Variant.B, F)])
        _write_run(root, "P2", [f3], [verdict(f3, Variant.B, F)])
    dirs = [tmp_path / f"r{i}" for i in range(3)]
    labelled, _ = load_labels(labels)
    got = counts(build_cases(labelled, load_run(dirs, Variant.B, None)))
    assert got["ket_luan_dung"] == 3 and got["giu_nguyen_nhan_dinh_cac_luot"] == 2


def test_alert_missing_from_a_run_counts_as_unknown_and_is_reported(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    labels, fs = _setup(tmp_path)
    f1, f2, *_ = fs
    _write_run(
        tmp_path / "a", "P1", [f1, f2], [verdict(f1, Variant.B, T), verdict(f2, Variant.B, F)]
    )
    assert main(["--labels", str(labels), "--run", f"v1={tmp_path / 'a'}", "--rounds", "5"]) == 0
    err = capsys.readouterr().err
    assert "thiếu 1/3" in err


def test_run_argument_needs_a_name_and_a_directory() -> None:
    with pytest.raises(SystemExit):
        main(["--labels", "x.tsv", "--run", "chi-ten"])
