"""SecretFacts ở bản v3: sửa các điểm yếu của v2 và thêm JWT, bcrypt, khóa riêng."""

from __future__ import annotations

import base64
import json
from pathlib import Path

import pytest

from pr_triage.context import SecretFacts, SnippetProvider
from pr_triage.context.secret_facts import file_role
from tests.context.repo_fixtures import finding_at, write


def run(root: Path, rel: str, text: str, version: str, cwe: str = "CWE-798", line: int = 1) -> str:
    write(root, rel, text)
    f = finding_at(rel, line, cwe=cwe, rule="generic-secret")
    return " | ".join(SecretFacts(SnippetProvider(), version=version).extract(f, root).facts)


def test_key_similarity_keeps_digits_in_v3_only(tmp_path: Path) -> None:
    line = 'String password = "Password123";'
    assert "identical to the key name" in run(tmp_path, "A.java", line, "v2")
    assert "identical to the key name" not in run(tmp_path, "A.java", line, "v3")
    assert "identical to the key name" in run(
        tmp_path, "A.java", 'String password = "password";', "v3"
    )


@pytest.mark.parametrize(
    ("rel", "v2_role", "v3_role"),
    [
        ("secrets/creds.txt", "documentation or example", "configuration or other"),
        ("src/main/java/app/lang/Msg.java", "user-interface messages", "application source"),
        ("src/main/java/app/messages/Boot.java", "user-interface messages", "application source"),
        ("examples/Demo.java", "documentation or example", "example or sample code"),
        ("docs/setup.md", "documentation or example", "documentation or example"),
        ("i18n/messages.properties", "user-interface messages", "user-interface messages"),
        ("src/test/java/ATest.java", "test code", "test code"),
    ],
)
def test_file_role_by_version(rel: str, v2_role: str, v3_role: str) -> None:
    assert file_role(rel) == v2_role
    assert file_role(rel, strict=True) == v3_role


def b64(obj: object) -> str:
    return base64.urlsafe_b64encode(json.dumps(obj).encode()).decode().rstrip("=")


JWT = ".".join(
    [
        b64({"alg": "HS256"}),
        b64({"sub": "u-4711", "exp": 4102444800, "iat": 1}),
        "c2lnbmF0dXJlYWJjZGVm",
    ]
)


def test_jwt_alert_gets_facts_only_in_v3(tmp_path: Path) -> None:
    text = f'String t = "{JWT}";'
    assert run(tmp_path, "A.java", text, "v2", cwe="CWE-321") == ""
    got = run(tmp_path, "A.java", text, "v3", cwe="CWE-321")
    assert "algorithm HS256" in got and "lifetime" in got and "u-4711" not in got


def test_bcrypt_alert_in_sql_seed(tmp_path: Path) -> None:
    h = "$2a$10$" + "N9qo8uLOickgx2ZMRZoMye" + "IjZAgcfl7p92ldGxad68LJZdL17lhWy"
    text = f"INSERT INTO users (name, password)\nVALUES ('admin', '{h}');\n"
    got = run(tmp_path, "db/migration/V1__init.sql", text, "v3", line=2)
    assert "bcrypt" in got and "seed or migration" in got and h[7:] not in got
    assert run(tmp_path, "db/migration/V1__init.sql", text, "v2", line=2) == ""


def test_private_key_alert_describes_the_pem_block(tmp_path: Path) -> None:
    text = "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA\n-----END RSA PRIVATE KEY-----\n"
    got = run(tmp_path, "src/main/resources/server.key", text, "v3")
    assert "RSA private key" in got and "not encrypted" in got and "MIIEow" not in got
    assert "commented out" not in got and "same value found" not in got


def test_v2_still_reports_a_pem_header_as_commented_out(tmp_path: Path) -> None:
    """Lỗi của v2 (`-----BEGIN` bắt đầu bằng `--` như chú thích SQL) được giữ để v2 tái lập."""
    text = "-----BEGIN RSA PRIVATE KEY-----\nMIIEowIBAAKCAQEA\n-----END RSA PRIVATE KEY-----\n"
    assert "commented out" in run(tmp_path, "server.key", text, "v2")


def test_v3_keeps_v2_facts_for_plain_secrets(tmp_path: Path) -> None:
    got = run(tmp_path, "conf/app.properties", "db.password=nacosnacos", "v3")
    assert "literal value" in got and "randomness low" in got and "file role" in got
