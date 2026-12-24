# Giải trình góp ý

## Góp ý lần 3 (dựa trên gói nộp ngày 20/12/2026)

Cập nhật ngày 23/12/2026.

| Nhận xét | Nội dung đã xử lý | Minh chứng | Trạng thái |
|---|---|---|---|
| Các tệp `pr-NNN.json` của đợt 13–14/12 còn hay mất | Đã bỏ khẳng định "không được lưu", "không còn" ở ba chỗ, thay bằng "chưa đối chiếu". Chưa tìm lại được tệp có nhận định của mô hình. Mô hình (Claude Sonnet 5.5) và prompt v1 của đợt 13/12 ghi theo lượt chạy khô ngày 12/12 | Mục 6.2.3 báo cáo; phần Missed cases của bài báo | Một phần |
| Nhà cung cấp LLM và gói dịch vụ không dùng dữ liệu để huấn luyện | Giấy 22/12 nêu đúng nhà cung cấp. Nhóm dùng gói cá nhân; thiết lập huấn luyện đang tắt khi kiểm tra ngày 23/12/2026, thời gian lưu 30 ngày. Không có ghi nhận về thiết lập tại thời điểm chạy | Mục 3.6, 5.5; `AI_USAGE.md` | Một phần |
| Bàn giao secret cho công ty; 45 PR tổng hợp đã đóng chưa | Kết quả quét, gồm cảnh báo mức cao và secret, đã bàn giao cho công ty ngày 22/12/2026 theo giấy xác nhận cùng ngày; giấy không nêu số lượng. 45 PR đã đóng, theo ghi nhận của nhóm ngày 23/12/2026; chưa có ngày đóng | Bàn giao: Mục 5.5, Bảng 5.4 báo cáo. Việc đóng 45 PR: chưa có minh chứng trong kho | Một phần |
| `CONTRIBUTIONS.md` chưa khớp ADR; bảng tài khoản GitHub; quyền xem kho gốc | Đã sửa phân công theo lịch sử commit, thêm bảng tài khoản GitHub và link kho phát triển. Cả bảy thành viên đã xác nhận, trong đó Kiên, Tri, Sơn, Minh xác nhận qua nhóm chat ngày 24/12 | `CONTRIBUTIONS.md`, `AI_USAGE.md`, Phụ lục F | Một phần |
| Thiếu SAST-Genius | Bài này có trong lần tìm ngày 20/12 nhưng bị loại sau khi đọc tóm tắt. Đã đưa lại vào tổng quan và nêu ba điểm khác | Mục 2.2.1, Bảng 2.3, [35]; Related Work của bài báo | Đã xử lý |
| Chưa có tóm tắt; trang cam kết thiếu ngày và chữ ký | Thêm trang tóm tắt. Trang cam kết đã có ngày và chữ ký của nhóm trưởng (24/12) | Trang i, ii báo cáo | Đã xử lý |
| 14/17 cảnh báo biến mất không phải tác dụng của bộ lọc | Thêm câu làm rõ | Bảng 1.1, Mục 7.1; kết luận bài báo; slide 10, 12 | Đã xử lý |
| Giấy 26/11 có trước hai đợt quét; các lần đồng ý sau cần văn bản | Công ty cấp giấy xác nhận ngày 22/12/2026 | Mục 5.5, Bảng 5.4, Phụ lục D | Đã xử lý |
| κ 0,90 và 0,88 cần đặt cạnh κ 0,29 | Thêm đoạn so hai đợt; nêu công ty chưa rà lại nhãn | Mục 6.2.3; phần Human labels của bài báo | Đã xử lý |
| Mỗi người thấy 3 đến 16 bình luận trong khi chỉ có 11 PR có cảnh báo | Cần người phỏng vấn giải thích | Mục 6.3.2 | Chưa xử lý |
| Ngưỡng 50%, 10%, 15 phút | Ghi rằng công ty chưa cho biết mức chấp nhận được | Mục 4.2.6; phần Discussion của bài báo | Đã xử lý |
| `INSTALL.md` thiếu Linux; `USAGE.md` thiếu mã thoát | Đã thêm cả hai | `INSTALL.md`, `USAGE.md` | Đã xử lý |
| ADR dẫn tới mã nợ kỹ thuật không còn trong gói | Đưa lại sổ nợ kỹ thuật | `Code/docs/so-no-ky-thuat.md` | Đã xử lý |
| Bộ che bỏ qua mật khẩu trong chuỗi kết nối | Đã thử lại, đúng là không che; chưa sửa mã, ghi là lỗi đã biết và việc cần làm | Mục 6.6, 7.2 | Chưa xử lý |
| Không gộp bộ lọc v3 vào bản cuối, vì chưa đo độ đúng | Bản nộp không có mã, dữ liệu hay số đo của v3 và v4; hai bản này chỉ được nhắc ở hướng phát triển. Nhóm đã đo thăm dò hai bản này trên chính tập dùng để phân tích, nên không đưa số vào bản nộp; cần đo trên một tập cảnh báo mới có nhãn | Mục 7.2 báo cáo; kết luận bài báo | Đã xử lý |

## Góp ý lần 1 và lần 2

Nguồn: bản "Đánh giá lần 2" của giảng viên ngày 15/12/2026 (gồm cả các góp ý lần 1 còn lại). Cập nhật ngày 20/12/2026; ngày 23/12 bổ sung giấy xác nhận 22/12 và dòng về ngưỡng. Cột minh chứng ghi tệp hoặc mục; các thay đổi ngày 18–20/12 nằm trong các commit từ `620d63d` đến commit gắn tag `IT5440-R3-20261220`.

| Nhận xét | Nội dung đã xử lý | Minh chứng hoặc commit | Trạng thái |
|---|---|---|---|
| Chưa có nhãn người cho cảnh báo của công ty, kể cả 17 cảnh báo đợt thử | Hai người gán 200 cảnh báo của hai đợt quét kho, kappa 0,90 và 0,88. 17 cảnh báo đợt thử không gán được vì nhóm hiện không có dữ liệu gốc; đợt này được trình bày là khảo sát ban đầu. Hai người đã gán thêm 35 cảnh báo mã nguồn mở, trong đó 15 trên PR; kappa 0,29; 8 ca lệch do nhóm trưởng phân xử ngày 20/12, không mù, nên kết quả chỉ là thăm dò | Chương 6 báo cáo; `Code/src/pr_triage/evaluation/model_vs_human.py` | Một phần |
| Bỏ chạy lại PR cũ nên H3 mất mốc, 82% không có gì để so | Công ty vẫn không có mốc. Thêm mốc tham khảo không có bot từ 165 PR của bảy dự án mở: 28/94 biến mất (30%, 15–49%); nêu rõ không dùng để kiểm định H3 | Mục 4.1.5, 6.3; `Experiments/raw_results/2026-12-19-pr-mo/` | Một phần |
| Chưa phỏng vấn, khảo sát; thiếu cách lập trình viên đang xử lý | Phỏng vấn trực tiếp 5 lập trình viên ngày 15/12/2026; chưa khảo sát mẫu lớn hơn; chưa có số liệu về cách công ty rà soát ngoài lời kể của 5 người | Mục 6.3.2, Bảng 6.12; `Industrial_Evaluation/Survey/` | Một phần |
| Client `claude -p` không có trong kho | Kho có client `claude -p` viết ngày 19/12, kèm kiểm thử và nhận định demo để replay. Đây không phải bản đã dùng ở công ty, bản đó không còn | `Code/src/pr_triage/llm/claude_cli.py`, `Code/demo/llm-cache/` | Một phần |
| Chưa có tag `eval-freeze-2` cho cấu hình ở công ty | Chưa tạo: hồ sơ cấu hình đợt công ty không đầy đủ nên không có bản cấu hình chính xác để gắn tag | `Experiments/raw_results/2026-12-13/README.md` | Chưa xử lý |
| TD-5 còn mở: một container giữ token ghi, khóa LLM và chạy mã PR | Chưa tách quyền trong pipeline Jenkins; cần làm trước khi mở rộng ra ngoài đợt thử | `Code/docs/adr/0018-hai-duong-kich-hoat-mot-loi-moi-repo-mot-duong.md` | Chưa xử lý |
| ADR 0015–0017 và runbook nằm ngoài kho | Đưa ba ADR vào kho (khôi phục từ lịch sử git); runbook vẫn ngoài kho | `Code/docs/adr/0015`–`0017` | Một phần |
| Kho không có tệp tổng hợp của đợt thử và đợt quét 13/12 | Thêm dữ liệu ẩn danh đợt 13/12 và chương trình tính lại. Đợt thử và đợt 14/12 chưa có | `Experiments/raw_results/`, `Experiments/evaluation_scripts/` | Một phần |
| Đợt 13/12 không rõ tên mô hình, bán kính B, thời hạn trích của C, R05 và R07 | Lượt chạy khô ngày 12/12, khớp đủ 99 cảnh báo, đặt Claude Sonnet 5.5, prompt v1, B 40 dòng, thời hạn của C khoảng 5 giây; R05 và R07 đã quét, không có cảnh báo. Không có nhật ký của chính đợt 13/12. Tìm ra và sửa một lỗi hiệu năng có thể gây 25 ca hết thời gian của C; C đã sửa mới chạy lại trên mã công ty ở vai trò bước hai sau B | `Experiments/raw_results/2026-12-13/README.md`; mục 6.2.3, 6.2.6, Phụ lục E | Một phần |
| Đợt quét 13/12: ai chạy, nhóm nhận được tệp gì | Báo cáo ghi nhóm tự quét và chạy B, C qua `claude -p`; chưa ghi tên người chạy. Đã đưa tệp nhận định ẩn danh vào kho; nhật ký chạy không có | Mục 4.1.2; `Experiments/raw_results/2026-12-13/` | Một phần |
| Văn bản đồng ý của công ty có nêu đúng nhà cung cấp LLM không | Giấy 22/12/2026 nêu Anthropic; giấy là tài liệu mật nên không có trong kho | Mục 3.6, Bảng 5.4 | Đã xử lý |
| Chưa nói gói Claude có cam kết không dùng dữ liệu để huấn luyện (ADR 0020 D3) | Đã kiểm tra ngày 23/12/2026: gói cá nhân, thiết lập huấn luyện đang tắt; chưa rõ trạng thái tại thời điểm chạy | `AI_USAGE.md`, mục 3.6 | Một phần |
| Ngưỡng 50%, 10%, 15 phút chưa có căn cứ từ công ty | Ghi là đề cương đề xuất và công ty chưa cho biết mức chấp nhận được; vẫn chưa có căn cứ từ công ty | Mục 4.2.6 | Một phần |
| Chưa tính cỡ mẫu cần cho TP-loss ≤ 10% | Với nhãn mới, loại nhầm 1/107, khoảng Wilson 0,2–5,1% (chưa tính cụm kho). Đã tính cỡ mẫu: cần 35, 53, 69 ca Thật khi loại nhầm 0, 1, 2 ca. Giao thức dự kiến sửa ngày 20/12: đặt theo số ca Thật, mục tiêu 113, tối thiểu 35 | Chương 4, mục Thống kê; chương 6, đoạn Mức loại nhầm; `Experiments/evaluation_scripts/tinh_lai_thong_ke.py` | Đã xử lý |
| Khai báo AI và phân công chỉ một câu chung | Thêm khai báo công cụ và cách kiểm tra, bảng phân công theo họ tên kèm tệp cụ thể. Phân công cập nhật ngày 24/12; trạng thái xác nhận của từng người ghi trong `CONTRIBUTIONS.md`, cả bảy thành viên đã xác nhận, trong đó Kiên, Tri, Sơn, Minh xác nhận qua nhóm chat ngày 24/12 | `AI_USAGE.md`, `CONTRIBUTIONS.md`, phụ lục phân công | Một phần |
| Cách tìm tài liệu chưa có hệ thống (chuỗi truy vấn, cơ sở dữ liệu, số bài qua từng bước) | Ghi ngày, hướng tìm, từ khóa. Ngày 20/12 tìm bổ sung trên arXiv, có chuỗi truy vấn và số bài qua từng bước (123 bài, giữ 9). Mới một nguồn, chưa có hai người sàng lọc, nên vẫn không phải tổng quan có hệ thống | Mục 2.2.4; `Reference/Literature_Review/tim-bo-sung-2026-12-20.md` | Một phần |
| Danh mục tham khảo ít; [1], [2], [18] chưa có bản đọc | Danh mục báo cáo tăng từ 18 lên 35 mục; chưa bổ sung bản đọc còn thiếu | `Reference/references.bib` | Một phần |
| Công cụ thương mại mới có hai sản phẩm; chưa trả lời vì sao công ty không mua sẵn | Thêm Copilot Autofix, Snyk Agent Fix và lý do tự xây; chưa chạy thử hay so chi phí | Mục 2.2.3 | Một phần |
| Hiện trạng ở RQ1 còn ngắn, không có số liệu về cách công ty rà soát | Thêm mô tả cách rà soát hiện nay từ 5 cuộc phỏng vấn (thời gian, danh sách kiểm); chưa có số liệu của công ty | Mục 5.1 | Một phần |
| Không nêu cách chọn 3 kho đợt thử và 10 kho đợt quét | Các kho do công ty chỉ định (theo ghi nhận của nhóm ngày 20/12), không phải mẫu ngẫu nhiên. Lý do công ty chọn từng kho không được ghi lại | Phần nguy cơ của báo cáo (chương 6) và bài báo; `Experiments/datasets/README.md`, `Industrial_Evaluation/Pilot/` | Một phần |
| AS-IS/TO-BE chưa theo vai trò | Thêm bảng theo bốn vai trò; vai trò trưởng nhóm trước đợt thử chưa khảo sát | Chương 5; `Industrial_Evaluation/AS-IS/`, `TO-BE/` | Một phần |
| Báo sai hiệu dụng gộp “bị nói báo nhầm” với “bị bỏ qua” | Ghi riêng hai thành phần kèm khoảng tin cậy (12% và 6%), nêu rõ chỉ số gộp | Bảng RQ3 chương 6 | Đã xử lý |
| Slide lần 3 ghi “không dùng AI” không nêu ngoại lệ; còn chữ “được sửa” | Giữ slide tiến độ để đối chiếu, thêm đính chính; slide bảo vệ ghi rõ nhãn mã nguồn mở do AI gán và dùng chữ “biến mất” | `Presentation/README.md`, `Presentation/Final/` | Đã xử lý |
| Chi phí tiền mỗi PR chưa đo (nên dùng API có đếm token) | Ở công ty vẫn chưa tách được khỏi gói thuê bao. Đo trên mã nguồn mở với cùng mô hình: 0,007–0,023 USD cho mỗi cảnh báo trong một lượt chạy, theo giá niêm yết | Bảng 6.9 | Một phần |
| Cần đánh giá bằng văn bản của công ty về hiệu quả | Giấy 22/12/2026 xác nhận phạm vi và số liệu tổng hợp; cả hai giấy đều có nhận xét của công ty; giấy 22/12 ghi ý định mở rộng sang kho, dự án khác | `Industrial_Evaluation/Confirmation/` | Một phần |
| Giấy xác nhận 26/11 ký trước khi có số liệu, không có trong kho | Có giấy mới ngày 22/12/2026; văn bản mật không đưa lên kho công khai | `Industrial_Evaluation/Confirmation/` | Đã xử lý |
| Không nhắc riêng ca demo 06 (mô hình giữ cảnh báo sai) | Thêm đoạn về mô hình nhỏ và ca ép kiểu số nguyên | Chương 6, phần nguy cơ | Đã xử lý |
| 45 PR tổng hợp được tạo ở đâu, công ty có cho phép không | Giấy xác nhận ngày 22/12/2026 ghi công ty cho phép các hoạt động thử nghiệm, trong đó có tạo 45 PR tổng hợp để quét. Việc PR được tạo trên kho thật và đã đóng là ghi nhận của nhóm; giấy không nêu | `Experiments/raw_results/2026-12-13/README.md` | Một phần |
| Secret và cảnh báo mức cao đã bàn giao cho công ty chưa | Đã bàn giao ngày 22/12/2026 theo giấy xác nhận cùng ngày; số lượng chưa được ghi | Mục 5.5, Bảng 5.4 báo cáo | Một phần |
| Che secret có thể làm tăng tỉ lệ “chưa rõ” | Đối chiếu nhóm secret với nhóm khác (B 27/38 và 31/61); sửa câu khẳng định quá; chưa đọc được trường `missing`. Bản v2 mô tả giá trị bị che: trên 28 cảnh báo CWE-798, kết luận đúng tăng từ 16 lên 25 (thăm dò); chưa xử lý riêng cảnh báo JWT | Chương 6, đoạn nhãn “chưa rõ” và mục 6.2.7; bài báo | Một phần |
| Bài báo ghi `likely_true`, tiểu luận ghi "giữ mở theo nhận định" cho cùng số 14 và 15 | Thống nhất ghi `likely_true` ở cả hai nơi: 17 cảnh báo không có ca nào bị thu gọn, phần còn lại là chưa rõ hoặc lỗi | Mục 6.2.1 báo cáo; phần kết quả bài báo | Đã xử lý |
| Ba tên luật còn thiếu; chưa đối chiếu 14 bản sửa | Giữ chữ “biến mất” và nêu chưa đối chiếu | Chương 6 | Chưa xử lý |

| Sản phẩm | Đường dẫn |
|---|---|
| Báo cáo tiểu luận và slide | `Report/`, `Presentation/` |
| Giải trình và đề xuất nghiên cứu | `REVIEW_RESPONSE.md`, `Research/` |
