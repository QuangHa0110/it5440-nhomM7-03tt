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
| Claude Code (các mô hình Claude) | Đợt PR mã nguồn mở 19/12/2026: soạn quy trình, quét, chọn mẫu, chạy B và C, tính số liệu, soạn phiếu gán nhãn | Tính lại bằng `python Experiments/evaluation_scripts/bang_pr_mo_19_12.py`. **Nhãn của 35 ca do hai người gán**, theo xác nhận của nhóm trưởng là không dùng AI. 8 ca lệch do nhóm trưởng phân xử ngày 20/12; AI trích đoạn mã, tra nơi gọi và tóm tắt lý do của hai người để nhóm trưởng xem, không đề xuất nhãn ([chi tiết](Experiments/protocols/pr-ma-nguon-mo.md#phân-xử-8-ca-lệch)). Có một lần AI gán thử riêng, không dùng làm nhãn (xem mục dưới) |
| Claude Code (các mô hình Claude) | Thiết kế và viết bộ lọc v2, kiểm thử; chạy so sánh v1 và v2 trên 200 cảnh báo công ty, tính số liệu và soạn phần tương ứng trong báo cáo, bài báo, slide (19–20/12/2026) | Kiểm thử tự động (494 đạt, 1 bỏ qua), `ruff`, `mypy`; khóa mã bằng mã băm trước khi chạy. Nhãn của 200 cảnh báo do người gán từ trước |
| Claude Code (Claude Opus 5.5) | Viết phần phát biểu bài toán, tách RQ4 thành câu hỏi mở rộng, mô hình hóa bộ trích C và tính chất an toàn trong báo cáo (20/12/2026) | Đối chiếu với mã nguồn; chạy `Experiments/evaluation_scripts/kiem_sai_lech_c.py` trên năm hàm Java nhỏ. Hai tài liệu [32], [33] của báo cáo chỉ kiểm thông tin thư mục, chưa đọc lại toàn văn; nhóm cần đọc lại phần này |
| Claude Code (Claude Sonnet 5.5) | Truy vết nguyên nhân kết luận "chưa rõ" và "sai" của v2 trên kết quả đã lưu; thiết kế và viết bộ lọc v3 (ngữ cảnh tra từ kho, dữ kiện, prompt v3), chương trình lập bảng so sánh v1, v2, v3 và kiểm thử (20/12/2026) | Kiểm thử tự động (592 đạt, 1 bỏ qua), `ruff`, `mypy`; đo độ phủ ngữ cảnh trên kết quả đã lưu, không gọi mô hình. Độ chính xác của v3 được đo sau đó ([công ty](Experiments/raw_results/2026-12-22-v3-v4-cong-ty/README.md), [mã nguồn mở](Experiments/raw_results/2026-12-22-v3-v4-ma-nguon-mo/README.md)); **thành viên chưa xác nhận phần này** |
| Claude Code (các mô hình Claude) | Thiết kế và viết bộ lọc v4; chạy v3, v4 và lập bảng đối chiếu nhãn người trên 200 cảnh báo công ty và 35 ca mã nguồn mở; soạn tài liệu kết quả (21–22/12/2026) | Kiểm thử tự động, `ruff`, `mypy`; ghi mã băm mã nguồn; nhãn do người gán, AI không đề xuất nhãn. **Thành viên chưa xác nhận phần này** |
| Claude Code (các mô hình Claude) | Đưa số v3, v4 vào báo cáo và slide; rà soát theo góp ý của giảng viên: bổ sung SAST-Genius và trang tóm tắt, sửa báo cáo, slide, bài báo, tài liệu; thêm mẫu che mật khẩu trong chuỗi kết nối và 10 ca kiểm thử (23/12/2026) | Kiểm thử tự động (652 đạt, 1 bỏ qua), `ruff`, `mypy`; đối chiếu số với tệp kết quả đã lưu; dựng lại PDF và xem các trang đã sửa; SAST-Genius đối chiếu với bản arXiv. **Thành viên chưa xác nhận phần này** |
| Trợ lý AI (DeepSeek Harness) | Rà soát, tích hợp kết quả phỏng vấn và sửa đồng bộ tài liệu, báo cáo, bài báo (18/12/2026) | Thành viên phụ trách rà soát lại từng số liệu với phiếu phỏng vấn gốc trước khi nộp |

## AI là đối tượng nghiên cứu (không phải công cụ soạn thảo)

- Claude Sonnet 5.5: nhận định cảnh báo ở công ty Z (đợt thử, hai đợt quét, so sánh bộ lọc v1 đến v4) và trên cảnh báo của bảy dự án mã nguồn mở (19/12/2026).
- DeepSeek: nhận định cảnh báo trên BenchmarkJava và mã nguồn mở.
- Claude Opus, Claude Sonnet: gán nhãn tham chiếu cho 121 cảnh báo và 50 ca kiểm trên mã nguồn mở. Không có người kiểm định, nên kết quả này chỉ để tham khảo.
- Hai tác tử AI gán thử 40 cảnh báo trên PR mã nguồn mở (O01–O40, ngày 19/12/2026), trước khi nhóm nhận phiếu của người gán. Kết quả lưu riêng trong kho phát triển, không dùng làm nhãn và không có trong số liệu nào của báo cáo hay bài báo. Theo xác nhận của nhóm trưởng ngày 20/12/2026, người gán không tham khảo kết quả này ([chi tiết](Experiments/protocols/pr-ma-nguon-mo.md#nhận-phiếu-gán-nhãn)).
- Nhãn cho 200 cảnh báo của công ty do hai người gán độc lập, không xem nhận định của mô hình.

## Tài khoản mô hình dùng trên mã công ty

Đợt thử trên PR, hai đợt quét ngày 13–14/12 và các lần chạy lại bộ lọc trên cảnh báo của công ty Z (19–22/12) gọi Claude bằng `claude -p` trên gói thuê bao, bằng tài khoản cá nhân của một thành viên nhóm. Kiểm tra ngày 23/12/2026: gói Claude Pro (người dùng cá nhân), đăng nhập qua claude.ai, không dùng khóa API. Theo [tài liệu Data usage của Claude Code](https://code.claude.com/docs/en/data-usage) (truy cập ngày 23/12/2026), với gói này, khi thiết lập cho phép dùng dữ liệu để cải thiện mô hình đang bật thì dữ liệu được dùng để huấn luyện và được lưu 5 năm; khi tắt thì được lưu 30 ngày. Trạng thái thiết lập tại thời điểm chạy **chưa được ghi lại**. Điều kiện D3 của [ADR 0020](Code/docs/adr/0020-gui-ma-cua-z-len-llm-cloud.md) (nhà cung cấp cam kết trong điều khoản API không dùng dữ liệu để huấn luyện) **chưa được đáp ứng**, vì dữ liệu không đi qua API. Giấy xác nhận ngày 22/12/2026 ghi công ty đồng ý gửi đoạn mã đã che giá trị bí mật tới dịch vụ mô hình của Anthropic và ghi các lần chạy lại bộ lọc đến hết ngày 20/12/2026; lần chạy v4 ngày 22/12 nằm ngoài khoảng đó.

## Cách kiểm tra chung

1. Nguồn của từng bảng, hình trong bài báo, kể cả phần không còn hoặc không công khai, được ghi theo [TRACEABILITY.md](Experiments/TRACEABILITY.md). Bảng dựng được từ dữ liệu trong kho chạy lại bằng `bang_dot_13_12.py` và `bang_pr_mo_19_12.py` trong `Experiments/evaluation_scripts/` và phải khớp các tệp trong [Experiments/tables/](Experiments/tables/).
2. Các trích dẫn về công trình khác được đối chiếu với PDF gốc khi có bản đặt trong [Reference/](Reference/); một số tài liệu trích dẫn không có PDF trong kho.
3. Kết quả phỏng vấn lập trình viên được đối chiếu với phiếu gốc (nhóm giữ nội bộ).
4. Trước khi nộp, thành viên phụ trách từng phần đọc lại, tính lại các số liệu thuộc phần mình và xác nhận bằng bảng dưới.

## Xác nhận của thành viên

Mỗi thành viên đã đọc, hiểu và chịu trách nhiệm phần việc ghi ở [CONTRIBUTIONS.md](CONTRIBUTIONS.md), kể cả phần có AI hỗ trợ. Cả bảy thành viên đã xác nhận phần của mình với nhóm trưởng; nhóm trưởng ghi lại ngày 20/12/2026.

| Thành viên | Phần tự kiểm tra | Ngày ghi nhận xác nhận |
|---|---|---|
| Đặng Văn Quang Hà | Bảng số liệu, hướng dẫn tái lập, hồ sơ nộp | 20/12/2026 |
| Trần Đức Tuấn Kiên | Mã ngữ cảnh, đường xử lý, chương 3 | 20/12/2026 |
| Nguyễn Quang Tri | Bộ kiểm thử, mô-đun gọi mô hình, chương 1–2 | 20/12/2026 |
| Nguyễn Hoàng Giang Anh | Nhãn, chương 4, 6, 7, bản DOCX | 20/12/2026 |
| Vũ Đình Minh | Ca bỏ sót, chi phí, hồ sơ doanh nghiệp, bài báo | 20/12/2026 |
| Lê Quỳnh Lan | Phỏng vấn, AS-IS/TO-BE, chương 5 | 20/12/2026 |
| Nguyễn Hoàng Sơn | Chế độ live/replay, nghiên cứu liên quan, LaTeX | 20/12/2026 |
