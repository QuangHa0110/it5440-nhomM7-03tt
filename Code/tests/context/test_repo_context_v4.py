"""RepoContext với reachability (bộ lọc v4).

Dữ kiện "không ai chạy được" và ngoại lệ cho thông tin xác thực.
"""

from __future__ import annotations

from pathlib import Path

from pr_triage.context import RepoContext, SecretFacts, SnippetProvider
from tests.context.repo_fixtures import finding_at, line_of, write

UTIL = (
    "package app;\npublic class CryptoUtil {\n"
    "    public static String enc(String s) {\n"
    '        return javax.crypto.Cipher.getInstance("DES").toString() + s;\n'
    "    }\n}\n"
)
KEYS = (
    "package app;\nclass Keys {\n"
    '    private String key() {\n        return "abcdef1234567890abcdef";\n    }\n}\n'
)


def provider(reachability: bool) -> RepoContext:
    inner = SecretFacts(SnippetProvider(), version="v3")
    return RepoContext(inner, reachability=reachability)


def unreachable(facts: tuple[str, ...]) -> bool:
    return any("is unreachable from the repository" in x for x in facts)


def test_v4_adds_the_unreachable_fact_for_a_crypto_alert(tmp_path: Path) -> None:
    write(tmp_path, "src/CryptoUtil.java", UTIL)
    f = finding_at("src/CryptoUtil.java", line_of(UTIL, "getInstance"))
    assert unreachable(provider(True).extract(f, tmp_path).facts)


def test_v3_mode_does_not_add_it(tmp_path: Path) -> None:
    write(tmp_path, "src/CryptoUtil.java", UTIL)
    f = finding_at("src/CryptoUtil.java", line_of(UTIL, "getInstance"))
    assert not unreachable(provider(False).extract(f, tmp_path).facts)


def test_hardcoded_credentials_never_get_the_unreachable_fact(tmp_path: Path) -> None:
    write(tmp_path, "src/Keys.java", KEYS)
    for cwe in ("CWE-798", "CWE-321"):
        f = finding_at("src/Keys.java", line_of(KEYS, "abcdef"), cwe=cwe, rule="generic-secret")
        facts = provider(True).extract(f, tmp_path).facts
        assert not unreachable(facts), cwe
        assert not any("is not named anywhere else" in x for x in facts), cwe


def test_v3_and_v4_bundles_are_the_same_for_a_credential(tmp_path: Path) -> None:
    write(tmp_path, "src/Keys.java", KEYS)
    f = finding_at("src/Keys.java", line_of(KEYS, "abcdef"), cwe="CWE-798", rule="generic-secret")
    v4, v3 = provider(True).extract(f, tmp_path), provider(False).extract(f, tmp_path)
    assert (v4.facts, v4.bundle_hash, v4.slices) == (v3.facts, v3.bundle_hash, v3.slices)
