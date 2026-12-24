# Cấu hình các đợt chạy — bản tổng hợp

Cập nhật 23/12/2026. Bảng này gom các giá trị đã ghi rải rác trong báo cáo, bài báo và `Code/configs/eval/`; ô “không có bản ghi” nghĩa là kho không có bằng chứng xác nhận, **không phải** giá trị mặc định. Cấu hình máy và kết quả chi tiết: [Experiments/README.md](../README.md), [báo cáo](../../Report/Bao_cao_tieu_luan.pdf) Chương 4.

| Đợt | Dữ liệu | Mô hình / prompt | Bộ luật | Cửa sổ B | Ghi chú |
|---|---|---|---|---|---|
| Thử trên PR tại Z (2 tuần) | 3 kho Java, 22 PR, 17 cảnh báo mới | Claude Sonnet 5.5; prompt v1 | Semgrep CE 1.185.0, `p/default` 1.074 luật, khóa bằng mã băm | 10 dòng mỗi phía | Đường gọi `claude -p` dùng ở đợt này không có trong kho (client trong kho viết sau, ngày 19/12); thời gian 26/11–10/12/2026 theo giấy xác nhận ngày 22/12/2026 |
| Quét ghép cặp 13/12 | 10 kho Z, 99 cảnh báo | `claude-sonnet-5-5` qua `claude -p` (Claude Code 2.1.201); prompt v1 | Semgrep CE 1.185.0, `p/default` 1.074 luật | 40 dòng | Theo tệp kết quả đã lưu: thời hạn trích của C 5 giây; R05, R07 đã quét, không có cảnh báo; người chạy không được ghi |
| Quét ghép cặp 14/12 | 41 dự án khác, 262 cảnh báo; mẫu phân tầng 101 ca | như đợt 13/12 (theo tệp kết quả đã lưu) | Semgrep CE 1.185.0, `p/default` 1.074 luật | 40 dòng | Thời hạn trích của C 5 giây. Cách chọn mẫu: theo luật và việc B/C khác nhãn, tối đa 12/dự án; có trọng số |
| BenchmarkJava | OWASP 1.2; 147 ca, 163 cảnh báo được chấm (24 loại) | `deepseek/deepseek-v4.1-flash-1017`; prompt v1 | 3 luật tự viết + 29 luật registry (CWE-22, 78, 79, 89, 90, 643) | 40 dòng | Cấu hình `eval-freeze-1`; [manifest.json](../../Code/configs/eval/manifest.json); ngữ cảnh C dùng bản [eval-freeze-1-context-java.yml](eval-freeze-1-context-java.yml) |
| Mã nguồn mở | 6 kho Java; tập đánh giá 121 cảnh báo (99 sai, 13 thật, 9 chưa rõ — nhãn AI) | như BenchmarkJava | như BenchmarkJava | 40 dòng | Dev: OFBiz, OpenCms, JSPWiki; eval: DSpace, OpenMRS Core, Roller; đầu ra gốc đã mất |
| Lặp đo dao động (mã nguồn mở) | 90 cảnh báo, 3 lần | như trên, tắt cache | như trên | 40 dòng | B đổi nhãn 11/90, C đổi 20/90; kết quả gốc không còn |
| PR mã nguồn mở 19/12 | 7 dự án Java, 368 PR; mẫu 40 cảnh báo; 3 lượt mỗi cách | `claude-sonnet-5-5` qua `claude -p`; prompt v1; không đặt được nhiệt độ, hạt giống | `p/default` tải ngày 15/12, SHA-256 `4a43258cf315397d8c8b676f206573a6083b4e72ec6caa9f9195985bc6c6445f` (khác bản khóa `9c76333a…`), và bộ quét secret | 10 dòng | 240 lượt gọi, 0 lỗi; chi phí, thời gian từ 160 lượt của lượt 2 và 3; [quy trình](pr-ma-nguon-mo.md) |
| Mẫu có luồng dữ liệu 19/12 | Quét cả kho 7 dự án trên; mẫu 33 cảnh báo; 3 lượt mỗi cách | như trên | như trên | 10 dòng | 198 lượt gọi, 0 lỗi; bộ trích C đã sửa lỗi hết thời gian, thời hạn 5 giây |
| So sánh bộ lọc v1 và v2, 19–20/12 | 200 cảnh báo có nhãn người của hai đợt 13/12 và 14/12, quét lại khớp 200/200 | `claude-sonnet-5-5` qua client `claude -p` trong kho; prompt v1 và v2; 3 lượt, 4 cấu hình | `p/default` tải ngày 15/12, SHA-256 `4a43258cf315397d8c8b676f206573a6083b4e72ec6caa9f9195985bc6c6445f` (khác bản khóa) | 10 dòng | 0 lượt gọi lỗi; mã v2 khóa trước khi chạy; [chi tiết](../raw_results/2026-12-20-v1-v2/README.md) |
| Bộ lọc v3 (20/12) và v4 (22/12) | 200 cảnh báo công ty đã lưu của đợt 13–14/12 (3 lượt); 35 ca mã nguồn mở (1 lượt, 22/12) | `claude-sonnet-5-5` qua `claude -p`; prompt v3, v4 | cảnh báo đã lưu, không quét lại công ty | 10 dòng | [công ty](../raw_results/2026-12-22-v3-v4-cong-ty/README.md), [mã nguồn mở](../raw_results/2026-12-22-v3-v4-ma-nguon-mo/README.md) |
| Phỏng vấn lập trình viên 15/12 | 5 người D1–D5 | — | — | — | [Survey/README.md](../../Industrial_Evaluation/Survey/README.md); [mẫu phiếu trắng](../../Industrial_Evaluation/Survey/phieu-phong-van.md) |

## Các ghi chú còn thiếu

- Thời gian đợt thử (26/11–10/12/2026) lấy theo giấy xác nhận ngày 22/12/2026, không phải nhật ký của nhóm.
- Cấu hình hai đợt quét 13–14/12 (mô hình, prompt, bán kính B, thời hạn trích của C) được lấy lại từ tệp kết quả đã lưu, không đưa lên kho; người chạy không được ghi. Đây không phải bản khóa cấu hình trước khi chạy.
- Không có nhật ký số lần gọi, số lần thử lại, thời gian và chi phí thực tế của đợt công ty.
- Các đợt công ty trước ngày 19/12 gọi mô hình qua `claude -p`; client đó không có trong kho. Kho có một client `claude -p` viết ngày 19/12 cho đợt mã nguồn mở, không phải bản công ty đã dùng. Vì vậy không thể khẳng định chúng dùng các mặc định của mã hiện tại.

## Mặc định của đường gọi mô hình trong mã hiện tại

`llm/config.py` và `llm/engine.py`: temperature 0, seed 0, max_tokens 1500, thời gian chờ 120 giây, tối đa 3 lần thử HTTP (429/5xx/lỗi mạng), tối đa 2 lần gọi mô hình cho một cảnh báo (lần hai để sửa JSON), ngân sách mặc định 200.000 token mỗi lượt chạy (`--budget-pr-tokens`). Client `claude-cli:` không đặt được temperature và seed. Đây là mặc định của mã phát hành, không phải bản ghi xác nhận các đợt công ty đã dùng đúng các giá trị này.
