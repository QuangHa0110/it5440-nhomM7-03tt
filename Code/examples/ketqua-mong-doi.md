# Kết quả mong đợi của ba kịch bản USAGE

Lấy từ lượt chạy ngày 19/12/2026 với bộ luật `configs/semgrep/java-injection.yml`, `--variants none` (không gọi mô hình), Semgrep 1.185.0. Lệnh chạy trong [USAGE.md](../../USAGE.md). Các giá trị `run_id`, `finding_id`, `fingerprint` và thời gian thay đổi theo lượt; so sánh các cột còn lại.

| Kịch bản | `status` | `new_findings` | `errors` | `verdicts` |
|---|---|---|---|---|
| 01 SQL injection | `ok` | 1 | 0 | `{"A:likely_true": 1}` |
| 02 Truy vấn có tham số | `ok` | 0 | 0 | `{}` |
| 04 Secret trong mã | `ok` | 2 | 0 | `{"A:likely_true": 2}` |

`tokens_in` và `tokens_out` đều bằng 0 vì không gọi mô hình.

## Cảnh báo trong `triage-result.json` (khóa `result.findings`)

| Kịch bản | Luật | CWE | Mức | Vị trí | Thông điệp (rút gọn) |
|---|---|---|---|---|---|
| 01 | `java-sql-concat-flow` | CWE-89 | medium | `src/demo/UserDao.java:28` | Chuỗi SQL được dựng bằng nối chuỗi rồi đưa vào câu truy vấn |
| 02 | (không có cảnh báo) | | | | |
| 04 | `secret.aws-access-key` | CWE-798 | high | `src/demo/Config.java:7` | Có thể là secret, giá trị đã được che |
| 04 | `secret.credential-assignment` | CWE-798 | high | `src/demo/Config.java:8` | Có thể là secret, giá trị đã được che |

Ở kịch bản 04, giá trị khóa không xuất hiện trong kết quả (được che trước khi lưu).

## Thời gian và bộ nhớ (một máy, ba lượt)

Máy đo: Intel Core i5-8265U (4 nhân, 8 luồng), RAM 31,8 GB, Windows 11 Pro, Python 3.14.7. Mỗi lượt mất 17,8–18,5 giây theo `duration_s` (23,5–24,3 giây tính cả khởi động), bộ nhớ đỉnh của tiến trình và các tiến trình con khoảng 490–510 MB. Một lần đo trên một máy, không phải yêu cầu tối thiểu.
