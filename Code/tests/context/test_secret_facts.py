from pathlib import Path

import pytest

from pr_triage.context import SecretFacts, SnippetProvider
from pr_triage.context.secret_facts import file_role
from pr_triage.core.models import Finding
from tests.factories import make_finding


def finding(path: str, line: int = 1, cwe: str = "CWE-798") -> Finding:
    from dataclasses import replace

    return replace(make_finding("secret.x", path, "x", None, line=line), cwe=cwe)


def facts(root: Path, path: str, text: str) -> str:
    p = root / path
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, "utf-8")
    return " | ".join(SecretFacts(SnippetProvider()).extract(finding(path), root).facts)


@pytest.mark.parametrize(
    "line",
    [
        "this.apiKey = userSuppliedKey;",
        "String password = authentication.getPassword();",
        "const token = readToken(request);",
    ],
)
def test_code_expression_is_not_a_literal(tmp_path: Path, line: str) -> None:
    got = facts(tmp_path, "src/main/java/A.java", line)
    assert "not a string literal" in got and "literal value" not in got


def test_unquoted_value_in_config_is_a_literal(tmp_path: Path) -> None:
    got = facts(tmp_path, "conf/application.properties", "db.password=nacosnacos")
    assert "literal value" in got and "randomness low" in got


@pytest.mark.parametrize(
    ("path", "line", "expected"),
    [
        ("src/A.java", 'String password = "changeme123";', "placeholder"),
        ("src/A.java", 'String API_KEY = "MY_SERVICE_API_KEY";', "name of an environment variable"),
        ("src/A.java", 'String password = "password";', "identical to the key name"),
        ("src/A.java", '// String password = "kfhs83hf";', "commented out"),
        ("i18n/messages.properties", "error.password=Mismatch between both", "reads like"),
        ("src/A.java", 'String k = "AKIAABCDEFGHIJKLMNOP";', "format of: aws-access-key"),
    ],
)
def test_descriptions(tmp_path: Path, path: str, line: str, expected: str) -> None:
    assert expected in facts(tmp_path, path, line)


def test_counts_other_files_by_role(tmp_path: Path) -> None:
    for rel in ("conf/app.properties", "src/test/java/ATest.java"):
        (tmp_path / rel).parent.mkdir(parents=True, exist_ok=True)
    (tmp_path / "conf/app.properties").write_text("password=kfhs83hf\n")
    (tmp_path / "src/test/java/ATest.java").write_text('String password = "kfhs83hf";\n')
    got = facts(tmp_path, "src/A.java", 'String password = "kfhs83hf";')
    assert "same value found in 2 other files, 1 of them not tests" in got


@pytest.mark.parametrize(
    ("line", "secret"),
    [
        ('String password = "hunter2hunter2";', "hunter2"),
        ('String k = "AKIAABCDEFGHIJKLMNOP";', "ABCDEFGH"),
        ("password: Sup3rS3cret!", "Sup3r"),
        ("this.token = internalTokenHolder;", "internalTokenHolder"),
    ],
)
def test_facts_never_contain_the_value(tmp_path: Path, line: str, secret: str) -> None:
    (tmp_path / "A.java").write_text(line)
    b = SecretFacts(SnippetProvider()).extract(finding("A.java"), tmp_path)
    assert b.facts and secret not in repr(b)


def test_other_alerts_keep_the_same_bundle(tmp_path: Path) -> None:
    (tmp_path / "A.java").write_text('String password = "hunter2hunter2";')
    f = finding("A.java", cwe="CWE-89")
    plain, wrapped = SnippetProvider(), SecretFacts(SnippetProvider())
    assert wrapped.extract(f, tmp_path).bundle_hash == plain.extract(f, tmp_path).bundle_hash


@pytest.mark.parametrize(
    ("path", "role"),
    [
        ("a/src/test/java/X.java", "test code"),
        ("web/copilot-config.test.ts", "test code"),
        ("a/src/main/java/Contest.java", "application source"),
        ("docs/setup.md", "documentation or example"),
        ("deploy/app.yml", "configuration or other"),
    ],
)
def test_file_role(path: str, role: str) -> None:
    assert file_role(path) == role
