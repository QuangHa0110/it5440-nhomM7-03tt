# Sổ nợ kỹ thuật (tóm tắt)

Các ADR và tài liệu trong kho dẫn tới mã nợ `TD-n`. Bảng này tóm tắt sổ nợ của kho phát triển và trạng thái tại ngày 23/12/2026.

| Mã | Nợ | Ngày ghi | Trạng thái |
|---|---|---|---|
| TD-1 | Bật branch protection cho `main` và `dev` trên GitHub (cần quản trị viên kho) | 13/11/2026 | Không có ghi nhận đã đóng |
| TD-2 | Chốt công cụ quét và ngôn ngữ chính theo trả lời của công ty Z | 13/11/2026 | Một phần: công cụ quét đã chốt ([ADR 0019](adr/0019-bo-luat-semgrep-p-default-khoa-bang-ma-bam.md)); ngôn ngữ chính và phụ thuộc kèm theo chưa chốt |
| TD-3 | Cảnh báo trùng giữa các luật bị pipeline gộp nhưng vẫn vào tập đánh giá, nên không có nhận định | 11/2026 | Đã đóng: sửa `build_pool`, có kiểm thử |
| TD-4 | GitHub App dùng một bộ đếm token cho cả tiến trình, nên trần “mỗi PR” cộng dồn mọi PR; vượt trần thì các nhận định sau thành `unknown` | 18/11/2026 | Còn mở (chú thích trong [`app/server.py`](../src/pr_triage/app/server.py)) |
| TD-5 | Đường Jenkins chưa tách quyền theo ADR 0007: một container giữ cả token ghi, khóa LLM và chạy mã PR | 17/11/2026 | Còn mở; cần làm trước khi dùng thường xuyên |
| TD-6 | Chưa chạy lại `deploy/jenkins/` trong Docker sau khi thay `ci_helper.py` bằng `pr-triage ci` | 20/11/2026 | Đã chạy lại ngày 23/11 với webhook, bình luận và mô hình tại chỗ thật ([kết quả](test-records/2026-11-23/results/e2e-scm-and-jenkins.md)) |
| TD-7 | Trên Windows, Semgrep trả đường dẫn dùng `\` làm lệch dấu vân tay và so khớp đường dẫn (ban đầu mang số TD-3) | 19/11/2026 | Đã sửa: chuẩn hóa về `/` trong `scan/sarif.py` |
| TD-8 | Bộ chuyển đổi GitLab, Gitea, Bitbucket Server chưa thử với máy chủ thật | 22/11/2026 | Một phần: Gitea và GitLab đã chạy với máy chủ thật trong Docker ngày 23/11; Bitbucket Server chưa |
