# Thành phần bên thứ ba và cấu hình mô hình

## Thư viện và công cụ

Phiên bản theo `uv.lock`; giấy phép theo siêu dữ liệu gói đã cài.

| Thành phần | Phiên bản | Giấy phép | Dùng để |
|---|---|---|---|
| Semgrep CE | 1.185.0 | LGPL-2.1-or-later | Công cụ quét |
| tree-sitter, tree-sitter-java | 0.26.1, 0.23.5 | MIT | Phân tích cú pháp cho cách C |
| LangGraph | 1.2.21 | MIT | Đồ thị các bước nhận định |
| httpx | 0.28.1 | BSD-3-Clause | Gọi API mô hình và máy chủ git |
| FastAPI, uvicorn | 0.141.1, 0.54.0 | MIT, BSD-3-Clause | Nhận webhook |
| PyJWT | 2.15.1 | MIT | Xác thực GitHub App |
| PyYAML | 6.0.3 | MIT | Đọc cấu hình |
| SciPy, statsmodels | 1.18.1, 0.15.0 | BSD-3-Clause | Thống kê |
| pytest, ruff, mypy | 9.2.0, 0.17.5, 2.4.1 | MIT | Kiểm thử và kiểm tra mã |

Nền tảng: Python (ảnh Docker `python:3.12-slim`), Git, SQLite, Docker và Jenkins khi triển khai.

Bộ luật `p/default` của Semgrep Registry tải về khi cài, không phân phối kèm kho; xem điều khoản của Semgrep trước khi dùng tại doanh nghiệp.

## Mô hình

| Lượt chạy | Mô hình | Phiên bản prompt |
|---|---|---|
| Đợt thử trên PR ở công ty Z | Claude Sonnet 5.5 | v1 |
| Quét ghép cặp ở công ty Z (13/12, 14/12) | `claude-sonnet-5-5` qua `claude -p` (theo tệp kết quả đã lưu) | v1 |
| PR mã nguồn mở (19/12) | `claude-sonnet-5-5` qua `claude -p` | v1 |
| So sánh bộ lọc v1 và v2 (19–20/12) | `claude-sonnet-5-5` qua `claude -p` | v1 và v2 |
| So sánh bộ lọc v3 (20/12), v4 (22/12) | `claude-sonnet-5-5` qua `claude -p` | v3, v4 |
| BenchmarkJava, mã nguồn mở | `deepseek-v4.1-flash-1017` | v1 |
| Thử đầu cuối với Gitea, GitLab (23/11) | `qwen2.5-coder:3b` qua Ollama 0.17.0 | v1 |

Các lượt trên mã công ty dùng gói thuê bao cá nhân Claude Pro (kiểm tra ngày 23/12/2026), không qua API. Thiết lập dùng dữ liệu để huấn luyện tại thời điểm chạy chưa được ghi lại; thời hạn lưu phụ thuộc thiết lập đó (30 ngày nếu tắt, 5 năm nếu bật). Chi tiết: [AI_USAGE.md](../../AI_USAGE.md).

Cấu hình mặc định của đường gọi API trong kho (`llm/config.py`, `llm/client.py`, `llm/engine.py`):

| Tham số | Giá trị |
|---|---|
| `temperature`, `seed` | 0, 0 (nhà cung cấp có thể không tuân theo, đầu ra vẫn dao động) |
| `max_tokens` | 1500 |
| Thời gian chờ mỗi yêu cầu | 120 giây |
| Thử lại HTTP (429, 5xx, lỗi mạng) | tối đa 3 lần, chờ tăng dần |
| Số lần gọi cho một cảnh báo | tối đa 2 (lần hai để sửa đầu ra sai cấu trúc) |
| Ngân sách token mỗi lượt chạy | 200.000 (`--budget-pr-tokens`) |

Prompt nằm trong [`llm/prompt.py`](../src/pr_triage/llm/prompt.py). Cấu hình khóa khi đánh giá: [`configs/eval/manifest.json`](../configs/eval/manifest.json).

## Số liệu sử dụng đã đo

Ở đợt thử trên PR: khoảng 10.000–20.000 token mỗi PR, một lượt Jenkins mất 5–10 phút, tối đa 14 phút. Chi phí tiền **chưa tách được** vì dùng gói thuê bao Claude.

## Số lượt nhận định của từng thí nghiệm

Tính từ số cảnh báo nhân hai cách (B, C). Không có nhật ký đếm lời gọi, nên **chưa gồm** lần gọi lại khi đầu ra sai cấu trúc, thử lại HTTP và các phần chạy lại.

| Thí nghiệm | Cảnh báo | Lượt nhận định |
|---|---|---|
| Đợt thử trên PR ở công ty Z | 17 | 34 |
| Quét ghép cặp ngày 13/12 | 99 | 198 |
| Quét ghép cặp ngày 14/12 | 262 | 524 |
| BenchmarkJava | 163 (được chấm; 24 cảnh báo lớp khác bị loại) | 326 |
| Mã nguồn mở | 121 | 242 |
| Đo dao động: ba lượt | 90 | 540 |
