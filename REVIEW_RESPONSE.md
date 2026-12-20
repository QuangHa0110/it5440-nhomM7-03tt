# Giải trình góp ý

Nguồn: bản "Đánh giá lần 2" của giảng viên ngày 15/12/2026 (gồm cả các góp ý lần 1 còn lại). Cập nhật ngày 20/12/2026. Cột minh chứng ghi tệp hoặc mục; các thay đổi ngày 18–20/12 nằm trong các commit từ `620d63d` đến commit gắn tag `IT5440-R3-20261220`.

| Nhận xét | Nội dung đã xử lý | Minh chứng hoặc commit | Trạng thái |
|---|---|---|---|
| Chưa có nhãn người cho cảnh báo của công ty, kể cả 17 cảnh báo đợt thử | Hai người gán 200 cảnh báo của hai đợt quét kho, kappa 0,90 và 0,88. 17 cảnh báo đợt thử không gán được vì dữ liệu gốc không còn; đợt này được trình bày là khảo sát ban đầu. Hai người đã gán thêm 35 cảnh báo mã nguồn mở, trong đó 15 trên PR; kappa 0,29; 8 ca lệch do nhóm trưởng phân xử ngày 20/12, không mù, nên kết quả chỉ là thăm dò | Chương 6 báo cáo; `Code/src/pr_triage/evaluation/model_vs_human.py` | Một phần |
| Bỏ chạy lại PR cũ nên H3 mất mốc, 82% không có gì để so | Công ty vẫn không có mốc. Thêm mốc tham khảo không có bot từ 165 PR của bảy dự án mở: 28/94 biến mất (30%, 15–49%); nêu rõ không dùng để kiểm định H3 | Mục 4.1.5, 6.3; `Experiments/raw_results/2026-12-19-pr-mo/` | Một phần |
| Chưa phỏng vấn, khảo sát; thiếu cách lập trình viên đang xử lý | Phỏng vấn trực tiếp 5 lập trình viên ngày 15/12/2026; chưa khảo sát mẫu lớn hơn; chưa có số liệu về cách công ty rà soát ngoài lời kể của 5 người | Mục 6.3.2, Bảng 6.12; `Industrial_Evaluation/Survey/` | Một phần |
| Client `claude -p` không có trong kho | Kho có client `claude -p` viết ngày 19/12, kèm kiểm thử và nhận định demo để replay. Đây không phải bản đã dùng ở công ty, bản đó không còn | `Code/src/pr_triage/llm/claude_cli.py`, `Code/demo/llm-cache/` | Một phần |
| Chưa có tag `eval-freeze-2` cho cấu hình ở công ty | Chưa tạo: hồ sơ cấu hình đợt công ty không đầy đủ nên không có bản cấu hình chính xác để gắn tag | `Experiments/raw_results/2026-12-13/README.md` | Chưa xử lý |
| TD-5 còn mở: một container giữ token ghi, khóa LLM và chạy mã PR | Chưa tách quyền trong pipeline Jenkins; cần làm trước khi mở rộng ra ngoài đợt thử | `Code/docs/adr/0018-hai-duong-kich-hoat-mot-loi-moi-repo-mot-duong.md` | Chưa xử lý |
| ADR 0015–0017 và runbook nằm ngoài kho | Đưa ba ADR vào kho (khôi phục từ lịch sử git); runbook vẫn ngoài kho | `Code/docs/adr/0015`–`0017` | Một phần |
| Kho không có tệp tổng hợp của đợt thử và đợt quét 13/12 | Thêm dữ liệu ẩn danh đợt 13/12 và chương trình tính lại. Đợt thử và đợt 14/12 chưa có | `Experiments/raw_results/`, `Experiments/evaluation_scripts/` | Một phần |
| Đợt 13/12 không rõ tên mô hình, bán kính B, thời hạn trích của C, R05 và R07 | Ghi rõ là chưa được xác nhận. Tìm ra và sửa một lỗi hiệu năng có thể gây 25 ca hết thời gian của C; C đã sửa mới chạy lại trên mã công ty ở vai trò bước hai sau B | `Experiments/raw_results/2026-12-13/README.md`; mục 6.2.6 | Một phần |
| Đợt quét 13/12: ai chạy, nhóm nhận được tệp gì | Báo cáo ghi nhóm tự quét và chạy B, C qua `claude -p`; chưa ghi tên người chạy. Đã đưa tệp nhận định ẩn danh vào kho; nhật ký chạy không có | Mục 4.1.2; `Experiments/raw_results/2026-12-13/` | Một phần |
| Văn bản đồng ý của công ty có nêu đúng nhà cung cấp LLM không | Chưa đối chiếu và ghi lại; kho không kèm văn bản này | — | Chưa xử lý |
| Chưa nói gói Claude có cam kết không dùng dữ liệu để huấn luyện (ADR 0020 D3) | Chưa kiểm tra và ghi lại thiết lập của tài khoản đã dùng | — | Chưa xử lý |
| Ngưỡng 50%, 10%, 15 phút chưa có căn cứ từ công ty | Ghi là đề cương đề xuất | Chương 4 | Chưa xử lý |
| Chưa tính cỡ mẫu cần cho TP-loss ≤ 10% | Với nhãn mới, loại nhầm 1/107, khoảng Wilson 0,2–5,1% (chưa tính cụm kho). Đã tính cỡ mẫu: cần 35, 53, 69 ca Thật khi loại nhầm 0, 1, 2 ca. Giao thức dự kiến sửa ngày 20/12: đặt theo số ca Thật, mục tiêu 113, tối thiểu 35 | Chương 4, mục Thống kê; chương 6, đoạn Mức loại nhầm; `Experiments/evaluation_scripts/tinh_lai_thong_ke.py` | Đã xử lý |
| Khai báo AI và phân công chỉ một câu chung | Thêm khai báo công cụ và cách kiểm tra, bảng phân công theo họ tên kèm tệp cụ thể. Bảy thành viên đã xác nhận phần của mình (nhóm trưởng ghi lại ngày 20/12). Còn thiếu: chưa có commit theo từng người | `AI_USAGE.md`, `CONTRIBUTIONS.md`, phụ lục phân công | Một phần |
| Cách tìm tài liệu chưa có hệ thống (chuỗi truy vấn, cơ sở dữ liệu, số bài qua từng bước) | Ghi ngày, hướng tìm, từ khóa. Ngày 20/12 tìm bổ sung trên arXiv, có chuỗi truy vấn và số bài qua từng bước (123 bài, giữ 9). Mới một nguồn, chưa có hai người sàng lọc, nên vẫn không phải tổng quan có hệ thống | Mục 2.2.4; `Reference/Literature_Review/tim-bo-sung-2026-12-20.md` | Một phần |
| Danh mục tham khảo ít; [1], [2], [18] chưa có bản đọc | Danh mục báo cáo tăng từ 18 lên 34 mục; chưa bổ sung bản đọc còn thiếu | `Reference/references.bib` | Một phần |
| Công cụ thương mại mới có hai sản phẩm; chưa trả lời vì sao công ty không mua sẵn | Thêm Copilot Autofix, Snyk Agent Fix và lý do tự xây; chưa chạy thử hay so chi phí | Mục 2.2.3 | Một phần |
| Hiện trạng ở RQ1 còn ngắn, không có số liệu về cách công ty rà soát | Thêm mô tả cách rà soát hiện nay từ 5 cuộc phỏng vấn (thời gian, danh sách kiểm); chưa có số liệu của công ty | Mục 5.1 | Một phần |
| Không nêu cách chọn 3 kho đợt thử và 10 kho đợt quét | Các kho do công ty chỉ định (nhóm trưởng ghi lại ngày 20/12), không phải mẫu ngẫu nhiên. Lý do công ty chọn từng kho không được ghi lại | Phần nguy cơ của báo cáo (chương 6) và bài báo; `Experiments/datasets/README.md`, `Industrial_Evaluation/Pilot/` | Một phần |
| AS-IS/TO-BE chưa theo vai trò | Thêm bảng theo bốn vai trò; vai trò trưởng nhóm trước đợt thử chưa khảo sát | Chương 5; `Industrial_Evaluation/AS-IS/`, `TO-BE/` | Một phần |
| Báo sai hiệu dụng gộp “bị nói báo nhầm” với “bị bỏ qua” | Ghi riêng hai thành phần kèm khoảng tin cậy (12% và 6%), nêu rõ chỉ số gộp | Bảng RQ3 chương 6 | Đã xử lý |
| Slide lần 3 ghi “không dùng AI” không nêu ngoại lệ; còn chữ “được sửa” | Giữ slide tiến độ để đối chiếu, thêm đính chính; slide bảo vệ ghi rõ nhãn mã nguồn mở do AI gán và dùng chữ “biến mất” | `Presentation/README.md`, `Presentation/Final/` | Đã xử lý |
| Chi phí tiền mỗi PR chưa đo (nên dùng API có đếm token) | Ở công ty vẫn chưa tách được khỏi gói thuê bao. Đo trên mã nguồn mở với cùng mô hình: 0,007–0,023 USD cho mỗi cảnh báo trong một lượt chạy, theo giá niêm yết | Bảng 6.9 | Một phần |
| Cần đánh giá bằng văn bản của công ty về hiệu quả | Chưa có xác nhận cập nhật | `Industrial_Evaluation/Confirmation/` | Chưa xử lý |
| Giấy xác nhận 26/11 ký trước khi có số liệu, không có trong kho | Như trên; văn bản mật sẽ không đưa lên kho công khai | `Industrial_Evaluation/Confirmation/` | Chưa xử lý |
| Không nhắc riêng ca demo 06 (mô hình giữ cảnh báo sai) | Thêm đoạn về mô hình nhỏ và ca ép kiểu số nguyên | Chương 6, phần nguy cơ | Đã xử lý |
| 45 PR tổng hợp được tạo ở đâu, công ty có cho phép không | Tạo trên kho thật của công ty Z và được công ty cho phép, theo nhóm trưởng (ghi lại ngày 20/12). Người cho phép, hình thức và ngày chưa được ghi lại; chưa ghi các PR này đã đóng chưa | `Experiments/raw_results/2026-12-13/README.md` | Một phần |
| Secret và cảnh báo mức cao đã bàn giao cho công ty chưa | Chưa có ghi nhận bàn giao; nhóm cần làm việc với công ty | — | Chưa xử lý |
| Che secret có thể làm tăng tỉ lệ “chưa rõ” | Đối chiếu nhóm secret với nhóm khác (B 27/38 và 31/61); sửa câu khẳng định quá; chưa đọc được trường `missing`. Bản v2 mô tả giá trị bị che: trên 28 cảnh báo CWE-798, kết luận đúng tăng từ 16 lên 25 (thăm dò); chưa xử lý riêng cảnh báo JWT | Chương 6, đoạn nhãn “chưa rõ” và mục 6.2.7; bài báo | Một phần |
| Bài báo ghi `likely_true`, tiểu luận ghi "giữ mở theo nhận định" cho cùng số 14 và 15 | Thống nhất ghi `likely_true` ở cả hai nơi: 17 cảnh báo không có ca nào bị thu gọn, phần còn lại là chưa rõ hoặc lỗi | Mục 6.2.1 báo cáo; phần kết quả bài báo | Đã xử lý |
| Ba tên luật còn thiếu; chưa đối chiếu 14 bản sửa | Giữ chữ “biến mất” và nêu chưa đối chiếu | Chương 6 | Chưa xử lý |

| Sản phẩm | Đường dẫn |
|---|---|
| Báo cáo tiểu luận và slide | `Report/`, `Presentation/` |
| Giải trình và đề xuất nghiên cứu | `REVIEW_RESPONSE.md`, `Research/` |
