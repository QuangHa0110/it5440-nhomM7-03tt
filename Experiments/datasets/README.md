# Dữ liệu

| Bộ dữ liệu | Nguồn và phiên bản | Quy mô, cách chọn | Nhãn | Trong kho |
|---|---|---|---|---|
| Đợt thử trên PR | 3 kho Java của công ty Z, hai tuần | 22 PR, 17 cảnh báo mới; 3 kho do công ty chỉ định | Không gán được (nhóm không giữ dữ liệu gốc) | Không |
| Đợt quét 13/12 | 10 kho của công ty Z, Semgrep `p/default` | 99 cảnh báo; 10 kho do công ty chỉ định | Hai người gán | [Bản ẩn danh](../raw_results/2026-12-13/), không gồm nhãn người |
| Đợt quét 14/12 | 41 dự án khác của công ty Z, cùng bộ luật | 262 cảnh báo; mẫu phân tầng 101 (theo luật và việc B, C khác nhau, tối đa 12 mỗi dự án) | Hai người gán | Không |
| BenchmarkJava | OWASP BenchmarkJava 1.2 (công khai) | 147 ca, 163 cảnh báo cùng lớp điểm yếu | Đáp án của bộ benchmark | Không; danh sách ca không còn |
| Mã nguồn mở | Đánh giá: DSpace, OpenMRS Core, Apache Roller. Phát triển: OFBiz, OpenCms, JSPWiki | 121 cảnh báo duy nhất trên tập đánh giá, từ các mốc lịch sử | Mô hình AI gán | Không |
| PR mã nguồn mở 19/12 | traccar, halo, apollo, nacos, fineract, shenyu, jenkins; PR merge 01/09–30/11/2026 | 368 PR, 213 cảnh báo mới; mẫu 40 cảnh báo trên PR và 33 cảnh báo có luồng dữ liệu | Hai người đã gán 35 ca, kappa 0,29; nhóm trưởng phân xử 8 ca lệch, không mù | [Có](../raw_results/2026-12-19-pr-mo/); nhận định từng ca chỉ có cho 35 ca này |

**Cách chọn kho ở công ty Z.** Theo nhóm trưởng (ghi lại ngày 20/12/2026), 3 kho đợt thử và 10 kho đợt quét 13/12 do công ty chỉ định; lý do công ty chọn từng kho không được ghi lại. Đây không phải mẫu ngẫu nhiên, nên kết quả không suy rộng được cho các kho khác của công ty.

Tiền xử lý: chỉ giữ cảnh báo mới giữa hai phiên bản (so bằng dấu vân tay), gộp trùng, che giá trị bí mật trước khi gửi mô hình.
