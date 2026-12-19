# Cài đặt

## Yêu cầu

- Git, Python 3.12 trở lên, [uv](https://docs.astral.sh/uv/).
- Semgrep 1.185.0 trở lên (nằm trong nhóm phụ thuộc phát triển, `uv sync` cài sẵn).
- Docker (tùy chọn). Không cần GPU khi gọi mô hình qua API.
- Đã kiểm tra trên Windows 11 với Python 3.14. Mức tối thiểu chưa xác định. Số đo trên một máy (Intel Core i5-8265U, 4 nhân, RAM 31,8 GB, 19/12/2026): một lượt quét demo mất khoảng 18 giây, bộ nhớ đỉnh khoảng 0,5 GB; môi trường `.venv` sau `uv sync` chiếm khoảng 670 MB. Chưa thử trên Linux, macOS hoặc máy ít RAM hơn.

## Các bước

```bash
git clone https://github.com/QuangHa0110/it5440-nhomM7-03tt.git
cd it5440-nhomM7-03tt/Code
uv sync
uv run python scripts/fetch_semgrep_rules.py --frozen   # tải bộ luật đã khóa mã băm
```

Phiên bản thư viện được khóa trong `Code/uv.lock`.

**Lưu ý về bộ luật `p/default`.** Semgrep Registry đã cập nhật bộ này sau ngày khóa (23/11/2026): bản tải ngày 14/12 có mã băm khác, nên lệnh `--frozen` ở trên có thể báo lệch và dừng. Bộ luật cũ không được phân phối kèm kho. Các kịch bản trong [USAGE.md](USAGE.md) không phụ thuộc vào bước này.

Nếu `--frozen` báo lệch và bạn cần chạy với `p/default`, tải bản hiện hành:

```bash
uv run python scripts/fetch_semgrep_rules.py
```

Lệnh này ghi mã băm mới vào `configs/semgrep/rulesets.lock` trên máy bạn để công cụ chấp nhận bộ luật vừa tải. Kết quả quét có thể khác số liệu trong báo cáo, vốn dùng bản khóa ngày 23/11/2026. Không commit thay đổi này nếu muốn giữ khóa gốc.

## Cấu hình mô hình

Sao chép `Code/.env.example` thành `Code/.env`, điền `PR_TRIAGE_LLM_BASE_URL`, `PR_TRIAGE_LLM_API_KEY`, `PR_TRIAGE_LLM_MODEL` (API kiểu OpenAI, kể cả máy chủ tại chỗ). Không commit `.env`.

Tệp mẫu mặc định trỏ tới Ollama tại chỗ (`http://localhost:11434`): cần cài, chạy Ollama và kéo mô hình trước, nếu không lượt chạy kết thúc ở trạng thái `degraded`. Khi dùng endpoint ngoài máy (đám mây), phải đặt thêm `PR_TRIAGE_LLM_ALLOW_EXTERNAL=1`, nếu không công cụ từ chối gửi mã và nhận định là `unknown`; lý do ghi trong `triage-result.json`. Chỉ bật khi được phép gửi mã ra ngoài.

Chế độ chỉ quét (`--variants none`) không cần mô hình.

## Kiểm tra cài đặt

```bash
uv run pr-triage --version
uv run pytest
```

Kiểm tra nhanh, không cần khóa API (vài giây đến một phút):

```bash
uv run pr-triage --version
uv run pytest tests/llm/test_replay.py
```

Bộ kiểm thử gồm 452 ca, trong đó 1 ca gọi mô hình thật bị bỏ qua khi không có khóa API; chạy khoảng 12–20 phút tùy máy (lần chạy thứ hai ngày 18/12 trên máy đang tải mất khoảng 20 phút). **Chạy qua `uv run`**: nếu gọi `pytest` trực tiếp mà `semgrep` không nằm trên `PATH`, 7 ca cần Semgrep bị bỏ qua mà không báo lỗi (khoảng 376 đạt, 7 bỏ qua). Lần chạy đủ ngày 18/12/2026: 451 đạt, 1 bỏ qua, không ca nào thất bại.

## Docker và tích hợp

Trước đó phải tải bộ luật (xem [Các bước](#các-bước)) vì image không chứa luật. Từ thư mục `Code/`: `docker compose -f deploy/docker-compose.yml up --build`. Xem [GitHub App](Code/docs/github-app.md) và [Jenkins](Code/deploy/jenkins/README.md). Bản Docker chưa được chạy lại trong đợt kiểm tra này.

## Lỗi thường gặp

| Hiện tượng | Cách xử lý |
|---|---|
| Không tìm thấy bộ luật, hoặc `--frozen` báo lệch | Xem lưu ý về bộ luật `p/default` ở trên, hoặc truyền `--rules` |
| Lỗi mã hóa ký tự trên Windows | Đặt `PYTHONUTF8=1`. Cảnh báo `UnicodeDecodeError` trong luồng đọc khi chạy test không làm test thất bại |
| Không có `make` trên Windows | Chạy trực tiếp các lệnh `uv run` ở trên |
