# Bộ lọc v3 và v4 trên 35 cảnh báo mã nguồn mở có nhãn người (22/12/2026)

Trạng thái: **thăm dò; tính lại được từ kho**.

```
python Experiments/evaluation_scripts/bang_pr_mo_v3_v4.py
```

| Cấu hình | Kết luận đúng | Cảnh báo sai được thu gọn | Cảnh báo thật được giữ | Chưa rõ |
|---|---|---|---|---|
| v1, chỉ cách B | 19/35 | 17/33 | 2/2 | 16 |
| v1, chỉ cách C | 25/35 | 23/33 | 2/2 | 10 |
| v2 | 26/35 | 24/33 | 2/2 | 9 |
| v3 | 34/35 | 32/33 | 2/2 | 0 |
| v4 | 34/35 | 32/33 | 2/2 | 0 |
| Mốc: thu gọn tất cả | 33/35 | 33/33 | 0/2 | 0 |

Kết luận đúng là giữ cảnh báo Thật hoặc thu gọn cảnh báo Sai. "Chưa rõ" không được tính là đúng. Kết quả cũng lưu ở [tables/pr-mo-v3-v4.txt](../../tables/pr-mo-v3-v4.txt).

## Cách chạy

- Cùng 35 cảnh báo (D01–D20, O01–O15) và nhãn cuối trong [nhan-35-ca.tsv](../2026-12-19-pr-mo/nhan-35-ca.tsv).
- v3 và v4: chạy ngày 22/12 bằng mã của nhánh này (`--filter v3`, `--filter v4`; mã băm `src/pr_triage` là `6cfd2beb6d5c82672d85531aa91650368f6d3a190eb5daad09ba19c6811581f7`, 102 tệp), mô hình `claude-sonnet-5-5` qua `claude -p`, cửa sổ B 10 dòng, gọi B trước và chỉ gọi C khi B chưa rõ, một lượt. Không lượt gọi nào lỗi và không ca nào phải gọi C. Sau khi đo (23/12), mã thêm mẫu che mật khẩu trong chuỗi kết nối.
- Cảnh báo được quét lại bằng bộ luật `p/default` bản khóa, trên các PR dựng lại theo từng tệp tại đúng commit. Cả 35 ca ghép được theo tệp, dòng và luật.
- v1 và v2: đa số ba lượt, lấy từ `nhan-35-ca.tsv` (chạy 19–20/12, bộ luật `p/default` tải ngày 15/12).
- Nhận định từng ca của v3 và v4: [nhan-dinh-v3-v4.tsv](nhan-dinh-v3-v4.tsv). Chương trình điều phối đợt chạy này nằm ngoài kho (nó vượt lỗi đường dẫn dài trên Windows), nên chưa chạy lại được toàn bộ đợt từ kho.

## Cách đọc

- Nhãn của tập này không được dùng khi thiết kế v3 (ADR 0022, D7) hay v4 (ADR 0023: rút ra từ lỗi trên cảnh báo của công ty), nên với tập này cả hai là kiểm ngoài mẫu.
- Tập lệch: 33 Sai, 2 Thật. Thu gọn tất cả đã đúng 33/35, nên phần hơn mốc đó của v3 và v4 chỉ là một ca. Điều đo được rõ nhất: số cảnh báo sai được thu gọn tăng từ 17/33 (v1, cách B) lên 32/33, vẫn giữ đủ 2/2 cảnh báo thật.
- v4 cho đúng nhận định của v3 trên cả 72 cảnh báo đã chạy, nên các thay đổi của v4 không tạo khác biệt trên mã nguồn mở.
- Hai người gán nhãn mới đạt kappa 0,29 và 8 ca lệch do nhóm trưởng phân xử không mù ([xem đợt 19/12](../2026-12-19-pr-mo/README.md)). Điều kiện chạy của v3, v4 cũng khác v1, v2 (bộ luật, cách dựng PR, số lượt).
- v3 và v4 mới chạy một lượt, chưa đo độ ổn định.
- 37 cảnh báo còn lại, số tạm chờ phân xử: ngày 23/12 hai người gán trên hai phiếu riêng, không kèm nhận định của công cụ; trùng nhãn 32/37 ca, kappa 0,78. Trên 29 ca cả hai cùng Thật hoặc Sai, v4 đúng 25/29 (86,2%; Wilson 69,4–94,5%), thu gọn 17/17 cảnh báo sai, thu gọn nhầm 4/12 cảnh báo thật; thu gọn tất cả đúng 17/29. Năm ca lệch chưa phân xử và chưa kiểm chứng được việc gán không dùng công cụ AI, nên không gộp với 35 ca ở trên. Nhãn và nhận định từng ca chưa đưa vào kho cho tới khi phân xử xong, nên số này chưa tính lại được từ kho.
- Số tổng hợp của v3 và v4 trên cảnh báo của công ty Z ở [đợt công ty](../2026-12-22-v3-v4-cong-ty/README.md), không gộp với số ở đây.
