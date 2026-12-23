# Đánh giá hiệu quả

| Mục | Cách đo | Kết quả |
|---|---|---|
| Cảnh báo có được xử lý | Quét lại trước merge, đếm tay | 14/17 biến mất; chưa đối chiếu bản sửa |
| Độ đúng của bộ lọc | Nhãn hai người trên hai đợt quét kho (không phải trên PR) | Xem [README gốc](../../README.md) |
| Thời gian | Thời gian lượt Jenkins | 5–10 phút, tối đa 14 phút |
| Chi phí | Token ước tính | 10.000–20.000 mỗi PR; chi phí tiền chưa tách được |
| Phản hồi người dùng | Phỏng vấn trực tiếp 5 lập trình viên ngày 15/12/2026, thang 1–5 | 4/5 muốn tiếp tục dùng bot; 3/5 không thấy bot làm chậm công việc; mẫu nhỏ, thăm dò ([chi tiết](../Survey/README.md)) |

Hạn chế: hai tuần, 17 cảnh báo (đợt thử khảo sát ban đầu, nhóm hiện không có dữ liệu gốc, không có nhãn người), không có mốc trước khi dùng bot. Khả năng áp dụng cần khảo sát trên mẫu lớn hơn, đo thời gian CI tăng thêm và kiểm tra điều kiện dùng bộ luật.
