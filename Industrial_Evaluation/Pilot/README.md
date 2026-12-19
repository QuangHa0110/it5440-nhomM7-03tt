# Đợt thử

| Mục | Nội dung |
|---|---|
| Mức độ | Thử nghiệm có lập trình viên thật trên PR thật của 3 kho, chế độ chỉ bình luận (mức 3 trong thông báo của thầy). Chưa phải triển khai chính thức vào quy trình vận hành của công ty (mức 4), không có mốc trước khi dùng bot |
| Môi trường | Máy chủ git và Jenkins nội bộ của công ty Z; mô hình Claude Sonnet 5.5 |
| Thời gian | Hai tuần; ngày bắt đầu và kết thúc chưa ghi lại trong kho |
| Quy mô | 3 kho Java, 22 PR, 11 PR có cảnh báo, 17 cảnh báo mới |
| Kịch bản | Jenkins quét mỗi PR mới hoặc cập nhật, đăng một bình luận |
| Kết quả | 14 cảnh báo biến mất khi quét lại trước merge, 2 bị tác giả cho là báo nhầm, 1 bị bỏ qua |
| Minh chứng | Nhật ký và bản ghi PR là dữ liệu công ty, không đưa vào kho |

Chạy lại lịch sử và chạy ngầm không được thực hiện.
