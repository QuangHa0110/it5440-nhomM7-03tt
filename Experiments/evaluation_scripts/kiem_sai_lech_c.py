"""Chạy bộ trích của cách C trên năm hàm Java nhỏ để kiểm các nguồn sai lệch nêu ở Chương 2 của báo cáo.

Chạy từ thư mục gốc của kho: cd Code && uv run python ../Experiments/evaluation_scripts/kiem_sai_lech_c.py
Cần cài công cụ trước (INSTALL.md). Không gọi mô hình ngôn ngữ.
"""

import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace

GOC = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / "Code" / "src"))

from pr_triage.context.catalog import load_catalog  # noqa: E402
from pr_triage.context.dataflow import DataflowProvider  # noqa: E402

JAVA = """import javax.servlet.http.*;
class T {
  void vong(HttpServletRequest r, java.sql.Statement st) throws Exception {
    String y = r.getParameter("a");
    String x = "q";
    x = x + y;
    x = x + x;
    st.executeQuery(x);
  }
  void append(HttpServletRequest r, java.sql.Statement st) throws Exception {
    String y = r.getParameter("a");
    StringBuilder b = new StringBuilder();
    b.append(y);
    st.executeQuery(b.toString());
  }
  String rec(String p) { if (p == null) return p; return rec(p + p); }
  void deQuy(String q, java.sql.Statement st) throws Exception {
    String z = rec(q);
    st.executeQuery(z);
  }
  String id(String s) { return s; }
  void hangSo(java.sql.Statement st) throws Exception {
    String k = id("const");
    st.executeQuery(k);
  }
  void khac(HttpServletRequest r) { String w = id(r.getParameter("a")); }
  void lapSau(HttpServletRequest r, java.sql.Statement st) throws Exception {
    String t = "a";
    while (true) {
      st.executeQuery(t);
      t = r.getParameter("a");
    }
  }
}
"""

# tên, dòng của lời gọi đích, có tìm thấy nguồn không, ý nghĩa
CA = [
    ("vong", 8, True, "phép gán vòng: dừng và tìm đúng nguồn"),
    ("deQuy", 19, False, "hàm đệ quy: dừng; q không có nơi gọi nên không có nguồn"),
    ("hangSo", 24, True, "thừa: giá trị là hằng nhưng lấy nguồn từ nơi gọi khác của id"),
    ("append", 14, False, "thiếu: không theo b.append(y)"),
    ("lapSau", 30, False, "thiếu: bỏ phép gán sau nơi dùng trong vòng lặp"),
]


def main() -> int:
    loi = 0
    with tempfile.TemporaryDirectory() as d:
        thu_muc = Path(d)
        (thu_muc / "T.java").write_text(JAVA, encoding="utf-8")
        bo_trich = DataflowProvider(load_catalog(GOC / "Code/configs/context/java.yml"))
        for ten, dong, co_nguon, y_nghia in CA:
            f = SimpleNamespace(
                file="T.java", line_start=dong, line_end=dong, cwe="CWE-89", finding_id=ten
            )
            kq = bo_trich.extract(f, thu_muc)
            dat = (kq.source is not None) == co_nguon
            loi += not dat
            print(f"{'KHỚP' if dat else 'LỆCH'} | {ten} | nguồn: {kq.source} | {y_nghia}")
    return 1 if loi else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    raise SystemExit(main())
