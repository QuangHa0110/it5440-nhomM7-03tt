# Dữ liệu đợt quét 10 kho ngày 13/12/2026 (đã ẩn danh)

`canh-bao-an-danh.tsv`: 99 cảnh báo, mỗi dòng một cảnh báo (phân tách bằng tab, UTF-8).

| Cột | Ý nghĩa |
|---|---|
| `ma_kho` | Mã kho đã ẩn danh (R01–R10; R05 và R07 không có cảnh báo trong tệp) |
| `pr_tong_hop` | Số thứ tự PR tổng hợp trong kho (mỗi tệp có cảnh báo một PR; không phải PR thật của lập trình viên). Theo nhóm trưởng (ghi lại ngày 20/12/2026), các PR này được tạo trên kho thật của công ty Z, có sự cho phép của công ty |
| `luat` | Tên luật Semgrep |
| `muc_do` | Mức nghiêm trọng do Semgrep gán |
| `cwe` | CWE của luật |
| `ma_tep` | Mã ẩn danh của tệp (F001…), cùng mã nghĩa là cùng tệp trong cùng kho; không suy ra được tên tệp |
| `nhan_dinh_B` | Nhận định của cách B: giữ / loại / chưa rõ |
| `nhan_dinh_C` | Nhận định của cách C: giữ / loại / chưa rõ |
| `ngu_canh_C` | Loại ngữ cảnh C thực nhận (`cap_ham`, `cap_ham,het_thoi_gian`, `cap_ham,khong_ap_dung_luong_du_lieu`, `du_phong_pm10_dong`) |

Các nhận định là của mô hình. Hai người đã gán nhãn cả 99 cảnh báo, nhưng **tệp này không kèm nhãn người** (số tổng hợp ở mục 6.2.3 của [báo cáo](../../../Report/Bao_cao_tieu_luan.pdf)). Tệp chỉ dùng đo mức nhất trí giữa B và C, không đo độ đúng.

Đã bỏ: tên kho, đường dẫn và tên tệp, số dòng, mã nguồn, mọi giá trị bí mật. Bảng đối chiếu mã kho với tên thật chỉ giữ trên máy nhóm, không đưa vào repo.

Còn thiếu: cột trạng thái sau khi quét lại; nhật ký cấu hình đợt quét (mô hình, bán kính B, thời hạn trích của C, người chạy, R05 và R07 có được quét không).
