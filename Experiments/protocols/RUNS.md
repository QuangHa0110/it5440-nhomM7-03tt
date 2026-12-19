# Cấu hình các đợt chạy — bản tổng hợp

Cập nhật 18/12/2026. Bảng này gom các giá trị đã ghi rải rác trong báo cáo, bài báo và `Code/configs/eval/`; ô “không có bản ghi” nghĩa là kho không có bằng chứng xác nhận, **không phải** giá trị mặc định. Cấu hình máy và kết quả chi tiết: [Experiments/README.md](../README.md), [báo cáo](../../Report/Bao_cao_tieu_luan.pdf) Chương 4.

| Đợt | Dữ liệu | Mô hình / prompt | Bộ luật | Cửa sổ B | Ghi chú |
|---|---|---|---|---|---|
| Thử trên PR tại Z (2 tuần) | 3 kho Java, 22 PR, 17 cảnh báo mới | Claude Sonnet 5.5; prompt v1 | Semgrep CE 1.185.0, `p/default` 1.074 luật, khóa bằng mã băm | 10 dòng mỗi phía | Đường gọi `claude -p` dùng ở đợt này không có trong kho; ngày bắt đầu/kết thúc không ghi |
| Quét ghép cặp 13/12 | 10 kho Z, 99 cảnh báo | Claude; prompt v1 (theo bài báo) | `p/default` | **không có bản ghi** | Bản ghi đầy đủ về mô hình, bán kính, thời hạn C: không có; R05, R07 không có cảnh báo |
| Quét ghép cặp 14/12 | 41 dự án khác, 262 cảnh báo; mẫu phân tầng 101 ca | **không có bản ghi** | `p/default` | **không có bản ghi** | Cách chọn mẫu: theo luật và việc B/C khác nhãn, tối đa 12/dự án; có trọng số |
| BenchmarkJava | OWASP 1.2; 147 ca, 163 cảnh báo được chấm (24 loại) | `deepseek/deepseek-v4.1-flash-1017`; prompt v1 | 3 luật tự viết + 29 luật registry (CWE-22, 78, 79, 89, 90, 643) | 40 dòng | Cấu hình `eval-freeze-1`; [manifest.json](../../Code/configs/eval/manifest.json); ngữ cảnh C dùng bản [eval-freeze-1-context-java.yml](eval-freeze-1-context-java.yml) |
| Mã nguồn mở | 6 kho Java; tập đánh giá 121 cảnh báo (99 sai, 13 thật, 9 chưa rõ — nhãn AI) | như BenchmarkJava | như BenchmarkJava | 40 dòng | Dev: OFBiz, OpenCms, JSPWiki; eval: DSpace, OpenMRS Core, Roller; đầu ra gốc đã mất |
| Lặp đo dao động (mã nguồn mở) | 90 cảnh báo, 3 lần | như trên, tắt cache | như trên | 40 dòng | B đổi nhãn 11/90, C đổi 20/90; kết quả gốc không còn |
| Phỏng vấn lập trình viên 15/12 | 5 người D1–D5 | — | — | — | [Survey/README.md](../../Industrial_Evaluation/Survey/README.md); [mẫu phiếu trắng](../../Industrial_Evaluation/Survey/phieu-phong-van.md) |

## Các ghi chú còn thiếu

- Ngày bắt đầu và kết thúc chính xác của hai tuần thử tại Z chưa được ghi.
- Không có bản ghi đầy đủ cấu hình cho hai đợt quét ghép cặp 13–14/12 (mô hình, bán kính B, thời hạn trích của C, người chạy).
- Không có nhật ký số lần gọi, số lần thử lại, thời gian và chi phí thực tế của đợt công ty.
- Các đợt công ty gọi mô hình qua `claude -p`; client này không có trong kho. Vì vậy không thể khẳng định chúng dùng các mặc định của mã hiện tại.

## Mặc định của đường gọi mô hình trong mã hiện tại

`llm/config.py` và `llm/engine.py`: temperature 0, seed 0, max_tokens 1500, thời gian chờ 120 giây, tối đa 3 lần thử HTTP (429/5xx/lỗi mạng), tối đa 2 lần gọi mô hình cho một cảnh báo (lần hai để sửa JSON), ngân sách mặc định 200.000 token mỗi lượt chạy (`--budget-pr-tokens`). Đây là mặc định của mã phát hành, không phải bản ghi xác nhận các đợt công ty đã dùng đúng các giá trị này.
