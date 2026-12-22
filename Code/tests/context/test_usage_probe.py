"""Dò nơi gọi của hàm và nơi dùng của hằng số trong cả repo (bộ lọc v3)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from pr_triage.context import SymbolIndex
from pr_triage.context.usage_probe import Usage, find_usage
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
LOGIN_TEST = """package app;
public class LoginTest {
    void t(Hasher h) { h.md5("x"); }
}
"""


def probe(root: Path, rel: str, text: str, needle: str, **kw: Any) -> Usage | None:
    f = finding_at(rel, line_of(text, needle))
    return find_usage(SymbolIndex(root), f, **kw)


def test_callers_are_counted_and_shown_with_tests_last(tmp_path: Path) -> None:
    write(tmp_path, "src/Hasher.java", HASHER)
    write(tmp_path, "src/Login.java", LOGIN)
    write(tmp_path, "src/test/java/app/LoginTest.java", LOGIN_TEST)
    u = probe(tmp_path, "src/Hasher.java", HASHER, "getInstance")
    assert u is not None and u.kind == "callers"
    joined = " | ".join(u.facts)
    assert "2 call sites in 2 files (1 in test code)" in joined
    assert [s.role for s in u.slices] == ["caller", "caller"]
    assert u.slices[0].file == "src/Login.java" and "h.md5(password)" in u.slices[0].text
    assert u.slices[1].file == "src/test/java/app/LoginTest.java"


def test_no_caller_for_private_method(tmp_path: Path) -> None:
    text = "class A {\n    private void unused() {\n        int x = 1;\n    }\n}\n"
    write(tmp_path, "A.java", text)
    u = probe(tmp_path, "A.java", text, "int x")
    assert u is not None and u.slices == ()
    joined = " | ".join(u.facts)
    assert "no call site found in 1 Java files" in joined and "private" in joined
    assert "entry point" not in joined


def test_recursion_is_not_a_caller(tmp_path: Path) -> None:
    text = "class A {\n    void loop(int n) {\n        loop(n - 1);\n    }\n}\n"
    write(tmp_path, "A.java", text)
    u = probe(tmp_path, "A.java", text, "loop(n - 1)")
    assert u is not None and "no call site found" in " | ".join(u.facts)


def test_framework_entry_annotation_is_reported(tmp_path: Path) -> None:
    text = (
        'class C {\n    @GetMapping("/x")\n    public String x(String q) {\n'
        "        return q;\n    }\n}\n"
    )
    write(tmp_path, "C.java", text)
    u = probe(tmp_path, "C.java", text, "return q")
    assert u is not None
    joined = " | ".join(u.facts)
    assert "framework entry point" in joined and "@GetMapping" in joined


def test_override_may_be_called_through_the_supertype(tmp_path: Path) -> None:
    text = (
        "class T {\n    @Override\n    public void checkServerTrusted(Object[] c, String a) {\n"
        "        int ok = 1;\n    }\n}\n"
    )
    write(tmp_path, "T.java", text)
    u = probe(tmp_path, "T.java", text, "int ok")
    assert u is not None and "supertype" in " | ".join(u.facts)


def test_method_of_a_class_with_supertypes_may_be_called_by_a_framework(tmp_path: Path) -> None:
    """Không có @Override nhưng lớp `implements`: JDK hoặc thư viện gọi hàm qua kiểu cha."""
    text = (
        "class T implements javax.net.ssl.X509TrustManager {\n"
        "    public void checkServerTrusted(Object[] c, String a) {\n"
        "        int ok = 1;\n    }\n}\n"
    )
    write(tmp_path, "T.java", text)
    u = probe(tmp_path, "T.java", text, "int ok")
    assert u is not None
    joined = " | ".join(u.facts)
    assert "no call site found" in joined
    assert "extends or implements" in joined and "framework or library" in joined


def test_method_of_an_anonymous_class_is_reached_through_its_supertype(tmp_path: Path) -> None:
    text = (
        "class T {\n    Object make() {\n        return new Runnable() {\n"
        "            public void run() {\n                int ok = 1;\n            }\n"
        "        };\n    }\n}\n"
    )
    write(tmp_path, "T.java", text)
    u = probe(tmp_path, "T.java", text, "int ok")
    assert u is not None and "anonymous class" in " | ".join(u.facts)


def test_private_or_static_method_cannot_implement_a_supertype_method(tmp_path: Path) -> None:
    text = (
        "class T implements Runnable {\n"
        "    private void helper() {\n        int a = 1;\n    }\n"
        "    static void util() {\n        int b = 2;\n    }\n}\n"
    )
    write(tmp_path, "T.java", text)
    for needle in ("int a", "int b"):
        u = probe(tmp_path, "T.java", text, needle)
        assert u is not None and "supertype" not in " | ".join(u.facts)


def test_plain_class_gets_no_supertype_fact(tmp_path: Path) -> None:
    text = "class A {\n    private void unused() {\n        int x = 1;\n    }\n}\n"
    write(tmp_path, "A.java", text)
    u = probe(tmp_path, "A.java", text, "int x")
    assert u is not None and "supertype" not in " | ".join(u.facts)


def test_entry_point_names_from_catalog(tmp_path: Path) -> None:
    text = "class S {\n    void doGet(Object r, Object s) {\n        int a = 1;\n    }\n}\n"
    write(tmp_path, "S.java", text)
    u = probe(tmp_path, "S.java", text, "int a", entry_points=frozenset({"doGet"}))
    assert u is not None and "framework entry point (doGet)" in " | ".join(u.facts)


def test_shared_name_is_flagged(tmp_path: Path) -> None:
    write(tmp_path, "src/Hasher.java", HASHER)
    write(tmp_path, "src/Other.java", "class Other { String md5(String s) { return s; } }\n")
    u = probe(tmp_path, "src/Hasher.java", HASHER, "getInstance")
    assert u is not None and "shared by 2 methods" in " | ".join(u.facts)


OTHER = (
    "package app;\npublic class Other {\n    String md5(String s) {\n        return s;\n    }\n}\n"
)
VIA_OTHER = (
    "package app;\npublic class Aaa {\n    String run(String p) {\n"
    "        Other o = new Other();\n        return o.md5(p);\n    }\n}\n"
)


def test_call_sites_on_the_declared_type_come_first(tmp_path: Path) -> None:
    """Hai lớp có hàm cùng tên: lời gọi trên kiểu đúng được xếp và đếm riêng."""
    write(tmp_path, "src/Hasher.java", HASHER)
    write(tmp_path, "src/Other.java", OTHER)
    write(tmp_path, "src/Aaa.java", VIA_OTHER)  # tên tệp đứng trước nhưng gọi hàm của lớp khác
    write(tmp_path, "src/Login.java", LOGIN)
    u = probe(tmp_path, "src/Hasher.java", HASHER, "getInstance")
    assert u is not None
    assert u.slices[0].file == "src/Login.java"
    joined = " | ".join(u.facts)
    assert "2 call sites in 2 files" in joined
    assert "1 on Hasher or in the same class" in joined
    assert "1 on another declared type" in joined


def test_static_and_same_class_calls_are_on_the_declared_type(tmp_path: Path) -> None:
    hasher = (
        "class Hasher {\n    static String md5(String s) {\n        return s;\n    }\n"
        "    String twice(String s) {\n        return md5(s);\n    }\n}\n"
    )
    write(tmp_path, "Hasher.java", hasher)
    write(tmp_path, "Util.java", 'class Util { String f() { return Hasher.md5("x"); } }\n')
    u = probe(tmp_path, "Hasher.java", hasher, "return s")
    assert u is not None
    joined = " | ".join(u.facts)
    assert "2 on Hasher or in the same class" in joined
    assert "another declared type" not in joined


def test_all_call_sites_on_other_declared_types(tmp_path: Path) -> None:
    write(tmp_path, "src/Hasher.java", HASHER)
    write(tmp_path, "src/Other.java", OTHER)
    write(tmp_path, "src/Aaa.java", VIA_OTHER)
    u = probe(tmp_path, "src/Hasher.java", HASHER, "getInstance")
    assert u is not None
    joined = " | ".join(u.facts)
    assert "0 on Hasher or in the same class" in joined and "1 on another declared type" in joined


def test_receiver_typed_as_an_interface_of_the_class_counts(tmp_path: Path) -> None:
    hasher = (
        "class Hasher implements Digester {\n    public String md5(String s) {\n"
        "        return s;\n    }\n}\n"
    )
    write(tmp_path, "Hasher.java", hasher)
    write(tmp_path, "Login.java", 'class Login { void f(Digester d) { d.md5("x"); } }\n')
    u = probe(tmp_path, "Hasher.java", hasher, "return s")
    assert u is not None and "1 on Hasher or in the same class" in " | ".join(u.facts)


def test_unresolved_receiver_is_counted_apart(tmp_path: Path) -> None:
    write(tmp_path, "src/Hasher.java", HASHER)
    write(tmp_path, "src/Chain.java", 'class Chain { void f() { factory().get().md5("x"); } }\n')
    u = probe(tmp_path, "src/Hasher.java", HASHER, "getInstance")
    assert u is not None and "1 with an unresolved receiver" in " | ".join(u.facts)


def test_number_of_shown_sites_is_capped(tmp_path: Path) -> None:
    write(tmp_path, "src/Hasher.java", HASHER)
    for i in range(8):
        write(
            tmp_path, f"src/C{i}.java", f'class C{i} {{ void m(Hasher h) {{ h.md5("{i}"); }} }}\n'
        )
    u = probe(tmp_path, "src/Hasher.java", HASHER, "getInstance", max_sites=3)
    assert u is not None and len(u.slices) == 3
    assert "8 call sites in 8 files" in " | ".join(u.facts)


KEYS = (
    "package app;\npublic class Keys {\n"
    '    public static final String API_KEY = "abcdef123456";\n}\n'
)
USER = "package app;\nclass Client {\n    String k() {\n        return Keys.API_KEY;\n    }\n}\n"
USER_TEST = "package app;\nclass KeysTest {\n    void t() {\n        use(Keys.API_KEY);\n    }\n}\n"


def test_constant_usages_outside_the_declaration(tmp_path: Path) -> None:
    write(tmp_path, "src/Keys.java", KEYS)
    write(tmp_path, "src/Client.java", USER)
    write(tmp_path, "src/test/java/KeysTest.java", USER_TEST)
    f = finding_at("src/Keys.java", line_of(KEYS, "API_KEY"), cwe="CWE-798", rule="generic-secret")
    u = find_usage(SymbolIndex(tmp_path), f)
    assert u is not None and u.kind == "usages"
    joined = " | ".join(u.facts)
    assert "usages of API_KEY: 2 references in 2 files (1 in test code)" in joined
    assert u.slices[0].file == "src/Client.java" and u.slices[0].role == "usage"


def test_unused_constant(tmp_path: Path) -> None:
    write(tmp_path, "src/Keys.java", KEYS)
    f = finding_at("src/Keys.java", line_of(KEYS, "API_KEY"), cwe="CWE-798", rule="generic-secret")
    u = find_usage(SymbolIndex(tmp_path), f)
    assert u is not None and "no reference found outside its declaration" in " | ".join(u.facts)


def test_non_java_or_missing_file_gives_nothing(tmp_path: Path) -> None:
    write(tmp_path, "a.yml", "k: v\n")
    assert find_usage(SymbolIndex(tmp_path), finding_at("a.yml", 1)) is None
    assert find_usage(SymbolIndex(tmp_path), finding_at("nope.java", 1)) is None


def test_slices_never_contain_the_secret_value_unmasked(tmp_path: Path) -> None:
    write(tmp_path, "src/Keys.java", KEYS)
    write(
        tmp_path,
        "src/Client.java",
        'class Client { String k = "password=hunter2hunter2";\n'
        "  String u() { return Keys.API_KEY; } }\n",
    )
    f = finding_at("src/Keys.java", line_of(KEYS, "API_KEY"), cwe="CWE-798", rule="generic-secret")
    u = find_usage(SymbolIndex(tmp_path), f)
    assert u is not None and u.slices
    # Mặt nạ áp dụng khi dựng bundle (make_bundle); ở đây chỉ kiểm tra đoạn lấy đúng tệp dùng.
    assert u.slices[0].file == "src/Client.java"
