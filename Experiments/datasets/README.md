# Dữ liệu

| Bộ dữ liệu | Nguồn và phiên bản | Quy mô, cách chọn | Nhãn | Trong kho |
|---|---|---|---|---|
| Đợt thử trên PR | 3 kho Java của công ty Z, hai tuần | 22 PR, 17 cảnh báo mới | Không gán được (dữ liệu gốc không còn) | Không |
| Đợt quét 13/12 | 10 kho của công ty Z, Semgrep `p/default` | 99 cảnh báo | Hai người gán | [Bản ẩn danh](../raw_results/2026-12-13/), không gồm nhãn người |
| Đợt quét 14/12 | 41 dự án khác của công ty Z, cùng bộ luật | 262 cảnh báo; mẫu phân tầng 101 (theo luật và việc B, C khác nhau, tối đa 12 mỗi dự án) | Hai người gán | Không |
| BenchmarkJava | OWASP BenchmarkJava 1.2 (công khai) | 147 ca, 163 cảnh báo cùng lớp điểm yếu | Đáp án của bộ benchmark | Không; danh sách ca không còn |
| Mã nguồn mở | Đánh giá: DSpace, OpenMRS Core, Apache Roller. Phát triển: OFBiz, OpenCms, JSPWiki | 121 cảnh báo duy nhất trên tập đánh giá, từ các mốc lịch sử | Mô hình AI gán | Không |
| PR mã nguồn mở 19/12 | traccar, halo, apollo, nacos, fineract, shenyu, jenkins; PR merge 01/09–30/11/2026 | 368 PR, 213 cảnh báo mới; mẫu 40 cảnh báo trên PR và 33 cảnh báo có luồng dữ liệu | Hai người đã gán 35 ca, kappa 0,29, chưa phân xử | [Có](../raw_results/2026-12-19-pr-mo/), trừ nhận định từng ca |

Tiền xử lý: chỉ giữ cảnh báo mới giữa hai phiên bản (so bằng dấu vân tay), gộp trùng, che giá trị bí mật trước khi gửi mô hình.
