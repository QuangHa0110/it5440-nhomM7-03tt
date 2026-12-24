# Phân công công việc nhóm M7

Bảng dưới ghi **phân công** và sản phẩm kèm đường dẫn tới thư mục hoặc tệp cụ thể. Công ty đã cấp giấy xác nhận cập nhật ngày 22/12/2026. Đã có kết quả phỏng vấn 5 lập trình viên ngày 15/12/2026.

**Về commit.** Nhóm trưởng đại diện nhóm commit bản nộp (nhánh `main` và `release/final`), vì kho nộp bài được dựng lại từ kho phát triển của nhóm. Vì vậy commit không thể hiện đóng góp từng người; phần việc được dẫn bằng tệp và mục báo cáo trong bảng, và mỗi thành viên giải thích phần của mình khi bảo vệ. Nhóm sẽ bổ sung commit theo từng người nếu thầy yêu cầu.

## Theo từng thành viên

| Thành viên | Phần việc | Sản phẩm | Đường dẫn | Xác nhận | Chữ ký |
|---|---|---|---|---|---|
| Đặng Văn Quang Hà (nhóm trưởng) | Thống kê kết quả thực nghiệm và đóng gói tái lập; làm slide bảo vệ; tổng hợp, kiểm tra bảo mật, tạo tag và nộp bài | Bảng số liệu, hướng dẫn tái lập, slide, bản nộp | [bang_dot_13_12.py](Experiments/evaluation_scripts/bang_dot_13_12.py), [TRACEABILITY.md](Experiments/TRACEABILITY.md), [RUNS.md](Experiments/protocols/RUNS.md), [REPRODUCE.md](REPRODUCE.md), [Presentation/Final/](Presentation/Final/), [README.md](README.md), [AI_USAGE.md](AI_USAGE.md), [REVIEW_RESPONSE.md](REVIEW_RESPONSE.md) | Đã hoàn thành nhiệm vụ được giao | Hà,<br>Đặng Văn Quang Hà |
| Trần Đức Tuấn Kiên | Kiến trúc và luồng xử lý của công cụ; gán nhãn cảnh báo; viết phần giải pháp trong báo cáo | Mã nguồn, chương 3 | [pipeline/](Code/src/pr_triage/pipeline/), [architecture.md](Code/docs/architecture.md), chương 3 của [báo cáo](Report/Bao_cao_tieu_luan.pdf) | Đã hoàn thành nhiệm vụ được giao | Kiên,<br>Trần Đức Tuấn Kiên |
| Nguyễn Quang Tri | Phần phân tích ngữ cảnh của công cụ (cách B và C); bộ kiểm thử và ghi cấu hình mô hình; viết phần giới thiệu và tổng quan trong báo cáo | Mã phân tích ngữ cảnh, bộ kiểm thử, chương 1–2 | [context/](Code/src/pr_triage/context/) (`dataflow.py`, `symbols.py`, `snippet.py`, `bundle.py`), [Code/tests/](Code/tests/), [llm/](Code/src/pr_triage/llm/) (`client.py`, `config.py`, `budget.py`, `redact.py`), [ben-thu-ba-va-mo-hinh.md](Code/docs/ben-thu-ba-va-mo-hinh.md), chương 1–2 của [báo cáo](Report/Bao_cao_tieu_luan.pdf) |  |  |
| Nguyễn Hoàng Giang Anh | Gán nhãn cảnh báo; viết phương pháp đánh giá, kết quả, kết luận trong báo cáo và xuất bản DOCX | Tệp nhận định đã ẩn danh, chương 4, 6, 7 | [canh-bao-an-danh.tsv](Experiments/raw_results/2026-12-13/canh-bao-an-danh.tsv), [Experiments/README.md](Experiments/README.md), chương 4, 6, 7 của [báo cáo](Report/Bao_cao_tieu_luan.pdf), [bản DOCX](Report/Bao_cao_tieu_luan.docx) | Đã hoàn thành nhiệm vụ được giao | Giang Anh,<br>Nguyễn Hoàng Giang Anh |
| Vũ Đình Minh | Phân tích ca bỏ sót; tính chi phí; viết phương pháp và kết quả trong bài báo | Phân tích ca bỏ sót, số liệu chi phí, bài báo | mục phân tích ca bỏ sót trong [báo cáo](Report/Bao_cao_tieu_luan.pdf) (6.2.3), [Evaluation/](Industrial_Evaluation/Evaluation/README.md), [Paper/LaTeX/main-short.tex](Paper/LaTeX/main-short.tex) | Đã hoàn thành nhiệm vụ được giao | Minh,<br>Vũ Đình Minh |
| Lê Quỳnh Lan | Xin xác nhận của công ty Z; phỏng vấn 5 lập trình viên ngày 15/12/2026; mô tả AS-IS/TO-BE và phần triển khai; thiết kế và viết bộ lọc v3, v4 (thử nghiệm, không thuộc bản nộp) | Giấy xác nhận, kết quả phỏng vấn, hồ sơ doanh nghiệp, chương 5; mã v3, v4 ở nhánh riêng | [Confirmation/](Industrial_Evaluation/Confirmation/README.md), [Survey/README.md](Industrial_Evaluation/Survey/README.md), [phieu-phong-van.md](Industrial_Evaluation/Survey/phieu-phong-van.md), [AS-IS](Industrial_Evaluation/AS-IS/README.md), [TO-BE](Industrial_Evaluation/TO-BE/README.md), chương 5 của [báo cáo](Report/Bao_cao_tieu_luan.pdf); nhánh `fix/v3-unknown-and-wrong-verdicts` (commit [87d4590](https://github.com/QuangHa0110/it5440-nhomM7-03tt/commit/87d45904a86934fde47a6b31ea145fcb2ea95b58)) và `feat/v4-code-cai-thien` (commit [32f1733](https://github.com/QuangHa0110/it5440-nhomM7-03tt/commit/32f17336bca57de204b5e7d6013887f329569747)) | Đã hoàn thành nhiệm vụ được giao | Lan,<br>Lê Quỳnh Lan |
| Nguyễn Hoàng Sơn | Chế độ live/replay; viết nghiên cứu liên quan và biên tập LaTeX cho bài báo | Mã nguồn, bài báo | [client.py](Code/src/pr_triage/llm/client.py) (`ReplayClient`), [cache.py](Code/src/pr_triage/llm/cache.py), [test_replay.py](Code/tests/llm/test_replay.py), [Paper/LaTeX/](Paper/LaTeX/) |  |  |

## Việc chung cả nhóm

| Phần việc | Sản phẩm | Đường dẫn |
|---|---|---|
| Đọc tài liệu, xác định bài toán và câu hỏi nghiên cứu, đề xuất nghiên cứu tiếp | Tổng quan, đề xuất nghiên cứu | [Reference/](Reference/), [Research/](Research/) |
| Cài thử công cụ, chạy kịch bản, chuẩn bị demo | Hướng dẫn cài đặt và sử dụng | [INSTALL.md](INSTALL.md), [USAGE.md](USAGE.md) |
