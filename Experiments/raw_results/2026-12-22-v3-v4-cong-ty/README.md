# Bộ lọc v3 và v4 trên 200 cảnh báo có nhãn người của công ty Z (22/12/2026)

Trạng thái: **thăm dò; chỉ nhóm kiểm được**. Chỉ có số đếm tổng hợp. Nhận định từng cảnh báo và mã nguồn là dữ liệu của công ty nên không công khai.

200 cảnh báo gồm 93 Sai và 107 Thật. Mỗi cảnh báo lấy nhãn đa số của ba lượt chạy. Cột v1 và v2 lấy từ [so sánh v1 và v2](../2026-12-20-v1-v2/README.md).

| Chỉ số | v1 | v2 | v3 | v4 |
|---|---|---|---|---|
| Kết luận đúng | 108/200 | 130/200 | 160/200 | 183/200 |
| Kết luận sai | 26 | 31 | 35 | 17 |
| Chưa rõ | 66 | 39 | 5 | 0 |
| Cảnh báo sai được thu gọn | 37/93 | 37/93 | 61/93 | 77/93 |
| Cảnh báo thật bị thu gọn nhầm | 2/107 | 0/107 | 3/107 | 1/107 |

Kết luận đúng là giữ cảnh báo Thật hoặc thu gọn cảnh báo Sai. "Chưa rõ" không được tính là đúng. v1 chỉ dùng cách B; v2, v3 và v4 gọi B trước và chỉ gọi C khi B chưa rõ. Mô hình là `claude-sonnet-5-5` qua `claude -p`.

## Cách đọc

- **v4 là số trong mẫu.** Các thay đổi của v4 rút ra sau khi xem nhãn của chính 200 cảnh báo này ([ADR 0023](../../../Code/docs/adr/0023-bo-loc-v4-ma-khong-ai-chay-duoc-va-che-chuoi-giong-khoa.md)). Mã đã đo có mã băm `src/pr_triage` là `6cfd2beb6d5c82672d85531aa91650368f6d3a190eb5daad09ba19c6811581f7`. Sau khi đo (23/12), mã thêm mẫu che mật khẩu trong chuỗi kết nối nên mã băm hiện tại khác.
- v3 được thiết kế không dùng nhãn ([ADR 0022](../../../Code/docs/adr/0022-bo-loc-v3-them-ngu-canh-tu-kho.md), D7). Nhưng v2 được viết sau khi đã biết số tổng hợp của v1 trên tập này, nên v3 cũng chưa phải kiểm độc lập hoàn toàn.
- v1 và v2 chạy trên bản quét lại bằng bộ luật tải ngày 15/12; v3 và v4 chạy trên cảnh báo đã lưu của đợt quét 13–14/12. Cùng 200 cảnh báo nhưng điều kiện chạy không hoàn toàn giống nhau.
- Số đếm thô trên mẫu, không phải ước lượng cho toàn bộ 361 cảnh báo.
- Cần một tập cảnh báo mới có nhãn, chưa dùng khi phát triển, để kiểm độc lập.
