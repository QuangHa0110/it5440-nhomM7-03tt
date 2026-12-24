# Đề xuất nghiên cứu tiếp theo (Research Blueprint)

Nhóm 7, đề tài 3TT, học phần IT5440 kỳ 2026.1. Bản nháp ngày 17/12/2026, cập nhật ngày 20/12/2026.

**Hướng đề xuất:** đánh giá ngữ cảnh chương trình giúp mô hình ngôn ngữ lớn lọc cảnh báo bảo mật đúng hơn đến đâu, và việc lọc đó có thay đổi cách lập trình viên xử lý cảnh báo trên pull request (PR) hay không.

## 1. Kết quả và sản phẩm có thể kế thừa

**Sản phẩm**

- Công cụ `pr_triage`: quét bằng Semgrep, lấy cảnh báo mới của PR, dựng ngữ cảnh (cách B là cửa sổ mã, cách C là phần mã lần theo luồng dữ liệu), hỏi mô hình và đăng bình luận.
- Tiêu chí và quy trình gán nhãn: hai người gán độc lập trên phiếu không có nhận định của mô hình.
- Nhãn do người gán cho 99 cảnh báo (đợt 13/12) và mẫu 101 trong 262 cảnh báo (đợt 14/12). Kappa giữa hai người là 0,90 và 0,88. Dữ liệu gốc thuộc công ty và không công bố.
- Kịch bản tính số liệu ghép cặp, kappa, McNemar và khoảng tin cậy.

**Kết quả đã có**

- Tỉ lệ cảnh báo sai nền trên mã công ty ước tính 47,0% (khoảng 33,9–59,5%).
- Trên mã công ty, B loại 42,1% cảnh báo sai và loại nhầm 1,0% cảnh báo thật. C tương ứng là 33,2% và 0,5%.
- Trên OWASP BenchmarkJava, C đúng 152/163 ca và B đúng 122/163 ca.
- Trên đợt thử khảo sát ban đầu 22 PR, 14/17 cảnh báo biến mất trước khi hợp nhất (nhóm không giữ dữ liệu gốc, chưa có nhãn người cho 17 cảnh báo này).

Điểm đáng nghiên cứu tiếp là hai nguồn cho kết quả ngược chiều: C hơn B trên bộ kiểm thử, nhưng kém B một chút trên mã công ty.

## 2. Hạn chế còn tồn tại

**Khoa học**

- Chưa có mốc PR trước khi có bot, nên không kết luận được bot làm thay đổi hành vi.
- Khoảng tin cậy của tỉ lệ loại cảnh báo sai còn rộng và số ca loại nhầm quá ít.
- So sánh B với C trên mã công ty chỉ có một lượt (13–14/12), với bản C còn lỗi hết thời gian. Khi chạy lại ba lượt (19–20/12), cách B đổi nhận định ở 16% số cảnh báo.
- Bộ lọc v2 tăng kết luận đúng từ 108 lên 130 trên 200 cảnh báo nhưng không thu gọn thêm cảnh báo sai. Ý tưởng v2 đến từ chính tập này, nên cần một tập mới có nhãn người.
- Đợt quét công ty và BenchmarkJava dùng mô hình và bộ luật khác nhau, nên chưa tách được ảnh hưởng của dữ liệu với ảnh hưởng của cấu hình.
- Chỉ một công ty; nhãn chưa được kỹ sư công ty xác nhận.

**Kỹ thuật**

- Cách C không nhạy đường đi, phân giải lời gọi theo tên và số tham số, không phân tích bí danh.
- Ngữ cảnh luồng dữ liệu mới hỗ trợ Java.
- Lệnh chạy lại lịch sử PR (`pr-triage replay`, quét lại các PR đã có để lấy mốc trước khi dùng bot) đã hiện thực nhưng chưa dùng trong đợt thử. Không nhầm với chế độ `--llm-replay`, là dùng lại nhận định mô hình đã lưu để kiểm tra kết quả mà không gọi mô hình.
- Công việc Jenkins chưa tách quyền đọc mã và quyền đăng bình luận.

## 3. Câu hỏi nghiên cứu và đóng góp dự kiến

| Mã | Câu hỏi | Đóng góp dự kiến |
|---|---|---|
| NQ1 | Với cùng mô hình và bộ luật, vì sao lợi thế của C trên BenchmarkJava không lặp lại trên mã công nghiệp? | Phân loại nguyên nhân thất bại theo loại cảnh báo và đặc điểm mã |
| NQ2 | Ngữ cảnh chính xác hơn (đồ thị lời gọi có kiểu, luồng dữ liệu liên thủ tục từ CodeQL hoặc Joern) cải thiện quyết định đến đâu so với B và C, với chi phí nào? | Đánh đổi giữa độ chính xác phân tích và chi phí token, thời gian |
| NQ3 | Việc thu gọn cảnh báo có làm tăng tỉ lệ cảnh báo thật được sửa so với giai đoạn chỉ hiện cảnh báo không? | Bằng chứng về hành vi trên PR thật, có mốc đối chứng |

## 4. Hoàn thiện công cụ và mở rộng triển khai

1. Dùng lệnh `pr-triage replay` (đã có) trên lịch sử PR của công ty và thêm chế độ thu kết quả ngầm để có mốc đối chứng.
2. Tách công việc Jenkins theo quyền: quét, hỏi mô hình và đăng bình luận.
3. Ghi đủ cấu hình của mỗi lượt chạy (mô hình, phiên bản Semgrep, bộ luật, tham số), đưa cả client dùng cho đợt quét vào mã nguồn.
4. Thêm bộ trích ngữ cảnh dựa trên phân tích có kiểu, dùng chung giao diện với cách C.
5. Mở rộng thêm một ngôn ngữ nếu công ty có nhu cầu.
6. Ở công ty Z: mở rộng từ ba kho ban đầu sau khi tỉ lệ loại nhầm được kiểm tra trên nhiều cảnh báo thật hơn. Bot tiếp tục không chặn hợp nhất.

## 5. Thực nghiệm, đối chứng và dữ liệu cần bổ sung

| Thực nghiệm | Đối chứng | Dữ liệu cần thêm |
|---|---|---|
| NQ1: chạy B và C trên cả hai nguồn với một cấu hình khóa | So chéo nguồn dữ liệu, giữ nguyên mô hình và bộ luật | Gán thêm nhãn cho phần chưa gán của 262 cảnh báo |
| NQ2: thêm các cách dựng ngữ cảnh mới | A (không lọc), B, C | 30 cặp phiên bản có lỗ hổng và đã vá theo CVE (Vul4J và CVE mới) |
| NQ3: chạy ngầm, sau đó hiện nhận định | Giai đoạn chỉ hiện cảnh báo | 100–200 PR, mốc thời gian CI, chi phí token, khảo sát lập trình viên |

Mỗi cấu hình chạy ít nhất ba lần. Tỉ lệ được báo cáo kèm số đếm và khoảng tin cậy; so sánh ghép cặp dùng McNemar; lấy mẫu lại theo kho hoặc PR. Ngưỡng đánh giá giữ như đề cương: loại ít nhất 50% cảnh báo sai và loại nhầm không quá 10% cảnh báo thật. Việc dùng mã công ty và công bố số liệu cần văn bản chấp thuận trước khi bắt đầu.

## 6. Nơi công bố dự kiến

| Nơi | Lý do | Điều kiện nên đạt |
|---|---|---|
| Hội nghị trong nước có kỷ yếu quốc tế (KSE, SoICT) | Phù hợp để công bố sớm kết quả hiện có | Bổ sung lặp lần chạy và khớp cấu hình |
| Hội nghị kỹ nghệ phần mềm thực nghiệm (PROFES, EASE) | Nhận nghiên cứu trường hợp tại doanh nghiệp | NQ1, có khảo sát lập trình viên |
| Tạp chí Empirical Software Engineering hoặc Information and Software Technology | Dành cho nghiên cứu đầy đủ, có đối chứng | Cả NQ1–NQ3, nhiều hơn một dự án hoặc công ty |

Đề xuất đi từ hội nghị trước, sau đó mở rộng thành bài tạp chí. Hạn nộp, phạm vi nhận bài và xếp hạng của từng nơi **chưa được kiểm tra**, cần tra cứu trước khi đăng ký.

## 7. Thành viên đăng ký tiếp tục, nhiệm vụ và tiến độ

Cột "Nhiệm vụ đề xuất" lấy theo vai trò hiện tại của mỗi người và chỉ là đề xuất; từng người có thể điều chỉnh sau. Cột "Đăng ký tiếp tục" do nhóm trưởng ghi lại ngày 20/12/2026: cả bảy thành viên đồng ý tham gia.

| Thành viên | Đăng ký tiếp tục | Nhiệm vụ đề xuất |
|---|---|---|
| Đặng Văn Quang Hà | Đăng ký | Điều phối, xin chấp thuận dữ liệu, khóa cấu hình, thống kê và gói tái lập |
| Trần Đức Tuấn Kiên | Đăng ký | NQ2: bộ trích ngữ cảnh có kiểu hoặc luồng dữ liệu liên thủ tục |
| Nguyễn Quang Tri | Đăng ký | Ghi cấu hình mỗi lượt chạy, đưa client đợt quét vào mã nguồn, lặp lần chạy |
| Nguyễn Hoàng Giang Anh | Đăng ký | NQ1: gán thêm nhãn, phân loại nguyên nhân thất bại |
| Vũ Đình Minh | Đăng ký | NQ1: phân tích ca bỏ sót, chi phí; viết bài hội nghị |
| Lê Quỳnh Lan | Đăng ký | NQ3: khảo sát và phỏng vấn lập trình viên, quan hệ với công ty |
| Nguyễn Hoàng Sơn | Đăng ký | Chế độ chạy ngầm, `--llm-replay` trên dữ liệu mới; biên tập LaTeX |

**Tiến độ đề xuất**

| Thời gian | Việc |
|---|---|
| Tháng 1–2/2027 | Xin chấp thuận, khóa cấu hình, chạy `pr-triage replay` trên lịch sử PR lấy mốc, chạy lặp |
| Tháng 3–4/2027 | NQ1 và NQ2, gán thêm nhãn, viết bài hội nghị |
| Tháng 5–8/2027 | NQ3: chạy ngầm rồi hiện nhận định, khảo sát |
| Tháng 9–10/2027 | Phân tích, viết bài tạp chí |
