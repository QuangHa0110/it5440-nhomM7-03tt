"""Che chuỗi giống khóa mà bộ che secret bỏ sót (bộ lọc v4)."""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from pr_triage.context.opaque_mask import OpaqueMask
from pr_triage.core.models import ContextBundle, ContextSlice, Finding, Variant
from pr_triage.core.secrets import MASK, mask, mask_opaque
from tests.factories import make_bundle, make_finding

KEYLIKE = "A1b2C3d4E5f6G7h8I9j0K1l2M3"  # 26 ký tự, lẫn chữ và số, entropy cao


def test_quoted_high_entropy_string_is_masked() -> None:
    out, n = mask_opaque(f'String ref = "{KEYLIKE}";')
    assert n == 1 and KEYLIKE not in out and MASK in out


def test_unquoted_value_after_equals_or_colon_is_masked() -> None:
    for text in (f"app.ref={KEYLIKE}", f"ref: {KEYLIKE}"):
        out, n = mask_opaque(text)
        assert n == 1 and KEYLIKE not in out, text


def test_only_the_value_side_of_an_assignment_is_masked() -> None:
    out, n = mask_opaque(f"LABEL_{KEYLIKE[:6]}_NAME={KEYLIKE}")
    assert n == 1 and out.endswith(MASK) and out.startswith("LABEL_")


def test_trailing_base64_padding_is_kept() -> None:
    out, n = mask_opaque(f'"{KEYLIKE}=="')
    assert n == 1 and out == f'"{MASK}=="'


def test_a_long_identifier_in_code_is_kept() -> None:
    code = "OAuth2AuthorizedClientManager manager = new OAuth2AuthorizedClientManager(repo);"
    assert mask_opaque(code) == (code, 0)


def test_a_constant_like_name_is_masked_inside_quotes_but_kept_as_code() -> None:
    name = "K9_QWER_TYUIOPAS_DF_GHJKL"  # hình dạng của chuỗi bị lớp chặn của cầu nối bắt
    quoted, n_quoted = mask_opaque(f'check("{name}");')
    assert n_quoted == 1 and name not in quoted
    code = f"use({name});"
    assert mask_opaque(code) == (code, 0)


def test_ordinary_text_numbers_paths_and_standard_names_are_kept() -> None:
    kept = [
        'String s = "this is an ordinary sentence of text";',
        'String path = "/usr/local/share/app/config/settings";',
        'Cipher.getInstance("AES/CBC/PKCS5Padding");',
        'SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256");',
        'Cipher.getInstance("PBEWithHmacSHA512AndAES_256");',
        "long big = 12345678901234567890L;",
        'String h = "aaaaaaaaaaaaaaaaaaaaaaaa1";',
    ]
    for text in kept:
        assert mask_opaque(text) == (text, 0), text


def test_text_without_candidates_is_returned_unchanged() -> None:
    text = "line one\nline two\n"
    assert mask_opaque(text) == (text, 0)


def test_it_masks_what_mask_misses_and_leaves_what_mask_already_masked() -> None:
    text = f'String id = "{KEYLIKE}"; String password = "hunter2hunter2";'
    first, n1 = mask(text)
    second, n2 = mask_opaque(first)
    assert n1 == 1 and n2 == 1 and "hunter2" not in second and KEYLIKE not in second


class _Inner:
    variant = Variant.B

    def __init__(self, text: str) -> None:
        self.text = text

    def extract(self, finding: Finding, checkout: Path) -> ContextBundle:
        b = make_bundle(finding)
        return replace(b, slices=(ContextSlice("A.java", 1, 1, "alert-site", self.text),))


def test_wrapper_masks_slices_and_changes_the_hash(tmp_path: Path) -> None:
    f = make_finding()
    plain = _Inner('String id = "ordinary text value";').extract(f, tmp_path)
    got = OpaqueMask(_Inner('String id = "ordinary text value";')).extract(f, tmp_path)
    assert got is plain or got.bundle_hash == plain.bundle_hash  # không đổi thì giữ mã băm

    leaky = _Inner(f'String id = "{KEYLIKE}";')
    before = leaky.extract(f, tmp_path)
    after = OpaqueMask(leaky).extract(f, tmp_path)
    assert KEYLIKE not in after.slices[0].text and MASK in after.slices[0].text
    assert after.bundle_hash != before.bundle_hash and after.variant is Variant.B
