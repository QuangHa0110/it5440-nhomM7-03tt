# Đánh giá hiệu quả

| Mục | Cách đo | Kết quả |
|---|---|---|
| Cảnh báo có được xử lý | Quét lại trước merge, đếm tay | 14/17 biến mất; chưa đối chiếu bản sửa |
| Độ đúng của bộ lọc | Nhãn hai người trên hai đợt quét kho (không phải trên PR) | Xem [README gốc](../../README.md) |
| Thời gian | Thời gian lượt Jenkins | 5–10 phút, tối đa 14 phút |
| Chi phí | Token ước tính | 10.000–20.000 mỗi PR; chi phí tiền chưa tách được |
| Phản hồi người dùng | Khảo sát | Chưa có |

Hạn chế: hai tuần, 17 cảnh báo, không có mốc trước khi dùng bot. Khả năng áp dụng cần thêm khảo sát, đo thời gian CI tăng thêm và kiểm tra điều kiện dùng bộ luật.
