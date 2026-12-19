# Khai báo sử dụng AI

## Công cụ AI đã dùng để làm tiểu luận

| Công cụ | Phạm vi và nội dung do AI hỗ trợ | Cách kiểm tra |
|---|---|---|
| Claude Code (Claude Opus 5.5) | Tìm và khảo sát tài liệu ([nhật ký](Code/docs/project/ai-log/)) | Đối chiếu một phần với PDF gốc của bài báo được trích |
| Claude Code (các mô hình Claude) | Viết mã công cụ `pr_triage`, soạn thảo báo cáo và bản thảo bài báo trong kho phát triển | Chạy bộ kiểm thử, `ruff`, `mypy`; thành viên đọc lại phần của mình |
| Claude Code (Claude Sonnet 5.5) | Sắp xếp kho nộp bài; soạn hướng dẫn và bảng giải trình; sửa báo cáo, bài báo; viết chương trình tính lại bảng (17–19/12/2026) | Chạy lại chương trình và so với bảng trong bài báo; kiểm tra liên kết; quét dữ liệu nhạy cảm; hai lượt rà soát độc lập bằng một tác tử AI khác theo thông báo của thầy |
| Claude Code (Claude Sonnet 5.5) | Viết mã lưu và dùng lại nhận định (`--llm-cache`, `--llm-replay`) và 4 ca kiểm thử (17/12/2026) | Kiểm thử tự động (451 đạt, 1 bỏ qua), `ruff`, `mypy` |
| Trợ lý AI (DeepSeek Harness) | Rà soát, tích hợp kết quả phỏng vấn và sửa đồng bộ tài liệu, báo cáo, bài báo (18/12/2026) | Thành viên phụ trách rà soát lại từng số liệu với phiếu phỏng vấn gốc trước khi nộp |

## AI là đối tượng nghiên cứu (không phải công cụ soạn thảo)

- Claude Sonnet 5.5: nhận định cảnh báo ở công ty Z.
- DeepSeek: nhận định cảnh báo trên BenchmarkJava và mã nguồn mở.
- Claude Opus, Claude Sonnet: gán nhãn tham chiếu cho 121 cảnh báo và 50 ca kiểm trên mã nguồn mở. Không có người kiểm định, nên kết quả này chỉ để tham khảo.
- Nhãn cho 200 cảnh báo của công ty do hai người gán độc lập, không xem nhận định của mô hình.

## Cách kiểm tra chung

1. Nguồn của từng bảng, hình trong bài báo, kể cả phần không còn hoặc không công khai, được ghi theo [TRACEABILITY.md](Experiments/TRACEABILITY.md). Bảng dựng được từ dữ liệu trong kho chạy lại bằng `python Experiments/evaluation_scripts/bang_dot_13_12.py` và phải khớp [tệp kết quả](Experiments/tables/dot-13-12.txt).
2. Các trích dẫn về công trình khác được đối chiếu với PDF gốc khi có bản đặt trong [Reference/](Reference/); một số tài liệu trích dẫn không có PDF trong kho.
3. Kết quả phỏng vấn lập trình viên được đối chiếu với phiếu gốc (nhóm giữ nội bộ).
4. Trước khi nộp, thành viên phụ trách từng phần đọc lại, tính lại các số liệu thuộc phần mình và xác nhận bằng bảng dưới.

## Xác nhận của thành viên

Mỗi thành viên đã đọc, hiểu và chịu trách nhiệm phần việc ghi ở [CONTRIBUTIONS.md](CONTRIBUTIONS.md), kể cả phần có AI hỗ trợ. Cột cuối do chính thành viên ghi khi xác nhận.

| Thành viên | Phần tự kiểm tra | Ngày xác nhận |
|---|---|---|
| Đặng Văn Quang Hà | Bảng số liệu, hướng dẫn tái lập, hồ sơ nộp | Chờ xác nhận |
| Trần Đức Tuấn Kiên | Mã ngữ cảnh, đường xử lý, chương 3 | Chờ xác nhận |
| Nguyễn Quang Tri | Bộ kiểm thử, mô-đun gọi mô hình, chương 1–2 | Chờ xác nhận |
| Nguyễn Hoàng Giang Anh | Nhãn, chương 4, 6, 7, bản DOCX | Chờ xác nhận |
| Vũ Đình Minh | Ca bỏ sót, chi phí, hồ sơ doanh nghiệp, bài báo | Chờ xác nhận |
| Lê Quỳnh Lan | Phỏng vấn, AS-IS/TO-BE, chương 5 | Chờ xác nhận |
| Nguyễn Hoàng Sơn | Chế độ live/replay, nghiên cứu liên quan, LaTeX | Chờ xác nhận |
