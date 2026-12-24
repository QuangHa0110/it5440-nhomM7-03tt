# Khai báo sử dụng AI

## Công cụ AI đã dùng để làm tiểu luận

| Công cụ | Phạm vi và nội dung do AI hỗ trợ | Cách kiểm tra |
|---|---|---|
| Claude Code (Claude Opus 5.5) | Tìm và khảo sát tài liệu ([nhật ký](Code/docs/project/ai-log/)) | Đối chiếu một phần với PDF gốc của bài báo được trích. Lần tìm bổ sung ngày 20/12/2026: Claude Code chạy truy vấn, sàng lọc 123 bài và đối chiếu số liệu của chín bài giữ lại với toàn văn; nhóm chưa đọc lại độc lập chín bài này ([chi tiết](Reference/Literature_Review/tim-bo-sung-2026-12-20.md)) |
| Claude Code (các mô hình Claude) | Viết mã công cụ `pr_triage`, soạn thảo báo cáo và bản thảo bài báo trong kho phát triển | Chạy bộ kiểm thử, `ruff`, `mypy`; thành viên đọc lại phần của mình |
| Claude Code (Claude Sonnet 5.5) | Sắp xếp kho nộp bài; soạn hướng dẫn và bảng giải trình; sửa báo cáo, bài báo; viết chương trình tính lại bảng (17–19/12/2026) | Chạy lại chương trình và so với bảng trong bài báo; kiểm tra liên kết; quét dữ liệu nhạy cảm; hai lượt rà soát độc lập bằng một tác tử AI khác theo thông báo của thầy |
| Claude Code (Claude Sonnet 5.5) | Viết mã lưu và dùng lại nhận định (`--llm-cache`, `--llm-replay`) và 4 ca kiểm thử (17/12/2026) | Kiểm thử tự động (451 đạt, 1 bỏ qua), `ruff`, `mypy` |
| Claude Code (các mô hình Claude) | Soạn slide bảo vệ (18–19/12/2026) | Kiểm cấu trúc tệp, xem lại từng trang, đối chiếu số với báo cáo; người trình bày đọc lại phần của mình |
| Claude Code (các mô hình Claude) | Viết client `claude -p`, sửa lỗi chạy trên Windows, sửa lỗi hết thời gian của bộ trích C và các ca kiểm thử đi kèm (19/12/2026) | Kiểm thử tự động ngày 19/12 (462 đạt, 1 bỏ qua), `ruff`, `mypy`; so kết quả tra cứu trước và sau khi sửa trên 25 tên hàm của apollo |
| Claude Code (các mô hình Claude) | Đợt PR mã nguồn mở 19/12/2026: soạn quy trình, quét, chọn mẫu, chạy B và C, tính số liệu, soạn phiếu gán nhãn | Tính lại bằng `python Experiments/evaluation_scripts/bang_pr_mo_19_12.py`. **Nhãn của 35 ca do hai người gán**, nhóm xác nhận là không dùng AI. 8 ca lệch do nhóm trưởng phân xử ngày 20/12; AI trích đoạn mã, tra nơi gọi và tóm tắt lý do của hai người để nhóm trưởng xem, không đề xuất nhãn ([chi tiết](Experiments/protocols/pr-ma-nguon-mo.md#phân-xử-8-ca-lệch)). Có một lần AI gán thử riêng, không dùng làm nhãn (xem mục dưới) |
| Claude Code (các mô hình Claude) | Thiết kế và viết bộ lọc v2, kiểm thử; chạy so sánh v1 và v2 trên 200 cảnh báo công ty, tính số liệu và soạn phần tương ứng trong báo cáo, bài báo, slide (19–20/12/2026) | Kiểm thử tự động (494 đạt, 1 bỏ qua), `ruff`, `mypy`; khóa mã bằng mã băm trước khi chạy. Nhãn của 200 cảnh báo do người gán từ trước |
| Claude Code (Claude Sonnet 5.5) | Truy vết nguyên nhân kết luận "chưa rõ" và sai của v2 trên kết quả đã lưu; thiết kế và viết bộ lọc v3, kiểm thử (20/12/2026). Mã v3 ở nhánh riêng, không có trong bản nộp | Theo khai báo trên nhánh của v3: kiểm thử tự động (592 đạt, 1 bỏ qua), `ruff`, `mypy`. Thành viên đã xác nhận phần này (ghi nhận ngày 23/12/2026) |
| Claude Code (các mô hình Claude) | Chạy v3 và đối chiếu với nhãn người trên 35 cảnh báo mã nguồn mở, soạn tài liệu kết quả (21–22/12/2026). Kết quả không đưa vào bản nộp | Nhãn do người gán, AI không đề xuất nhãn. Thành viên đã xác nhận phần này (ghi nhận ngày 23/12/2026) |
| Claude Code (Claude Opus 5.5) | Viết phần phát biểu bài toán, tách RQ4 thành câu hỏi mở rộng, mô hình hóa bộ trích C và tính chất an toàn trong báo cáo (20/12/2026) | Đối chiếu với mã nguồn; chạy `Experiments/evaluation_scripts/kiem_sai_lech_c.py` trên năm hàm Java nhỏ. Hai tài liệu [31], [32] của báo cáo chỉ kiểm thông tin thư mục, chưa đọc lại toàn văn; nhóm cần đọc lại phần này |
| Claude Code (Claude Opus 5.6) | Sửa báo cáo, bài báo, slide và tài liệu kèm theo góp ý lần 3 của giảng viên (23/12/2026): viết trang tóm tắt, thêm SAST-Genius, phần giấy xác nhận 22/12 và đoạn hướng phát triển v3, v4; bỏ số đo v3 khỏi bản nộp; đối chiếu lượt chạy khô 12/12 với 99 cảnh báo đợt 13/12 để bổ sung cấu hình | Đối chiếu số liệu SAST-Genius với toàn văn trên arXiv; dựng lại PDF và so số giữa ba tài liệu. Thành viên đã xác nhận phần này (ghi nhận ngày 23/12/2026) |
| Trợ lý AI (DeepSeek Harness) | Rà soát, tích hợp kết quả phỏng vấn và sửa đồng bộ tài liệu, báo cáo, bài báo (18/12/2026) | Thành viên phụ trách rà soát lại từng số liệu với phiếu phỏng vấn gốc trước khi nộp |

## AI là đối tượng nghiên cứu (không phải công cụ soạn thảo)

- Claude Sonnet 5.5: nhận định cảnh báo ở công ty Z và trên cảnh báo của bảy dự án mã nguồn mở (19/12/2026).
- DeepSeek: nhận định cảnh báo trên BenchmarkJava và mã nguồn mở.
- Claude Opus, Claude Sonnet: gán nhãn tham chiếu cho 121 cảnh báo và 50 ca kiểm trên mã nguồn mở. Không có người kiểm định, nên kết quả này chỉ để tham khảo.
- Hai tác tử AI gán thử 40 cảnh báo trên PR mã nguồn mở (O01–O40, ngày 19/12/2026), trước khi nhóm nhận phiếu của người gán. Kết quả lưu riêng trong kho phát triển, không dùng làm nhãn và không có trong số liệu nào của báo cáo hay bài báo. Nhóm xác nhận ngày 20/12/2026 rằng người gán không tham khảo kết quả này ([chi tiết](Experiments/protocols/pr-ma-nguon-mo.md#nhận-phiếu-gán-nhãn)).
- Nhãn cho 200 cảnh báo của công ty do hai người gán độc lập, không xem nhận định của mô hình.

## Tài khoản và thiết lập dữ liệu khi gửi mã của công ty Z

Mã được gửi tới dịch vụ mô hình của Anthropic qua `claude -p`, sau khi che các giá trị bí mật khớp mẫu định sẵn; một số dạng, như mật khẩu trong chuỗi kết nối, có thể không được che. Theo [tài liệu của Claude Code](https://code.claude.com/docs/en/data-usage) (xem ngày 23/12/2026), tài khoản cá nhân có thể bị dùng dữ liệu để huấn luyện khi thiết lập này bật; gói Team, Enterprise và API mặc định không bị dùng. Nhóm dùng gói cá nhân. Khi kiểm tra ngày 23/12/2026, thiết lập "Help Improve our AI models" đang tắt; thời gian lưu tương ứng theo tài liệu là 30 ngày. Nhóm không có ghi nhận về trạng thái này tại thời điểm chạy các đợt ở công ty.

## Cách kiểm tra chung

1. Nguồn của từng bảng, hình trong bài báo, kể cả phần không còn hoặc không công khai, được ghi theo [TRACEABILITY.md](Experiments/TRACEABILITY.md). Bảng dựng được từ dữ liệu trong kho chạy lại bằng `bang_dot_13_12.py` và `bang_pr_mo_19_12.py` trong `Experiments/evaluation_scripts/` và phải khớp các tệp trong [Experiments/tables/](Experiments/tables/).
2. Các trích dẫn về công trình khác được đối chiếu với PDF gốc khi có bản đặt trong [Reference/](Reference/); một số tài liệu trích dẫn không có PDF trong kho.
3. Kết quả phỏng vấn lập trình viên được đối chiếu với phiếu gốc (nhóm giữ nội bộ).
4. Trước khi nộp, thành viên phụ trách từng phần đọc lại, tính lại các số liệu thuộc phần mình và xác nhận bằng bảng dưới.

## Xác nhận của thành viên

Mỗi thành viên đã đọc, hiểu và chịu trách nhiệm phần việc ghi ở [CONTRIBUTIONS.md](CONTRIBUTIONS.md), kể cả phần có AI hỗ trợ. Phân công được cập nhật ngày 24/12/2026. Trạng thái xác nhận của từng người ghi trong CONTRIBUTIONS.md.

| Thành viên | Phần tự kiểm tra | Ngày ghi nhận lần đầu |
|---|---|---|
| Đặng Văn Quang Hà | Bộ luật Semgrep, Jenkins, đối chiếu nhãn người, bảng số liệu, hướng dẫn tái lập, hồ sơ nộp | 20/12/2026 |
| Trần Đức Tuấn Kiên | Bộ lỗi gieo, hồ sơ chạy A, B, C, nhãn, chương 3 | 20/12/2026 |
| Nguyễn Quang Tri | Kiến trúc, mã công cụ, bộ kiểm thử, chương 1–2 | 20/12/2026 |
| Nguyễn Hoàng Giang Anh | Nhãn, chương 4, 6, 7, bản DOCX | 20/12/2026 |
| Vũ Đình Minh | Đánh giá mã nguồn mở 18/11, ca bỏ sót, chi phí, phương pháp và kết quả trong bài báo | 20/12/2026 |
| Lê Quỳnh Lan | Xác nhận của công ty, phỏng vấn, AS-IS/TO-BE, chương 5 | 20/12/2026 |
| Nguyễn Hoàng Sơn | Chế độ live/replay, chạy thực nghiệm, khảo sát tài liệu, nghiên cứu liên quan, LaTeX | 20/12/2026 |
