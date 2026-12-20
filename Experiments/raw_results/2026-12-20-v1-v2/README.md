# So sánh bộ lọc v1 và v2 (19–20/12/2026)

Trạng thái: **thăm dò; chỉ nhóm kiểm được**. Phương pháp ở mục 4.1.6, kết quả ở mục 6.2.7 của [báo cáo](../../../Report/Bao_cao_tieu_luan.pdf).

[bang-v1-v2.tsv](bang-v1-v2.tsv) là số đếm tổng hợp trên 200 cảnh báo của công ty Z đã có nhãn người (93 sai, 107 thật). Mỗi cảnh báo lấy nhãn đa số của ba lượt chạy. Nhận định từng cảnh báo và mã nguồn là dữ liệu của công ty nên không công khai.

| Cấu hình | Giá trị |
|---|---|
| v1 | chỉ cách B, prompt v1 |
| v1, nối tiếp | như v1, gọi C khi B "chưa rõ" và C có thêm dòng mã |
| v2, chỉ B | cách B, prompt v2, có mô tả giá trị bị che |
| v2 | đủ hai phần, tương ứng `pr-triage run --filter v2` |
| Mô hình | `claude-sonnet-5-5` qua `claude -p`, không đặt được nhiệt độ và hạt giống; 0 lượt gọi lỗi |
| Bộ luật | Semgrep `p/default` tải ngày 15/12, SHA-256 `4a43258cf315397d8c8b676f206573a6083b4e72ec6caa9f9195985bc6c6445f`, khác bản khóa dùng ở đợt 13–14/12; khớp lại 200/200 cảnh báo theo tệp, dòng và luật |
| Cửa sổ B | 10 dòng mỗi phía |
| Mã băm mã nguồn v2 | `976f0ce1c45713f75acd0c708a5d70431951897b1397df19db21f520e55ca7bb`, tính trên `src/pr_triage` của kho phát triển, khóa trước khi chạy; mã trong kho này giống bản đó, chỉ khác số phiên bản và phần báo lỗi khi sai tên nhánh trong `cli.py` |
| Mã băm tệp kết quả từng lượt | `35a51ced9c17779b882e3e3d537138ad2d5085c57c993a6a25739e490f8960ae` |

## Cách đọc

- Kết luận đúng là giữ cảnh báo thật hoặc thu gọn cảnh báo sai. "Chưa rõ" không được tính là đúng.
- Kết luận đúng của v2 cao hơn v1 11,0 điểm phần trăm (bootstrap 95% theo cụm kho: 5,9–16,8). Số cảnh báo sai bị thu gọn không tăng.
- Trên 28 cảnh báo CWE-798, v1 kết luận đúng 16 và v2 đúng 25. Cảnh báo JWT (CWE-321) không nằm trong nhóm này; v2 chưa xử lý riêng.
- Cột v1 là lần chạy lại cách B, khác số ở bảng đối chiếu nhãn người (một lượt, 13–14/12). Lượt chạy lại đầu tiên trùng 151/200 nhận định cũ.

## Giới hạn

- v2 được viết sau khi nhóm biết số tổng hợp của v1 trên chính 200 cảnh báo này, nên kết quả có thể lạc quan. Cần một tập mới để xác nhận.
- Prompt v2 được thử trên 47 cảnh báo mã nguồn mở riêng, không chỉnh theo từng ca của công ty.
- Cách chấm ba lượt được ghi sau lượt đầu, trước hai lượt sau.
- v2 có thể loại nhầm secret thật nằm trong thư mục tên `demo`, `example`, `sample` hoặc `doc`; kho demo có một ca như vậy ([USAGE.md](../../../USAGE.md#bộ-lọc-v2-thử-nghiệm)).
- v2 xếp mã Java trong thư mục tên `lang` hoặc `messages` vào loại văn bản giao diện. Đặc điểm "giống tên khóa" bỏ qua chữ số và dấu, nên giá trị như `Password123` ở khóa `password` có thể bị đoán ra từ mô tả gửi cho mô hình. Không nên dùng v2 trên mã thật trước khi sửa hai điểm này.
- Số đếm thô trên mẫu, không phải ước lượng cho 361 cảnh báo.
