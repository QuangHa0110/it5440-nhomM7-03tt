# Xác nhận của doanh nghiệp

Trạng thái: **công ty đã cấp hai giấy xác nhận, ngày 26/11/2026 và ngày 22/12/2026**. Hai giấy có tên công ty nên là tài liệu mật: nhóm giữ bản gốc, gửi riêng cho giảng viên, không đưa lên kho công khai.

**Giấy 22/12/2026** có chữ ký của người phụ trách kỹ thuật, của đại diện công ty và có đóng dấu. Nội dung chính (đầy đủ hơn ở Bảng 5.4 của [báo cáo](../../Report/Bao_cao_tieu_luan.pdf)):

| Nội dung | Công ty xác nhận |
|---|---|
| Thời gian, phạm vi | Bot chỉ bình luận, chạy trên PR thật từ 26/11 đến 10/12/2026; quét mã 13/12 và 14/12; phỏng vấn 15/12; gán nhãn và chạy lại bộ lọc đến hết 20/12/2026 |
| Công cụ, nhà cung cấp LLM | `pr_triage` 1.0.0 (Semgrep, Claude Sonnet 5.5); đồng ý gửi đoạn mã đã che giá trị bí mật tới dịch vụ mô hình của Anthropic |
| Số liệu | Số tổng hợp của đợt thử, hai đợt quét và phỏng vấn; công ty ghi đã đối chiếu với nhật ký nội bộ |
| Bàn giao kết quả quét | Kết quả quét, gồm cảnh báo mức cao và cảnh báo thông tin bí mật, đã bàn giao cho người phụ trách kỹ thuật ngày 22/12/2026; giấy không nêu số lượng |
| Quyền dùng số liệu | Công bố ở dạng ẩn danh hoặc tổng hợp; không công bố mã nguồn, tên kho, dự án, PR, nhật ký, thông tin đăng nhập và thông tin cá nhân |

**Đối chiếu giấy 26/11/2026 với mục 5.2 của thông báo (2 nội dung đạt, 3 đạt một phần, 2 chưa có):**

| Nội dung cần có | Giấy 26/11 |
|---|---|
| Tên đề tài và nhóm thực hiện | Một phần: có tên đề tài, không nêu nhóm; bên đề nghị là một thành viên |
| Đơn vị hoặc bộ phận phối hợp | Một phần: có công ty, không nêu bộ phận |
| Nội dung, thời gian, phạm vi thử nghiệm | Chưa có: chỉ ghi đã trao đổi, giới thiệu đề tài |
| Công cụ đã áp dụng, trình diễn hoặc đánh giá | Một phần: nêu "bot", không nêu tên hay phiên bản |
| Kết quả và nhận xét về khả năng ứng dụng | Có, định tính: hỗ trợ phát hiện sớm và phân loại cảnh báo; đề tài có tính ứng dụng |
| Phạm vi được dùng số liệu cho học phần và công bố | Chưa có |
| Người có trách nhiệm xác nhận | Có: chữ ký, họ tên, con dấu |

Giấy ký trước khi đợt thử hai tuần kết thúc và trước hai đợt quét ngày 13–14/12, nên không xác nhận được kết quả các đợt đó. Giấy cũng ghi hiện công ty chủ yếu kiểm thử bảo mật thủ công ở giai đoạn UAT.

Trước giấy 22/12, việc công ty đồng ý công bố (18/12 và 20/12/2026) chỉ là ghi nhận của nhóm, chưa có văn bản; giấy 22/12 thay cho các ghi nhận đó.
