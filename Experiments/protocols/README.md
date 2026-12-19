# Giao thức thực nghiệm

| Nội dung | Nơi ghi |
|---|---|
| Câu hỏi, chỉ số, phép đo | Chương 4 [báo cáo](../../Report/Bao_cao_tieu_luan.pdf) |
| Tiêu chí và quy trình gán nhãn | Phụ lục tiêu chí gán nhãn của báo cáo |
| Cấu hình khóa cho đánh giá (mô hình, bán kính, ngưỡng, mã băm) | [Code/configs/eval/](../../Code/configs/eval/) |
| Quy trình đợt PR mã nguồn mở 19/12, kèm các thay đổi có ghi ngày | [pr-ma-nguon-mo.md](pr-ma-nguon-mo.md) |
| Kịch bản đánh giá mã nguồn mở | [Hồ sơ 18/11](../../Code/docs/test-records/2026-11-18/scenarios/03-kich-ban-danh-gia-oss.md) |

Đối chứng: cách A (chỉ công cụ quét, giữ mọi cảnh báo), cách B (LLM với cửa sổ mã), cách C (LLM với ngữ cảnh luồng dữ liệu).

Đợt quét 13/12 và 14/12 ở công ty **không** có cấu hình khóa trong kho.

## Cấu hình đóng băng `eval-freeze-1`

`Code/configs/context/java.yml` đã được mở rộng thêm sink sau khi đóng băng (19/11 và 21/11/2026), nên mã băm của tệp hiện tại không khớp `Code/configs/eval/manifest.json`. Bản đúng lúc đóng băng là [eval-freeze-1-context-java.yml](eval-freeze-1-context-java.yml) (SHA-256 bắt đầu `c4ef05e9`, xuống dòng LF). Muốn chạy lại phép đo BenchmarkJava hay mã nguồn mở, dùng bản này thay cho tệp hiện tại. Các tệp còn lại trong manifest khớp.
