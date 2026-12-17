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

22 PR, 11 PR có cảnh báo, 17 cảnh báo mới; 14 biến mất khi quét lại trước merge; 2 bị tác giả PR cho là báo nhầm; 1 bị bỏ qua. Lượt chạy Jenkins khoảng 5–10 phút, lâu nhất 14 phút. Chi phí tiền mỗi PR chưa tách được.

## Chưa có

- Khảo sát, biên bản phỏng vấn (bảng hỏi ở Phụ lục C của báo cáo).
- Văn bản xác nhận trong kho. Giấy xác nhận ngày 26/11/2026 (được thuật lại ở Mục 5.5) ký trước khi tuần thử thứ hai kết thúc. Tài liệu mật gửi riêng cho giảng viên.

## Thư mục

| Thư mục | Nội dung |
|---|---|
| [Survey/](Survey/) | Khảo sát, phỏng vấn (chưa có kết quả) |
| [AS-IS/](AS-IS/), [TO-BE/](TO-BE/) | Sơ đồ quy trình |
| [Pilot/](Pilot/) | Thời gian, môi trường, quy mô, kết quả |
| [Evaluation/](Evaluation/) | Cách đo hiệu quả, chi phí, hạn chế |
| [Confirmation/](Confirmation/) | Tình trạng xác nhận |
