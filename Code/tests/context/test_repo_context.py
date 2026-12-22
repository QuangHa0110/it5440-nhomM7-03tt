"""RepoContext: cách B kèm nơi gọi, nơi dùng và dữ kiện cấu hình (bộ lọc v3)."""

from __future__ import annotations

from pathlib import Path

import pytest

from pr_triage.context import RepoContext, SecretFacts, SnippetProvider
from pr_triage.core.errors import ContextError
from pr_triage.core.models import Variant
from tests.context.repo_fixtures import finding_at, line_of, write

HASHER = """package app;
public class Hasher {
    String md5(String s) {
        return java.security.MessageDigest.getInstance("MD5").toString();
    }
}
"""
LOGIN = """package app;
public class Login {
    boolean check(Hasher h, String password) {
        String d = h.md5(password);
        return d.length() > 0;
    }
}
"""


def provider(**kw: object) -> RepoContext:
    return RepoContext(SecretFacts(SnippetProvider(), version="v3"), **kw)  # type: ignore[arg-type]


def test_java_alert_gets_caller_slice_and_facts(tmp_path: Path) -> None:
    write(tmp_path, "src/Hasher.java", HASHER)
    write(tmp_path, "src/Login.java", LOGIN)
    f = finding_at("src/Hasher.java", line_of(HASHER, "getInstance"))
    plain = SnippetProvider().extract(f, tmp_path)
    b = provider().extract(f, tmp_path)
    assert b.variant is Variant.B and b.bundle_hash != plain.bundle_hash
    assert [s.role for s in b.slices] == ["alert-site", "caller"]
    assert any("1 call site in 1 files" in x for x in b.facts)


def test_provider_exposes_the_inner_variant() -> None:
    assert provider().variant is Variant.B


def test_inner_secret_facts_are_kept(tmp_path: Path) -> None:
    write(
        tmp_path,
        "src/Keys.java",
        'class Keys {\n    static final String API_KEY = "abcdef123456";\n}\n',
    )
    f = finding_at("src/Keys.java", 2, cwe="CWE-798", rule="generic-secret")
    facts = provider().extract(f, tmp_path).facts
    assert any(x.startswith("file role") for x in facts)
    assert any("usages of API_KEY" in x for x in facts)


def test_config_alert_gets_profile_and_other_definitions(tmp_path: Path) -> None:
    res = "src/main/resources/"
    write(tmp_path, res + "application.yml", "spring:\n  datasource:\n    password: dev12345\n")
    write(
        tmp_path,
        res + "application-prod.yml",
        "spring:\n  datasource:\n    password: ${DB_PASSWORD}\n",
    )
    f = finding_at(res + "application.yml", 3, cwe="CWE-798", rule="generic-secret")
    facts = " | ".join(provider().extract(f, tmp_path).facts)
    assert "config profile: default" in facts and "environment reference" in facts


def test_actuator_alert_gets_spring_security_facts(tmp_path: Path) -> None:
    write(tmp_path, "pom.xml", "<project></project>")
    write(
        tmp_path,
        "src/main/resources/application.yml",
        "management:\n  endpoints:\n    web:\n      exposure:\n        include: '*'\n",
    )
    f = finding_at(
        "src/main/resources/application.yml", 5, cwe="CWE-200", rule="spring-actuator-fully-enabled"
    )
    assert "spring-security dependency" in " | ".join(provider().extract(f, tmp_path).facts)


def test_alert_without_anything_to_add_keeps_the_inner_bundle(tmp_path: Path) -> None:
    write(tmp_path, "notes.txt", "hello\n")
    f = finding_at("notes.txt", 1)
    assert (
        provider().extract(f, tmp_path).bundle_hash
        == SnippetProvider().extract(f, tmp_path).bundle_hash
    )


def test_extra_text_is_capped_and_masked(tmp_path: Path) -> None:
    write(tmp_path, "src/Hasher.java", HASHER)
    for i in range(6):
        write(
            tmp_path,
            f"src/C{i}.java",
            f"class C{i} {{ void m(Hasher h) {{\n"
            '  String password = "hunter2hunter2"; h.md5(password); }} }}\n',
        )
    f = finding_at("src/Hasher.java", line_of(HASHER, "getInstance"))
    b = provider(max_sites=2, max_chars=10_000).extract(f, tmp_path)
    extra = [s for s in b.slices if s.role == "caller"]
    assert len(extra) == 2 and all("hunter2hunter2" not in s.text for s in extra)
    tiny = provider(max_chars=40).extract(f, tmp_path)
    assert [s.role for s in tiny.slices] == ["alert-site"]
    assert any("call sites" in x for x in tiny.facts)  # dữ kiện vẫn giữ khi đoạn mã bị cắt


def test_inner_errors_propagate(tmp_path: Path) -> None:
    with pytest.raises(ContextError):
        provider().extract(finding_at("missing.java", 1), tmp_path)


@pytest.mark.parametrize("target", ["find_usage", "config_facts"])
def test_failure_of_the_extra_probes_falls_back_to_the_plain_bundle(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, target: str
) -> None:
    """Ngữ cảnh thêm chỉ bổ sung; lỗi bất ngờ ở đó không được làm hỏng cả lượt chạy."""
    write(tmp_path, "src/Hasher.java", HASHER)
    write(tmp_path, "conf/app.properties", "db.password=dev12345\n")

    def boom(*args: object, **kw: object) -> None:
        raise RecursionError("cây cú pháp quá sâu")

    monkeypatch.setattr(f"pr_triage.context.repo_context.{target}", boom)
    path, line = (
        ("src/Hasher.java", line_of(HASHER, "getInstance"))
        if target == "find_usage"
        else ("conf/app.properties", 1)
    )
    f = finding_at(path, line)
    plain = SecretFacts(SnippetProvider(), version="v3").extract(f, tmp_path)
    b = provider().extract(f, tmp_path)
    assert (
        b.slices == plain.slices and b.facts == plain.facts and b.bundle_hash == plain.bundle_hash
    )
    assert any("RecursionError" in m for m in b.missing)


def test_same_input_gives_same_hash(tmp_path: Path) -> None:
    write(tmp_path, "src/Hasher.java", HASHER)
    write(tmp_path, "src/Login.java", LOGIN)
    f = finding_at("src/Hasher.java", line_of(HASHER, "getInstance"))
    assert (
        provider().extract(f, tmp_path).bundle_hash == provider().extract(f, tmp_path).bundle_hash
    )
