# Giải trình góp ý

## Góp ý chỉnh sửa trên gói nộp ngày 20/12/2026

Cập nhật ngày 23/12/2026, trên nhánh `feat/v4-ket-qua-cai-thien`. Cột nhận xét tóm lược góp ý của giảng viên.

| Nhận xét | Nội dung đã xử lý | Minh chứng | Trạng thái |
|---|---|---|---|
| Tệp kết quả đợt 13–14/12 còn hay mất; báo cáo và bài báo ghi không lưu, không còn | Tìm lại được tệp kết quả (không đưa lên kho). Sửa báo cáo và bài báo: trường ngữ cảnh còn thiếu, lời giải thích của hai ca bỏ sót, cấu hình `claude-sonnet-5-5`, prompt v1, B ±40 dòng, C giới hạn 5 giây. Không ghi người chạy | Báo cáo mục 6.2.2–6.2.3; `Paper/LaTeX/main-short.tex`; `Experiments/protocols/RUNS.md` | Đã xử lý; PDF bài báo chưa dựng lại |
| Điều kiện của ADR 0020: loại tài khoản, thiết lập huấn luyện, thời hạn lưu, ảnh chụp; hỏi công ty và tạm dừng gửi mã | Đã ghi loại tài khoản (gói Claude Pro cá nhân, kiểm tra ngày 23/12) và thời hạn lưu theo từng trạng thái thiết lập. Trạng thái thiết lập lúc chạy chưa được ghi lại, chưa có ảnh chụp, chưa hỏi lại công ty. Điều kiện D3 (cam kết trong điều khoản API) chưa đáp ứng | Báo cáo mục 3.6; `AI_USAGE.md` | Một phần |
| Bàn giao secret, cảnh báo mức cao cho công ty; đóng 45 PR tổng hợp | Ghi nhận bàn giao nằm trong bản báo cáo gửi riêng giảng viên; chưa ghi số lượng và người nhận. Chương trình quét dựng các PR tổng hợp trong kho git tạm trên máy, không gọi máy chủ git; ghi nhận "tạo trên kho thật" theo nhóm trưởng cần xác nhận lại | Báo cáo mục 4.1.2 | Một phần |
| `CONTRIBUTIONS.md` chưa khớp người quyết định của ADR và người làm của kế hoạch; chưa khai đợt 18/11, nhánh v3; một tài khoản GitHub chưa rõ là ai; quyền xem kho phát triển | Chưa sửa: từng thành viên cần tự sửa dòng của mình, nhóm trưởng cấp quyền | — | Chưa xử lý |
| Thiếu công trình SAST-Genius | Trích ở mục 2.2.1, Bảng 2.3 và phần Related Work của bài báo, nêu ba điểm khác | Báo cáo mục 2.2.1; bài báo | Đã xử lý |
| Chưa có tóm tắt; cam kết chưa có ngày, chữ ký; cách ghi học hàm của giảng viên | Thêm trang TÓM TẮT, chừa dòng ngày và chỗ ký. Ngày, chữ ký và cách ghi học hàm chờ nhóm | Báo cáo trang ii | Một phần |
| Dựng lại PDF, Word, bài báo; đối chiếu số; gắn tag; gửi thông báo | Đã dựng lại báo cáo (Word, PDF) và slide. Chưa dựng PDF bài báo (máy soạn không có LaTeX), chưa gắn tag, chưa gửi thông báo | `Report/`, `Presentation/Final/` | Một phần |
| "14/17 cảnh báo biến mất" cần nói B và C không thu gọn cảnh báo nào | Thêm vào Bảng 1.1, kết luận RQ3, slide và bài báo | Báo cáo, slide, bài báo | Đã xử lý |
| Giấy 26/11 có trước hai đợt quét; các lần công ty đồng ý sau chỉ theo lời nhóm trưởng | Mục 5.5 nêu giấy 26/11 ký trước hai đợt quét; công ty cấp thêm giấy ngày 22/12/2026 về phạm vi, số liệu tổng hợp và quyền dùng số liệu. Giấy này không gồm kết quả v3, v4 | Báo cáo mục 5.5, Phụ lục D | Đã xử lý (v3, v4 ngoài phạm vi giấy) |
| Đặt κ 0,90 và 0,88 cạnh κ 0,29; nêu công ty chưa rà nhãn | Đặt cạnh nhau, giải thích khác biệt; ghi kỹ sư công ty chưa rà nhãn | Báo cáo mục 6.2.3; bài báo | Đã xử lý |
| Phỏng vấn: mỗi người thấy 3–16 bình luận dù chỉ 11 PR có cảnh báo | Nêu con số do người trả lời ước lượng; bot bình luận cả PR không có cảnh báo mới | Báo cáo mục 6.3.2 | Đã xử lý |
| Ghi công ty chưa cho biết mức ngưỡng chấp nhận được | Thêm vào báo cáo và bài báo | Chương 4; bài báo | Đã xử lý |
| `INSTALL.md` mới thử trên Windows | Thêm kết quả giảng viên chạy trên Linux, Python 3.13 | `INSTALL.md` | Đã xử lý |
| `USAGE.md` chưa nói mã thoát khi replay thiếu bản lưu | Ghi rõ: trạng thái `degraded` nhưng mã thoát 0; đã chạy thử để xác nhận | `USAGE.md` | Đã xử lý |
| ADR dẫn mã nợ TD không có trong gói | Thêm sổ nợ tóm tắt | `Code/docs/so-no-ky-thuat.md` | Đã xử lý |
| Bộ che secret bỏ sót mật khẩu trong chuỗi kết nối (`postgres://shop:mk@db`) | Thêm mẫu che và 10 ca kiểm thử. Các đợt đã chạy dùng mã cũ | `Code/src/pr_triage/core/secrets.py` | Đã xử lý |
| Nhờ kỹ sư công ty gán lại khoảng 30 cảnh báo | Chưa làm | — | Chưa xử lý |
| Đọc lời giải thích hai ca bỏ sót; kiểm giả thuyết che secret làm tăng "chưa rõ" | Đã đọc và viết lại hai ca; thêm số ca nêu thiếu giá trị đã che. Chưa có phép thử đối chứng | Báo cáo mục 6.2.3 | Một phần |
| Không gộp bản lọc v3 vào bản cuối vì chưa đo độ đúng; nhánh v3 chỉ được nhắc ở hướng phát triển | Ngày 23/12 nhóm quyết định vẫn giữ v3 và v4 trong báo cáo, slide. Cả hai đã được đo trên 200 cảnh báo có nhãn người, ba lượt: v3 đúng 80,0%, v4 đúng 91,5%. Đây là số thăm dò: v4 là số trong mẫu, v3 chưa phải kiểm độc lập hoàn toàn; bộ lọc mặc định vẫn là v1. Chưa kiểm trên tập cảnh báo mới (phiếu 37 ca mã nguồn mở chờ nhãn người) | Báo cáo mục 3.5.4, 4.1.6, 6.2.7, 6.6; slide 15 | Nhóm giữ, khác góp ý |

## Đánh giá lần 2 (15/12/2026)

Nguồn: bản "Đánh giá lần 2" của giảng viên ngày 15/12/2026 (gồm cả các góp ý lần 1 còn lại). Cập nhật ngày 23/12/2026. Cột minh chứng ghi tệp hoặc mục; các thay đổi ngày 18–20/12 nằm trong các commit từ `620d63d` đến commit gắn tag `IT5440-R3-20261220`.

| Nhận xét | Nội dung đã xử lý | Minh chứng hoặc commit | Trạng thái |
|---|---|---|---|
| Chưa có nhãn người cho cảnh báo của công ty, kể cả 17 cảnh báo đợt thử | Hai người gán 200 cảnh báo của hai đợt quét kho, kappa 0,90 và 0,88. 17 cảnh báo đợt thử không gán được vì nhóm không giữ dữ liệu gốc; đợt này được trình bày là khảo sát ban đầu. Hai người đã gán thêm 35 cảnh báo mã nguồn mở, trong đó 15 trên PR; kappa 0,29; 8 ca lệch do nhóm trưởng phân xử ngày 20/12, không mù, nên kết quả chỉ là thăm dò | Chương 6 báo cáo; `Code/src/pr_triage/evaluation/model_vs_human.py` | Một phần |
| Bỏ chạy lại PR cũ nên H3 mất mốc, 82% không có gì để so | Công ty vẫn không có mốc. Thêm mốc tham khảo không có bot từ 165 PR của bảy dự án mở: 28/94 biến mất (30%, 15–49%); nêu rõ không dùng để kiểm định H3 | Mục 4.1.5, 6.3; `Experiments/raw_results/2026-12-19-pr-mo/` | Một phần |
| Chưa phỏng vấn, khảo sát; thiếu cách lập trình viên đang xử lý | Phỏng vấn trực tiếp 5 lập trình viên ngày 15/12/2026; chưa khảo sát mẫu lớn hơn; chưa có số liệu về cách công ty rà soát ngoài lời kể của 5 người | Mục 6.3.2, Bảng 6.12; `Industrial_Evaluation/Survey/` | Một phần |
| Client `claude -p` không có trong kho | Kho có client `claude -p` viết ngày 19/12, kèm kiểm thử và nhận định demo để replay. Đây không phải bản đã dùng ở công ty, bản đã dùng không nằm trong kho công khai | `Code/src/pr_triage/llm/claude_cli.py`, `Code/demo/llm-cache/` | Một phần |
| Chưa có tag `eval-freeze-2` cho cấu hình ở công ty | Chưa tạo: tệp kết quả đã lưu cho biết mô hình, prompt, cửa sổ B và thời hạn của C, nhưng không có bản khóa cấu hình trước khi chạy để gắn tag | `Experiments/raw_results/2026-12-13/README.md` | Chưa xử lý |
| TD-5 còn mở: một container giữ token ghi, khóa LLM và chạy mã PR | Chưa tách quyền trong pipeline Jenkins; cần làm trước khi mở rộng ra ngoài đợt thử | `Code/docs/adr/0018-hai-duong-kich-hoat-mot-loi-moi-repo-mot-duong.md` | Chưa xử lý |
| ADR 0015–0017 và runbook nằm ngoài kho | Đưa ba ADR vào kho (khôi phục từ lịch sử git); runbook vẫn ngoài kho | `Code/docs/adr/0015`–`0017` | Một phần |
| Kho không có tệp tổng hợp của đợt thử và đợt quét 13/12 | Thêm dữ liệu ẩn danh đợt 13/12 và chương trình tính lại. Đợt thử và đợt 14/12 chưa có | `Experiments/raw_results/`, `Experiments/evaluation_scripts/` | Một phần |
| Đợt 13/12 không rõ tên mô hình, bán kính B, thời hạn trích của C, R05 và R07 | Tệp kết quả đã lưu cho biết `claude-sonnet-5-5`, prompt v1, B ±40 dòng, C giới hạn 5 giây; R05, R07 đã quét và không có cảnh báo. Người chạy không được ghi. Tìm ra và sửa một lỗi hiệu năng có thể gây 25 ca hết thời gian của C; C đã sửa mới chạy lại trên mã công ty ở vai trò bước hai sau B | `Experiments/raw_results/2026-12-13/README.md`; mục 6.2.6 | Một phần |
| Đợt quét 13/12: ai chạy, nhóm nhận được tệp gì | Báo cáo ghi nhóm tự quét và chạy B, C qua `claude -p`; chưa ghi tên người chạy. Đã đưa tệp nhận định ẩn danh vào kho; tệp kết quả gốc do nhóm giữ | Mục 4.1.2; `Experiments/raw_results/2026-12-13/` | Một phần |
| Văn bản đồng ý của công ty có nêu đúng nhà cung cấp LLM không | Giấy ngày 22/12/2026 ghi công ty đồng ý gửi đoạn mã đã che giá trị bí mật tới dịch vụ mô hình của Anthropic. Chưa ghi loại gói | Mục 3.6 | Một phần |
| Chưa nói gói Claude có cam kết không dùng dữ liệu để huấn luyện (ADR 0020 D3) | Gói Claude Pro cá nhân không có cam kết sẵn: dữ liệu được dùng để huấn luyện nếu thiết lập đang bật; trạng thái lúc chạy chưa được ghi lại. D3 chưa đáp ứng | Mục 3.6; `AI_USAGE.md` | Một phần |
| Ngưỡng 50%, 10%, 15 phút chưa có căn cứ từ công ty | Ghi là đề cương đề xuất và công ty chưa cho biết mức chấp nhận được | Chương 4 | Một phần |
| Chưa tính cỡ mẫu cần cho TP-loss ≤ 10% | Với nhãn mới, loại nhầm 1/107, khoảng Wilson 0,2–5,1% (chưa tính cụm kho). Đã tính cỡ mẫu: cần 35, 53, 69 ca Thật khi loại nhầm 0, 1, 2 ca. Giao thức dự kiến sửa ngày 20/12: đặt theo số ca Thật, mục tiêu 113, tối thiểu 35 | Chương 4, mục Thống kê; chương 6, đoạn Mức loại nhầm; `Experiments/evaluation_scripts/tinh_lai_thong_ke.py` | Đã xử lý |
| Khai báo AI và phân công chỉ một câu chung | Thêm khai báo công cụ và cách kiểm tra, bảng phân công theo họ tên kèm tệp cụ thể. Bảy thành viên đã xác nhận phần của mình (nhóm trưởng ghi lại ngày 20/12). Còn thiếu: chưa có commit theo từng người | `AI_USAGE.md`, `CONTRIBUTIONS.md`, phụ lục phân công | Một phần |
| Cách tìm tài liệu chưa có hệ thống (chuỗi truy vấn, cơ sở dữ liệu, số bài qua từng bước) | Ghi ngày, hướng tìm, từ khóa. Ngày 20/12 tìm bổ sung trên arXiv, có chuỗi truy vấn và số bài qua từng bước (123 bài, giữ 9). Mới một nguồn, chưa có hai người sàng lọc, nên vẫn không phải tổng quan có hệ thống | Mục 2.2.4; `Reference/Literature_Review/tim-bo-sung-2026-12-20.md` | Một phần |
| Danh mục tham khảo ít; [1], [2], [18] chưa có bản đọc | Danh mục báo cáo tăng từ 18 lên 35 mục; chưa bổ sung bản đọc còn thiếu | `Reference/references.bib` | Một phần |
| Công cụ thương mại mới có hai sản phẩm; chưa trả lời vì sao công ty không mua sẵn | Thêm Copilot Autofix, Snyk Agent Fix và lý do tự xây; chưa chạy thử hay so chi phí | Mục 2.2.3 | Một phần |
| Hiện trạng ở RQ1 còn ngắn, không có số liệu về cách công ty rà soát | Thêm mô tả cách rà soát hiện nay từ 5 cuộc phỏng vấn (thời gian, danh sách kiểm); chưa có số liệu của công ty | Mục 5.1 | Một phần |
| Không nêu cách chọn 3 kho đợt thử và 10 kho đợt quét | Các kho do công ty chỉ định (nhóm trưởng ghi lại ngày 20/12), không phải mẫu ngẫu nhiên. Lý do công ty chọn từng kho không được ghi lại | Phần nguy cơ của báo cáo (chương 6) và bài báo; `Experiments/datasets/README.md`, `Industrial_Evaluation/Pilot/` | Một phần |
| AS-IS/TO-BE chưa theo vai trò | Thêm bảng theo bốn vai trò; vai trò trưởng nhóm trước đợt thử chưa khảo sát | Chương 5; `Industrial_Evaluation/AS-IS/`, `TO-BE/` | Một phần |
| Báo sai hiệu dụng gộp “bị nói báo nhầm” với “bị bỏ qua” | Ghi riêng hai thành phần kèm khoảng tin cậy (12% và 6%), nêu rõ chỉ số gộp | Bảng RQ3 chương 6 | Đã xử lý |
| Slide lần 3 ghi “không dùng AI” không nêu ngoại lệ; còn chữ “được sửa” | Giữ slide tiến độ để đối chiếu, thêm đính chính; slide bảo vệ ghi rõ nhãn mã nguồn mở do AI gán và dùng chữ “biến mất” | `Presentation/README.md`, `Presentation/Final/` | Đã xử lý |
| Chi phí tiền mỗi PR chưa đo (nên dùng API có đếm token) | Ở công ty vẫn chưa tách được khỏi gói thuê bao. Đo trên mã nguồn mở với cùng mô hình: 0,007–0,023 USD cho mỗi cảnh báo trong một lượt chạy, theo giá niêm yết | Bảng 6.9 | Một phần |
| Cần đánh giá bằng văn bản của công ty về hiệu quả | Giấy ngày 22/12/2026 xác nhận bảy nội dung theo thông báo, trong đó có nhận xét về khả năng ứng dụng; bản mật gửi riêng giảng viên | `Industrial_Evaluation/Confirmation/` | Đã xử lý |
| Giấy xác nhận 26/11 ký trước khi có số liệu, không có trong kho | Công ty cấp thêm giấy ngày 22/12/2026 sau khi có số liệu; cả hai giấy là tài liệu mật, gửi riêng giảng viên | `Industrial_Evaluation/Confirmation/` | Đã xử lý |
| Không nhắc riêng ca demo 06 (mô hình giữ cảnh báo sai) | Thêm đoạn về mô hình nhỏ và ca ép kiểu số nguyên | Chương 6, phần nguy cơ | Đã xử lý |
| 45 PR tổng hợp được tạo ở đâu, công ty có cho phép không | Chương trình quét dựng các PR này trong kho git tạm trên máy, chạy `replay`, không gọi máy chủ git. Ghi nhận ngày 20/12 theo nhóm trưởng là tạo trên kho thật và được công ty cho phép; cần nhóm trưởng xác nhận lại | `Experiments/raw_results/2026-12-13/README.md`; mục 4.1.2 | Một phần |
| Secret và cảnh báo mức cao đã bàn giao cho công ty chưa | Ghi nhận bàn giao nằm trong bản báo cáo gửi riêng giảng viên; chưa ghi số lượng | — | Một phần |
| Che secret có thể làm tăng tỉ lệ “chưa rõ” | Đối chiếu nhóm secret với nhóm khác (B 27/38 và 31/61); sửa câu khẳng định quá; đã đọc trường `missing`: ở đợt 13/12, 25/27 ca “chưa rõ” nhóm secret nêu thiếu giá trị thật (75/83 trên 361), chưa có phép thử đối chứng. Bản v2 mô tả giá trị bị che: trên 28 cảnh báo CWE-798, kết luận đúng tăng từ 16 lên 25 (thăm dò); chưa xử lý riêng cảnh báo JWT | Chương 6, đoạn nhãn “chưa rõ” và mục 6.2.7; bài báo | Một phần |
| Bài báo ghi `likely_true`, tiểu luận ghi "giữ mở theo nhận định" cho cùng số 14 và 15 | Thống nhất ghi `likely_true` ở cả hai nơi: 17 cảnh báo không có ca nào bị thu gọn, phần còn lại là chưa rõ hoặc lỗi | Mục 6.2.1 báo cáo; phần kết quả bài báo | Đã xử lý |
| Ba tên luật còn thiếu; chưa đối chiếu 14 bản sửa | Giữ chữ “biến mất” và nêu chưa đối chiếu | Chương 6 | Chưa xử lý |

| Sản phẩm | Đường dẫn |
|---|---|
| Báo cáo tiểu luận và slide | `Report/`, `Presentation/` |
| Giải trình và đề xuất nghiên cứu | `REVIEW_RESPONSE.md`, `Research/` |
