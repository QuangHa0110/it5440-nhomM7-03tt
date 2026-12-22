"""Dữ kiện về token JWT, khóa riêng và mã băm bcrypt: mô tả, không chứa giá trị."""

from __future__ import annotations

import base64
import json

import pytest

from pr_triage.context.token_facts import BCRYPT, bcrypt_facts, jwt_facts, pem_facts


def b64(obj: object) -> str:
    raw = json.dumps(obj, separators=(",", ":")).encode()
    return base64.urlsafe_b64encode(raw).decode().rstrip("=")


def token(header: dict, payload: dict, sig: str = "Zm9vYmFyYmF6cXV4") -> str:  # type: ignore[type-arg]
    return f"{b64(header)}.{b64(payload)}.{sig}"


def test_jwt_describes_algorithm_claim_names_and_lifetime() -> None:
    t = token(
        {"alg": "HS256", "typ": "JWT"},
        {"sub": "u-4711", "iat": 1700000000, "exp": 1700003600, "role": "admin"},
    )
    got = " | ".join(jwt_facts(t))
    assert "algorithm HS256" in got
    assert "claims: exp, iat, role, sub" in got
    assert "lifetime under 1 day" in got
    assert "u-4711" not in got and "admin" not in got


@pytest.mark.parametrize(
    ("payload", "expected"),
    [
        ({"sub": "x", "iat": 1}, "no expiry claim"),
        ({"sub": "x", "iat": 1, "exp": 1 + 40 * 86400}, "lifetime over 30 days"),
        ({"sub": "x", "iat": 1, "exp": 1 + 7 * 86400}, "lifetime 1-30 days"),
        ({"sub": "x", "exp": 1700000000}, "has an expiry claim"),
    ],
)
def test_jwt_lifetime_classes(payload: dict, expected: str) -> None:  # type: ignore[type-arg]
    assert expected in " | ".join(jwt_facts(token({"alg": "HS256"}, payload)))


def test_jwt_io_sample_token_is_recognised() -> None:
    sample = token(
        {"alg": "HS256", "typ": "JWT"},
        {"sub": "1234567890", "name": "John Doe", "iat": 1516239022},
    )
    assert "well-known sample" in " | ".join(jwt_facts(sample))


def test_unsigned_and_undecodable_tokens() -> None:
    assert "unsigned" in " | ".join(jwt_facts(token({"alg": "none"}, {"a": 1}, sig="abcdefgh")))
    assert "not decodable" in " | ".join(jwt_facts("eyJxxxxxxxxxx.eyJyyyyyyyyyy.zzzzzzzzzz"))


@pytest.mark.parametrize("secret", ["u-4711", "John Doe", "1234567890"])
def test_jwt_facts_never_hold_payload_values(secret: str) -> None:
    t = token({"alg": "HS256"}, {"sub": secret, "name": secret})
    assert secret not in repr(jwt_facts(t))


HASH = "$2a$10$" + "N9qo8uLOickgx2ZMRZoMye" + "IjZAgcfl7p92ldGxad68LJZdL17lhWy"


def test_bcrypt_hash_is_a_password_hash_with_cost() -> None:
    assert BCRYPT.search(f"password: '{HASH}'")
    got = " | ".join(bcrypt_facts(HASH))
    assert "bcrypt" in got and "cost 10" in got and "password hash" in got
    assert HASH[7:] not in got


def test_bcrypt_in_sql_seed_is_reported() -> None:
    lines = ["INSERT INTO users (name, password)", f"VALUES ('admin', '{HASH}');"]
    assert "SQL statement" in " | ".join(bcrypt_facts(HASH, lines, "db/migration/V1__init.sql"))
    assert "seed or migration" in " | ".join(bcrypt_facts(HASH, lines, "db/migration/V1__init.sql"))


def test_pem_type_and_encryption() -> None:
    plain = ["-----BEGIN RSA PRIVATE KEY-----", "MIIEowIBAAKCAQEA", "-----END RSA PRIVATE KEY-----"]
    got = " | ".join(pem_facts(plain))
    assert "RSA private key" in got and "not encrypted" in got and "complete" in got
    enc = [
        "-----BEGIN ENCRYPTED PRIVATE KEY-----",
        "MIIFHDBOBgkq",
        "-----END ENCRYPTED PRIVATE KEY-----",
    ]
    assert "encrypted with a passphrase" in " | ".join(pem_facts(enc))
    legacy = [
        "-----BEGIN RSA PRIVATE KEY-----",
        "Proc-Type: 4,ENCRYPTED",
        "DEK-Info: AES-128-CBC,AABB",
        "MIIEowIBAAKCAQEA",
        "-----END RSA PRIVATE KEY-----",
    ]
    assert "encrypted with a passphrase" in " | ".join(pem_facts(legacy))


def test_pem_without_end_marker_is_incomplete_and_body_is_not_echoed() -> None:
    cut = ["-----BEGIN PRIVATE KEY-----", "MIIEvQIBADANBgkqhkiG9w0BAQEFAASC", "..."]
    got = " | ".join(pem_facts(cut))
    assert "incomplete" in got and "MIIEvQIBADAN" not in got
