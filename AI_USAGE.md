# Khai báo sử dụng AI

| Công cụ | Phạm vi | Kiểm tra |
|---|---|---|
| Claude Code (Claude Opus 5.5) | Tìm và khảo sát tài liệu ([nhật ký](Code/docs/project/ai-log/)) | Đối chiếu một phần với PDF gốc |
| Công cụ AI (cần ghi rõ tên) | Viết mã, soạn thảo báo cáo và bài báo | Cần thành viên mô tả cách kiểm tra |
| Claude Opus, Claude Sonnet | Gán nhãn tham chiếu trên mã nguồn mở (121 cảnh báo, 50 ca kiểm) | Không có người kiểm định; chỉ tham khảo |
| Claude Code (Claude Sonnet 5.5) | Sắp xếp kho nộp bài; soạn hướng dẫn, bảng giải trình; sửa báo cáo và bài báo; viết chương trình tính lại bảng, 17–18/12/2026 | Cần thành viên rà soát |
| Claude Code (Claude Sonnet 5.5) | Viết mã lưu và dùng lại nhận định (`--llm-cache`, `--llm-replay`) và 4 ca kiểm thử, ngày 17/12/2026 | Kiểm thử tự động, ruff, mypy; cần thành viên rà soát |

Mô hình là đối tượng nghiên cứu (nhận định cảnh báo): Claude Sonnet 5.5 ở công ty, DeepSeek trên BenchmarkJava và mã nguồn mở. Nhãn cho 200 cảnh báo của công ty do hai người gán, không xem nhận định của mô hình.

Mỗi thành viên chịu trách nhiệm và phải giải thích được phần việc của mình.
