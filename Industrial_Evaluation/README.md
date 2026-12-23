# Triển khai tại doanh nghiệp (công ty Z, ẩn danh)

## Mức độ triển khai

Chạy ở chế độ chỉ bình luận trong quy trình PR thật (Jenkins), hai tuần, ba kho Java, không chặn merge. Không thực hiện chạy lại lịch sử và chạy ngầm.

## AS-IS và TO-BE

| Bước | AS-IS | TO-BE |
|---|---|---|
| Mở hoặc cập nhật PR | Jenkins chạy CI, chưa có quét bảo mật | Một công việc Jenkins quét bản đầu và bản đích |
| Phát hiện dấu hiệu lỗi | Người rà soát tự đọc mã | Semgrep báo cảnh báo mới, LLM nêu nhận định kèm lý do |
| Trả kết quả | Nhận xét của người rà soát | Một bình luận tổng hợp trên PR |
| Quyết định hợp nhất | Con người | Con người; bot không chặn, không sửa mã |

## Kết quả

22 PR, 11 PR có cảnh báo, 17 cảnh báo mới; 14 biến mất khi quét lại trước merge; 2 bị tác giả PR cho là báo nhầm; 1 bị bỏ qua. Lượt chạy Jenkins khoảng 5–10 phút, lâu nhất 14 phút. Chi phí tiền mỗi PR chưa tách được. Đây là đợt thử khảo sát ban đầu; nhóm hiện không có dữ liệu gốc nên 17 cảnh báo chưa có nhãn người và các tỉ lệ này chỉ mô tả phản ứng của tác giả PR. Độ chính xác của bộ lọc dựa vào 200 cảnh báo đã gán nhãn người từ hai đợt quét kho (xem [README gốc](../README.md)).

Phỏng vấn trực tiếp 5 lập trình viên đã thấy bình luận của bot ngày 15/12/2026: 4/5 muốn tiếp tục dùng bot, 3/5 không thấy bot làm chậm công việc; mẫu nhỏ, chỉ thăm dò ([Survey/](Survey/README.md)).

## Chưa có

- Khảo sát trên mẫu lớn hơn (đã có 5 cuộc phỏng vấn thăm dò; bảng ghi từng người không đưa lên kho công khai).
- Bản chụp giấy xác nhận: công ty có hai giấy, ngày 26/11/2026 và 22/12/2026 (được thuật lại ở Mục 5.5 báo cáo). Đây là tài liệu mật, gửi riêng cho giảng viên, không đưa lên kho.

## Thư mục

| Thư mục | Nội dung |
|---|---|
| [Survey/](Survey/) | Phỏng vấn 5 lập trình viên (15/12/2026) |
| [AS-IS/](AS-IS/), [TO-BE/](TO-BE/) | Sơ đồ quy trình |
| [Pilot/](Pilot/) | Thời gian, môi trường, quy mô, kết quả |
| [Evaluation/](Evaluation/) | Cách đo hiệu quả, chi phí, hạn chế |
| [Confirmation/](Confirmation/) | Tình trạng xác nhận |
