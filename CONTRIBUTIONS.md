# Phân công công việc nhóm M7

Bảng dưới ghi **phân công** và sản phẩm kèm đường dẫn tới thư mục hoặc tệp cụ thể. Công ty đã cấp giấy xác nhận cập nhật ngày 22/12/2026. Đã có kết quả phỏng vấn 5 lập trình viên ngày 15/12/2026.

**Về commit.** Nhóm trưởng đại diện nhóm commit bản nộp (nhánh `main` và `release/final`), vì kho nộp bài được dựng lại từ kho phát triển của nhóm. Vì vậy commit không thể hiện đóng góp từng người; phần việc được dẫn bằng tệp và mục báo cáo trong bảng, và mỗi thành viên giải thích phần của mình khi bảo vệ. Số commit của từng người ở kho phát triển nằm trong bảng [cuối tệp](#theo-lịch-sử-commit-của-kho-phát-triển).

## Theo từng thành viên

| Thành viên | Phần việc | Sản phẩm | Đường dẫn | Xác nhận | Chữ ký |
|---|---|---|---|---|---|
| Đặng Văn Quang Hà (nhóm trưởng) | Bộ luật Semgrep khóa bằng mã băm; triển khai Jenkins; tính kappa và đối chiếu nhãn người; thống kê kết quả thực nghiệm và đóng gói tái lập; làm slide bảo vệ; tổng hợp, kiểm tra bảo mật, tạo tag và nộp bài | Mã quét và triển khai, bảng số liệu, hướng dẫn tái lập, slide, bản nộp | [fetch_semgrep_rules.py](Code/scripts/fetch_semgrep_rules.py), [deploy/jenkins/](Code/deploy/jenkins/), [sheet_kappa.py](Code/src/pr_triage/evaluation/sheet_kappa.py), [model_vs_human.py](Code/src/pr_triage/evaluation/model_vs_human.py), [bang_dot_13_12.py](Experiments/evaluation_scripts/bang_dot_13_12.py), [TRACEABILITY.md](Experiments/TRACEABILITY.md), [RUNS.md](Experiments/protocols/RUNS.md), [REPRODUCE.md](REPRODUCE.md), [Presentation/Final/](Presentation/Final/), [README.md](README.md), [AI_USAGE.md](AI_USAGE.md), [REVIEW_RESPONSE.md](REVIEW_RESPONSE.md) | Đã hoàn thành nhiệm vụ được giao | Hà,<br>Đặng Văn Quang Hà |
| Trần Đức Tuấn Kiên | Thuộc nhóm phụ trách pipeline (cùng Tri, Sơn): viết bộ lỗi gieo CWE-89, chạy và ghi kết quả A, B, C trên các repo Java; gán nhãn cảnh báo; viết phần giải pháp trong báo cáo | Bộ lỗi gieo và hồ sơ chạy (ở kho phát triển, không có trong bản nộp); chương 3 | chương 3 của [báo cáo](Report/Bao_cao_tieu_luan.pdf) | Đã xác nhận qua nhóm chat của nhóm ngày 24/12/2026 |  |
| Nguyễn Quang Tri | Thuộc nhóm phụ trách pipeline (cùng Kiên, Sơn): thiết kế kiến trúc và viết phần lớn mã của công cụ (luồng xử lý, ngữ cảnh cách B và C, gọi mô hình, bình luận, GitHub App, Gitea, GitLab, Bitbucket); bộ kiểm thử; viết phần giới thiệu và tổng quan trong báo cáo | Mã nguồn, hồ sơ thiết kế, bộ kiểm thử, chương 1–2 | [pipeline/](Code/src/pr_triage/pipeline/), [context/](Code/src/pr_triage/context/), [llm/](Code/src/pr_triage/llm/), [bot/](Code/src/pr_triage/bot/), [scm/](Code/src/pr_triage/scm/), [app/](Code/src/pr_triage/app/), [architecture.md](Code/docs/architecture.md), [adr/](Code/docs/adr/), [Code/tests/](Code/tests/), chương 1–2 của [báo cáo](Report/Bao_cao_tieu_luan.pdf) | Đã xác nhận qua nhóm chat của nhóm ngày 24/12/2026 |  |
| Nguyễn Hoàng Giang Anh | Gán nhãn cảnh báo; viết phương pháp đánh giá, kết quả, kết luận trong báo cáo và xuất bản DOCX | Tệp nhận định đã ẩn danh, chương 4, 6, 7 | [canh-bao-an-danh.tsv](Experiments/raw_results/2026-12-13/canh-bao-an-danh.tsv), [Experiments/README.md](Experiments/README.md), chương 4, 6, 7 của [báo cáo](Report/Bao_cao_tieu_luan.pdf), [bản DOCX](Report/Bao_cao_tieu_luan.docx) | Đã hoàn thành nhiệm vụ được giao | Giang Anh,<br>Nguyễn Hoàng Giang Anh |
| Vũ Đình Minh | Đợt đánh giá mã nguồn mở ngày 18/11 và khóa cấu hình; phân tích ca bỏ sót; tính chi phí; viết phương pháp và kết quả trong bài báo | Hồ sơ đánh giá 18/11, phân tích ca bỏ sót, số liệu chi phí, bài báo | [hồ sơ 18/11](Code/docs/test-records/2026-11-18/), [ADR 0015](Code/docs/adr/0015-danh-gia-ma-nguon-mo-nhan-ai.md), [0016](Code/docs/adr/0016-quet-moc-lich-su-tach-tap-theo-repo.md), [0017](Code/docs/adr/0017-kiem-dinh-bang-subagent-thay-nguoi.md), mục phân tích ca bỏ sót trong [báo cáo](Report/Bao_cao_tieu_luan.pdf) (6.2.3), [Evaluation/](Industrial_Evaluation/Evaluation/README.md), [Paper/LaTeX/main-short.tex](Paper/LaTeX/main-short.tex) | Đã hoàn thành nhiệm vụ được giao; đã xác nhận lại dòng mới qua nhóm chat của nhóm ngày 24/12/2026 | Minh,<br>Vũ Đình Minh |
| Lê Quỳnh Lan | Xin xác nhận của công ty Z; phỏng vấn 5 lập trình viên ngày 15/12/2026; mô tả AS-IS/TO-BE và phần triển khai; thiết kế và viết bộ lọc v3, v4 (thử nghiệm, không thuộc bản nộp) | Giấy xác nhận, kết quả phỏng vấn, hồ sơ doanh nghiệp, chương 5; mã v3, v4 ở nhánh riêng | [Confirmation/](Industrial_Evaluation/Confirmation/README.md), [Survey/README.md](Industrial_Evaluation/Survey/README.md), [phieu-phong-van.md](Industrial_Evaluation/Survey/phieu-phong-van.md), [AS-IS](Industrial_Evaluation/AS-IS/README.md), [TO-BE](Industrial_Evaluation/TO-BE/README.md), chương 5 của [báo cáo](Report/Bao_cao_tieu_luan.pdf); nhánh `fix/v3-unknown-and-wrong-verdicts` (commit [87d4590](https://github.com/QuangHa0110/it5440-nhomM7-03tt/commit/87d45904a86934fde47a6b31ea145fcb2ea95b58)) và `feat/v4-code-cai-thien` (commit [32f1733](https://github.com/QuangHa0110/it5440-nhomM7-03tt/commit/32f17336bca57de204b5e7d6013887f329569747)) | Đã hoàn thành nhiệm vụ được giao | Lan,<br>Lê Quỳnh Lan |
| Nguyễn Hoàng Sơn | Thuộc nhóm phụ trách pipeline (cùng Tri, Kiên): chế độ live/replay, chạy A, B, C trên repo Java mã nguồn mở và repo Java nhóm tự tạo, viết chương trình chấm cho repo tự tạo; khảo sát tài liệu; viết nghiên cứu liên quan và biên tập LaTeX cho bài báo | Mã live/replay, bài báo; chương trình chấm và hồ sơ chạy ở kho phát triển, không có trong bản nộp | [client.py](Code/src/pr_triage/llm/client.py) (`ReplayClient`), [cache.py](Code/src/pr_triage/llm/cache.py), [test_replay.py](Code/tests/llm/test_replay.py), [Paper/LaTeX/](Paper/LaTeX/) | Đã xác nhận qua nhóm chat của nhóm ngày 24/12/2026 |  |

## Việc chung cả nhóm

| Phần việc | Sản phẩm | Đường dẫn |
|---|---|---|
| Đọc tài liệu, xác định bài toán và câu hỏi nghiên cứu, đề xuất nghiên cứu tiếp | Tổng quan, đề xuất nghiên cứu | [Reference/](Reference/), [Research/](Research/) |
| Cài thử công cụ, chạy kịch bản, chuẩn bị demo | Hướng dẫn cài đặt và sử dụng | [INSTALL.md](INSTALL.md), [USAGE.md](USAGE.md) |

## Theo lịch sử commit của kho phát triển

Kho phát triển: <https://github.com/QuangHa0110/it5440-nhom7-3tt>. Đếm trên mọi nhánh từ 05/11 đến 16/12/2026, không tính commit gộp và commit tự động. Commit không thể hiện việc gán nhãn, phỏng vấn, làm việc với công ty và phần báo cáo do người khác commit hộ; các phần đó ghi theo khai báo của từng người.

| Thành viên | Tài khoản GitHub | Tên hiện trên commit | Số commit | Nội dung chính |
|---|---|---|---|---|
| Nguyễn Quang Tri | `Trinq2003` | `Trinq2003` | 51 | Kiến trúc, phần lớn ADR và mã công cụ, kiểm thử, một phần thực nghiệm |
| Nguyễn Hoàng Sơn | `hotamago` | `Son`, `sonnh95` | 34 | Khảo sát tài liệu, chạy thực nghiệm, chương trình chấm trên repo tự tạo |
| Đặng Văn Quang Hà | `QuangHa0110` | `hadvq`, `Quang Hà` | 33 | Bộ luật Semgrep, Jenkins, tổng hợp số liệu, đối chiếu nhãn người, khung báo cáo |
| Vũ Đình Minh | `vudinhminh08` | `vudinhminh08` | 20 | Đánh giá mã nguồn mở 18/11, khóa cấu hình, bài báo |
| Nguyễn Hoàng Giang Anh | `FoldedChair` | `FoldedChair`, `angh` | 10 | Báo cáo tiểu luận |
| Trần Đức Tuấn Kiên | `KienTranDSAI` | `Tran Duc Tuan Kien` | 6 | Bộ lỗi gieo CWE-89, hồ sơ chạy A, B, C |
| Lê Quỳnh Lan | `Lequynhlan` | Không có commit ở kho phát triển | 0 | Phần việc không nằm trong kho phát triển; mã v3, v4 ở nhánh riêng của kho nộp bài |
