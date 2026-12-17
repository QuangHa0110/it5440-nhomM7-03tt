# IT5440 – Nhóm 7 – Đề tài 3TT

**Phân tích chương trình hướng bảo mật (Chương 11) – Hướng đánh giá triển khai thực tế**

Học phần IT5440 Nguyên lý và kỹ thuật phân tích chương trình, học kỳ 2026.1, ĐHBK Hà Nội.

Mã nguồn công cụ `pr_triage` phiên bản 1.0.0: quét pull request bằng Semgrep, lấy cảnh báo mới, dùng LLM nhận định và ghi một bình luận. Đã chạy thử hai tuần tại một doanh nghiệp (gọi là **công ty Z**). Tổng quan bài nộp ở [README gốc](../README.md).

## Tài liệu

| Tài liệu | Nội dung |
|---|---|
| [Mục lục tài liệu](docs/README.md) | Thiết kế, quy trình phát triển và hồ sơ kiểm thử |
| [Tài liệu đề tài](docs/project/README.md) | Proposal hiện hành, yêu cầu môn học, khảo sát và bản nháp |
| [GitHub App](docs/github-app.md), [Jenkins](deploy/jenkins/README.md), [demo](docs/demo.md) | Cài đặt, vận hành và chạy thử |

## Chạy thử

```bash
make setup                      # môi trường uv và pre-commit
cp .env.example .env            # điền PR_TRIAGE_LLM_API_KEY và PR_TRIAGE_LLM_MODEL, không commit
make check                      # lint, mypy, test
make e2e                        # đầu cuối trên repo Java thử với cổng LLM thật
uv run pr-triage --help         # run, replay, publish, feedback, eval, serve
uv run pr-triage serve          # GitHub App, xem docs/github-app.md
docker compose -f deploy/docker-compose.yml up --build   # GitHub App qua Docker
python scripts/demo_repo.py --workdir /tmp/demo --dry-run   # bộ demo, xem docs/demo.md
```

Với dữ liệu của công ty Z, chỉ dùng mô hình tại chỗ hoặc khi Z đồng ý bằng văn bản (`PR_TRIAGE_LLM_ALLOW_EXTERNAL`). Xem [docs/architecture.md](docs/architecture.md) và [docs/adr/](docs/adr/).

## Cấu trúc thư mục

```
src/pr_triage/   mã: scan, normalize, context, llm, pipeline, bot, scm, store, app, triggers, evaluation, cli
tests/           kiểm thử tự động
configs/         luật Semgrep, prompt, schema, manifest khóa cho phép đo
demo/            kịch bản demo
deploy/          triển khai GitHub App và Jenkins
docs/            kiến trúc, ADR, hướng dẫn vận hành, hồ sơ kiểm thử
scripts/         tải bộ luật, dựng demo
```

## Quy tắc của kho

Kho **công khai**: không commit tên công ty Z, tên dự án nội bộ, mã nguồn, đường dẫn nội bộ, kết quả quét thô hay secret. Secret tìm thấy khi quét chỉ báo riêng cho công ty để thu hồi. Quy trình nhánh: [docs/git-workflow.md](docs/git-workflow.md).
