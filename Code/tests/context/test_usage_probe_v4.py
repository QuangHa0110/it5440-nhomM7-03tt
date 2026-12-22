"""Dữ kiện "không ai chạy được" của bộ lọc v4.

Hàm không có lời gọi, hàm chỉ được gọi từ main() hay test, lớp không ai nhắc tới.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pr_triage.context import SymbolIndex
from pr_triage.context.usage_probe import Usage, find_usage
from tests.context.repo_fixtures import finding_at, line_of, write


def probe(root: Path, rel: str, text: str, needle: str, v4: bool = True, **kw: Any) -> Usage | None:
    f = finding_at(rel, line_of(text, needle))
    return find_usage(SymbolIndex(root), f, reachability=v4, **kw)


def joined(u: Usage | None) -> str:
    assert u is not None
    return " | ".join(u.facts)


UTIL = (
    "package app;\npublic class CryptoUtil {\n"
    "    public static String encrypt(String s) {\n"
    '        return javax.crypto.Cipher.getInstance("AES/ECB/PKCS5Padding").toString() + s;\n'
    "    }\n}\n"
)


def test_method_with_no_caller_and_no_framework_reason_is_unreachable(tmp_path: Path) -> None:
    write(tmp_path, "src/CryptoUtil.java", UTIL)
    text = joined(probe(tmp_path, "src/CryptoUtil.java", UTIL, "getInstance"))
    assert "no call site found" in text
    assert "CryptoUtil.encrypt is unreachable from the repository" in text


def test_v3_mode_gives_no_unreachable_fact(tmp_path: Path) -> None:
    write(tmp_path, "src/CryptoUtil.java", UTIL)
    assert "unreachable" not in joined(
        probe(tmp_path, "src/CryptoUtil.java", UTIL, "getInstance", False)
    )


def test_a_caller_removes_the_unreachable_fact(tmp_path: Path) -> None:
    write(tmp_path, "src/CryptoUtil.java", UTIL)
    write(
        tmp_path, "src/Svc.java", 'class Svc { String f() { return CryptoUtil.encrypt("x"); } }\n'
    )
    assert "unreachable" not in joined(probe(tmp_path, "src/CryptoUtil.java", UTIL, "getInstance"))


def test_entry_point_override_and_supertype_are_not_unreachable(tmp_path: Path) -> None:
    body = "    {mods}\n    public void m() {{\n        int a = 1;\n    }}\n"
    cases = {
        "A.java": "class A {\n" + body.format(mods='@GetMapping("/x")') + "}\n",
        "B.java": "class B {\n" + body.format(mods="@Override") + "}\n",
        "C.java": "class C implements Runnable {\n" + body.format(mods="") + "}\n",
        "D.java": "class D {\n" + body.format(mods="@Autowired") + "}\n",
    }
    for rel, text in cases.items():
        write(tmp_path, rel, text)
        assert "unreachable" not in joined(probe(tmp_path, rel, text, "int a")), rel


def test_anonymous_class_method_is_not_unreachable(tmp_path: Path) -> None:
    text = (
        "class T {\n    Object make() {\n        return new Runnable() {\n"
        "            public void run() {\n                int ok = 1;\n            }\n"
        "        };\n    }\n}\n"
    )
    write(tmp_path, "T.java", text)
    assert "unreachable" not in joined(probe(tmp_path, "T.java", text, "int ok"))


def test_catalog_entry_point_name_is_not_unreachable(tmp_path: Path) -> None:
    text = "class S {\n    void doGet(Object r, Object s) {\n        int a = 1;\n    }\n}\n"
    write(tmp_path, "S.java", text)
    got = joined(probe(tmp_path, "S.java", text, "int a", entry_points=frozenset({"doGet"})))
    assert "unreachable" not in got and "framework entry point (doGet)" in got


MAIN_ONLY = (
    "package app;\npublic class Tool {\n"
    "    public static String enc(String s) {\n        return s;\n    }\n"
    "    public static void main(String[] args) {\n"
    '        System.out.println(enc("123456"));\n    }\n}\n'
)


def test_only_a_main_method_calls_the_function(tmp_path: Path) -> None:
    write(tmp_path, "src/Tool.java", MAIN_ONLY)
    got = joined(probe(tmp_path, "src/Tool.java", MAIN_ONLY, "return s"))
    assert (
        "no call site of Tool.enc is application code: 0 in test code, 1 inside main() methods"
        in got
    )
    assert "unreachable" not in got  # có một lời gọi, nên không phải "không ai gọi"


def test_main_plus_a_real_caller_is_not_demo_only(tmp_path: Path) -> None:
    write(tmp_path, "src/Tool.java", MAIN_ONLY)
    write(tmp_path, "src/Svc.java", 'class Svc { String f() { return Tool.enc("x"); } }\n')
    assert "is application code" not in joined(
        probe(tmp_path, "src/Tool.java", MAIN_ONLY, "return s")
    )


def test_test_and_main_callers_together_are_not_application_code(tmp_path: Path) -> None:
    write(tmp_path, "src/Tool.java", MAIN_ONLY)
    write(
        tmp_path, "src/test/java/ToolTest.java", 'class ToolTest { void t() { Tool.enc("x"); } }\n'
    )
    got = joined(probe(tmp_path, "src/Tool.java", MAIN_ONLY, "return s"))
    assert "1 in test code, 1 inside main() methods" in got


def test_a_non_static_main_lookalike_is_a_real_caller(tmp_path: Path) -> None:
    other = "class Svc {\n    String main(String a) {\n        return Tool.enc(a);\n    }\n}\n"
    write(tmp_path, "src/Tool.java", MAIN_ONLY)
    write(tmp_path, "src/Svc.java", other)
    got = joined(probe(tmp_path, "src/Tool.java", MAIN_ONLY, "return s"))
    assert "is application code" not in got


STATIC_INIT = (
    "package app;\nclass Legacy {\n    static {\n"
    '        javax.crypto.Cipher.getInstance("DES");\n    }\n}\n'
)


def test_static_initializer_of_a_class_nobody_names(tmp_path: Path) -> None:
    write(tmp_path, "src/Legacy.java", STATIC_INIT)
    write(tmp_path, "src/Other.java", "class Other { int x; }\n")
    u = probe(tmp_path, "src/Legacy.java", STATIC_INIT, "getInstance")
    assert u is not None and u.kind == "class" and u.slices == ()
    got = joined(u)
    assert "class Legacy is not named anywhere else in the repository" in got
    assert "its static initializer does not run" in got


def test_a_java_reference_means_the_class_is_used(tmp_path: Path) -> None:
    write(tmp_path, "src/Legacy.java", STATIC_INIT)
    write(tmp_path, "src/Other.java", "class Other { Object o = new Legacy(); }\n")
    got = joined(probe(tmp_path, "src/Legacy.java", STATIC_INIT, "getInstance"))
    assert "is named in 1 other Java files" in got and "does not run" not in got


def test_a_configuration_reference_means_the_class_is_used(tmp_path: Path) -> None:
    write(tmp_path, "src/Legacy.java", STATIC_INIT)
    write(tmp_path, "src/main/resources/beans.xml", '<bean class="app.Legacy"/>\n')
    got = joined(probe(tmp_path, "src/Legacy.java", STATIC_INIT, "getInstance"))
    assert "1 configuration files" in got and "does not run" not in got


def test_services_file_without_extension_counts_as_configuration(tmp_path: Path) -> None:
    write(tmp_path, "src/Legacy.java", STATIC_INIT)
    write(tmp_path, "src/main/resources/META-INF/services/app.Spi", "app.Legacy\n")
    assert "does not run" not in joined(
        probe(tmp_path, "src/Legacy.java", STATIC_INIT, "getInstance")
    )


def test_framework_managed_class_is_not_declared_dead(tmp_path: Path) -> None:
    text = "@Component\nclass Legacy {\n    static {\n        int a = 1;\n    }\n}\n"
    write(tmp_path, "Legacy.java", text)
    got = joined(probe(tmp_path, "Legacy.java", text, "int a"))
    assert "managed by a framework (@Component)" in got and "does not run" not in got


def test_class_with_supertype_or_main_is_not_declared_dead(tmp_path: Path) -> None:
    sup = "class Legacy extends Base {\n    static {\n        int a = 1;\n    }\n}\n"
    mainc = (
        "class Prog {\n    static {\n        int a = 1;\n    }\n"
        "    public static void main(String[] x) { }\n}\n"
    )
    for rel, text in (("Legacy.java", sup), ("Prog.java", mainc)):
        write(tmp_path, rel, text)
        got = joined(probe(tmp_path, rel, text, "int a"))
        assert "does not run" not in got, rel
    assert "extends or implements another type" in joined(
        probe(tmp_path, "Legacy.java", sup, "int a")
    )
    assert "main() method" in joined(probe(tmp_path, "Prog.java", mainc, "int a"))


def test_constructor_of_a_class_nobody_names(tmp_path: Path) -> None:
    text = (
        "class Legacy {\n    Legacy() {\n"
        '        javax.crypto.Cipher.getInstance("DES");\n    }\n}\n'
    )
    write(tmp_path, "Legacy.java", text)
    assert "its constructor does not run" in joined(
        probe(tmp_path, "Legacy.java", text, "getInstance")
    )
    assert probe(tmp_path, "Legacy.java", text, "getInstance", False) is None  # v3 như cũ


def test_self_references_inside_the_class_do_not_count(tmp_path: Path) -> None:
    text = (
        "class Legacy {\n    static Legacy make() { return new Legacy(); }\n    static {\n"
        '        javax.crypto.Cipher.getInstance("DES");\n    }\n}\n'
    )
    write(tmp_path, "Legacy.java", text)
    assert "does not run" in joined(probe(tmp_path, "Legacy.java", text, "getInstance"))


def test_nested_class_is_judged_by_its_own_name(tmp_path: Path) -> None:
    text = (
        "class Outer {\n    static class Inner {\n        static {\n"
        '            javax.crypto.Cipher.getInstance("DES");\n        }\n    }\n}\n'
    )
    write(tmp_path, "Outer.java", text)
    got = joined(probe(tmp_path, "Outer.java", text, "getInstance"))
    assert "class Inner is not named anywhere else" in got


def test_field_initializer_keeps_the_v3_usage_behaviour(tmp_path: Path) -> None:
    text = 'class K {\n    static final String API_KEY = "abcdef123456";\n}\n'
    write(tmp_path, "K.java", text)
    u = probe(tmp_path, "K.java", text, "API_KEY")
    assert u is not None and u.kind == "usages"
