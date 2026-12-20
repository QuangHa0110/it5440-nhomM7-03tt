"""Dữ kiện từ tệp cấu hình và cấu hình bảo mật Spring (bộ lọc v3)."""

from __future__ import annotations

from pathlib import Path

import pytest

from pr_triage.context.config_probe import (
    config_facts,
    profile_of,
    property_key,
    spring_security_facts,
)
from tests.context.repo_fixtures import finding_at, write

APP = "spring:\n  datasource:\n    url: jdbc:x\n    password: dev12345\n"


@pytest.mark.parametrize(
    ("rel", "profile"),
    [
        ("src/main/resources/application-prod.yml", "prod"),
        ("src/main/resources/application.yml", "default"),
        ("config/bootstrap.properties", "default"),
        ("src/main/resources/application-dev.properties", "dev"),
        ("deploy/app.properties", None),
        ("src/A.java", None),
    ],
)
def test_profile_of(rel: str, profile: str | None) -> None:
    assert profile_of(rel) == profile


def test_property_key_from_yaml_path_and_properties() -> None:
    assert property_key("a.yml", APP.splitlines(), 4) == "spring.datasource.password"
    assert property_key("a.properties", ["# c", "db.password = x"], 2) == "db.password"
    assert property_key("a.yml", ["- item"], 1) is None
    assert property_key("A.java", ["int x;"], 1) is None


def test_same_key_in_other_profiles_and_environment_references(tmp_path: Path) -> None:
    res = "src/main/resources/"
    write(tmp_path, res + "application.yml", APP)
    write(
        tmp_path,
        res + "application-prod.yml",
        "spring:\n  datasource:\n    password: ${DB_PASSWORD}\n",
    )
    write(tmp_path, res + "application-test.properties", "spring.datasource.password=testpass1\n")
    f = finding_at(res + "application.yml", 4, cwe="CWE-798", rule="generic-secret")
    got = " | ".join(config_facts(tmp_path, f))
    assert "config profile: default" in got
    assert "same property key defined in 2 other config files (profiles: prod, test)" in got
    assert "1 of them an environment reference" in got
    assert "dev12345" not in got and "testpass1" not in got


def test_key_only_in_this_file(tmp_path: Path) -> None:
    write(tmp_path, "src/main/resources/application.yml", APP)
    f = finding_at("src/main/resources/application.yml", 4, cwe="CWE-798", rule="generic-secret")
    assert "defined in no other config file" in " | ".join(config_facts(tmp_path, f))


def test_non_config_files_have_no_config_facts(tmp_path: Path) -> None:
    write(tmp_path, "src/A.java", "class A {}\n")
    assert config_facts(tmp_path, finding_at("src/A.java", 1)) == ()


POM_PLAIN = (
    "<project><dependencies><dependency><artifactId>spring-boot-starter-web</artifactId>"
    "</dependency></dependencies></project>"
)
POM_SEC = POM_PLAIN.replace("starter-web", "starter-security")
SEC_CLASS = """@EnableWebSecurity
class SecurityConfig {
    SecurityFilterChain chain(HttpSecurity http) {
        http.authorizeHttpRequests(a -> a.requestMatchers("/actuator/**").permitAll());
        return http.build();
    }
}
"""


def test_security_facts_when_nothing_protects_the_app(tmp_path: Path) -> None:
    write(tmp_path, "pom.xml", POM_PLAIN)
    got = " | ".join(spring_security_facts(tmp_path))
    assert "spring-security dependency: not found in 1 build files" in got
    assert "no security configuration class found" in got


def test_security_facts_when_security_is_configured(tmp_path: Path) -> None:
    write(tmp_path, "pom.xml", POM_SEC)
    write(tmp_path, "src/main/java/SecurityConfig.java", SEC_CLASS)
    write(
        tmp_path, "src/main/resources/application.yml", "management:\n  server:\n    port: 9001\n"
    )
    got = " | ".join(spring_security_facts(tmp_path))
    assert "spring-security dependency: found in 1 of 1 build files" in got
    assert "security configuration classes: 1 (1 mention actuator)" in got
    assert "management.server.port is set" in got
