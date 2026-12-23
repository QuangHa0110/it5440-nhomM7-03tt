# Đợt thử

| Mục | Nội dung |
|---|---|
| Mức độ | Thử nghiệm có lập trình viên thật trên PR thật của 3 kho, chế độ chỉ bình luận (mức 3 trong thông báo của thầy). Chưa phải triển khai chính thức vào quy trình vận hành của công ty (mức 4), không có mốc trước khi dùng bot |
| Môi trường | Máy chủ git và Jenkins nội bộ của công ty Z; mô hình Claude Sonnet 5.5 |
| Thời gian | Hai tuần, từ 26/11 đến 10/12/2026 theo giấy xác nhận ngày 22/12/2026 |
| Quy mô | 3 kho Java do công ty chỉ định (không phải mẫu ngẫu nhiên), 22 PR, 11 PR có cảnh báo, 17 cảnh báo mới |
| Kịch bản | Jenkins quét mỗi PR mới hoặc cập nhật, đăng một bình luận |
| Kết quả | 14 cảnh báo biến mất khi quét lại trước merge, 2 bị tác giả cho là báo nhầm, 1 bị bỏ qua |
| Vai trò | Đợt thử khảo sát ban đầu, thu thập dữ liệu chưa đầy đủ; không dùng làm bằng chứng chính về độ chính xác của bộ lọc |
| Nhãn người | Không có. Nhóm hiện không có nhật ký quét và bản ghi PR gốc của đợt này, nên 17 cảnh báo chưa được gán nhãn. Các tỉ lệ ở trên suy ra từ phản ứng của tác giả PR, không phải từ nhãn người |
| Minh chứng | Nhật ký và bản ghi PR là dữ liệu công ty, không đưa vào kho; nhóm hiện không có bản gốc. Theo giấy xác nhận ngày 22/12/2026, công ty đã đối chiếu các số liệu tổng hợp với nhật ký nội bộ; nhóm chưa có bản nhật ký đó |

Chạy lại lịch sử và chạy ngầm không được thực hiện.
