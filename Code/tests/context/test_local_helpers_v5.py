"""RepoContext thêm thân hàm cùng tệp mà dòng bị báo dùng tới (bộ lọc v5).

Cách B chỉ thấy ±10 dòng quanh vị trí báo. Khi giá trị ở dòng đó đến từ một hàm cùng tệp nằm
ngoài cửa sổ, mô hình phải đoán hàm đó làm gì.
"""

from __future__ import annotations

from dataclasses import replace
from pathlib import Path

from pr_triage.context import RepoContext, SecretFacts, SnippetProvider
from pr_triage.core.models import ContextSlice
from tests.context.repo_fixtures import finding_at, line_of, write

PATH = "src/Expr.java"
PAD = "".join(f"    // note {i}\n" for i in range(30))
SOURCE = (
    "package app;\n"
    "public class Expr {\n"
    "    public String generate(java.util.List<String> params) {\n"
    "        String expression = params.get(0);\n"
    "        Object context = initContext();\n"
    "        return run(expression, context);\n"
    "    }\n" + PAD + "    private static Object initContext() {\n"
    "        return new RestrictedContext();\n"
    "    }\n" + PAD + "    private String run(String e, Object c) {\n"
    "        return e;\n"
    "    }\n"
    "}\n"
)


def provider(local_helpers: bool) -> RepoContext:
    inner = SecretFacts(SnippetProvider(), version="v3")
    return RepoContext(inner, reachability=True, local_helpers=local_helpers)


def helpers(
    tmp_path: Path,
    source: str,
    needle: str,
    *,
    enabled: bool = True,
    cwe: str = "CWE-94",
) -> list[ContextSlice]:
    write(tmp_path, PATH, source)
    f = finding_at(PATH, line_of(source, needle), cwe=cwe, rule="spel-injection")
    bundle = provider(enabled).extract(f, tmp_path)
    return [s for s in bundle.slices if s.role == "local-helper"]


def test_adds_the_helper_that_defines_a_variable_used_on_the_flagged_line(tmp_path: Path) -> None:
    found = helpers(tmp_path, SOURCE, "return run(expression, context);")
    texts = [s.text for s in found]
    assert any("return new RestrictedContext();" in t for t in texts)
    start = line_of(SOURCE, "private static Object initContext")
    assert (start, start + 2) in [(s.start, s.end) for s in found]


def test_adds_the_helper_called_on_the_flagged_line(tmp_path: Path) -> None:
    found = helpers(tmp_path, SOURCE, "return run(expression, context);")
    assert any("private String run(String e, Object c)" in s.text for s in found)


def test_v4_mode_adds_no_helper(tmp_path: Path) -> None:
    assert helpers(tmp_path, SOURCE, "return run(expression, context);", enabled=False) == []


def test_a_call_on_another_object_is_not_a_local_helper(tmp_path: Path) -> None:
    source = SOURCE.replace(
        "Object context = initContext();", "Object context = factory.initContext();"
    )
    source = source.replace(
        "return run(expression, context);", "return factory.run(expression, context);"
    )
    assert helpers(tmp_path, source, "return factory.run(") == []


def test_this_and_class_qualified_calls_are_local(tmp_path: Path) -> None:
    source = SOURCE.replace(
        "Object context = initContext();", "Object context = Expr.initContext();"
    )
    source = source.replace(
        "return run(expression, context);", "return this.run(expression, context);"
    )
    assert len(helpers(tmp_path, source, "return this.run(")) == 2


def test_a_helper_already_in_the_window_is_not_repeated(tmp_path: Path) -> None:
    source = SOURCE.replace(PAD, "")
    assert helpers(tmp_path, source, "return run(expression, context);") == []


def test_at_most_two_helpers(tmp_path: Path) -> None:
    source = SOURCE.replace("return run(expression, context);", "return run(a(), b());").replace(
        "    private String run(String e, Object c) {",
        "    private String a() { return null; }\n"
        "    private String b() { return null; }\n"
        "    private String run(String e, Object c) {",
    )
    assert len(helpers(tmp_path, source, "return run(a(), b());")) == 2


def test_hardcoded_credentials_get_no_helper(tmp_path: Path) -> None:
    for cwe in ("CWE-798", "CWE-321"):
        assert helpers(tmp_path, SOURCE, "return run(expression, context);", cwe=cwe) == []


def test_bundle_is_the_v4_bundle_when_there_is_no_helper(tmp_path: Path) -> None:
    source = SOURCE.replace(PAD, "")
    write(tmp_path, PATH, source)
    f = finding_at(PATH, line_of(source, "return run("), cwe="CWE-94", rule="spel-injection")
    v4, v5 = provider(False).extract(f, tmp_path), provider(True).extract(f, tmp_path)
    assert replace(v4, extract_ms=0) == replace(v5, extract_ms=0)
