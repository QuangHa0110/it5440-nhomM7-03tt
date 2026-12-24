# Tái lập thực nghiệm

Bảng truy xuất từng bảng/hình của bài báo: [Experiments/TRACEABILITY.md](Experiments/TRACEABILITY.md). Cấu hình các đợt chạy: [Experiments/protocols/RUNS.md](Experiments/protocols/RUNS.md).

## 1. Kiểm tra môi trường (không cần mô hình)

Chạy ba kịch bản trong [USAGE.md](USAGE.md) và `uv run pytest` trong `Code/`. Ba kịch bản dùng luật trong kho nên không cần tải gì thêm ngoài thư viện.

Để chạy lại phần gọi mô hình mà không cần khóa, dùng [replay mode](USAGE.md#live-mode-và-replay-mode) trên thư mục đã ghi ở một lượt live. Kho kèm một thư mục đã ghi trên kho demo ([cách chạy](USAGE.md#replay-ngay-với-nhận-định-có-sẵn-trong-kho)). Các đợt thực nghiệm ở công ty, BenchmarkJava và mã nguồn mở ngày 18/11 **không có** thư mục này, nên không chạy lại được bằng replay.
Phần cơ chế replay được kiểm chứng bằng `cd Code && uv run pytest tests/llm/test_replay.py` (dùng mô hình kịch bản, không gọi mạng).

## 2. Tính lại chỉ số từ dữ liệu đã lưu

Chạy từ gốc kho:

```bash
python Experiments/evaluation_scripts/bang_dot_13_12.py
```

Kết quả mong đợi: 99 cảnh báo, B và C trùng nhãn 72, kappa 0,494, kèm bảng chéo, bảng theo ngữ cảnh và theo nhóm luật trùng với bài báo.

Đợt mã nguồn mở ngày 19/12 (mốc không có bot, trích ngữ cảnh, độ ổn định, chi phí, thời gian):

```bash
python Experiments/evaluation_scripts/bang_pr_mo_19_12.py
```

Kết quả mong đợi trùng với [pr-mo-19-12.txt](Experiments/tables/pr-mo-19-12.txt). Phần 6 đối chiếu với nhãn người, tính từ nhãn và nhận định từng lượt của 35 ca có nhãn. 38 ca chưa có nhãn chỉ có số tổng hợp và mã băm.

Khoảng Wilson và McNemar của các số đếm trong báo cáo tính lại được bằng lệnh dưới, kết quả lưu ở [thong-ke-tinh-lai.txt](Experiments/tables/thong-ke-tinh-lai.txt). Lệnh này chỉ kiểm phép tính: số đếm được chép từ báo cáo, không tái tạo từ dữ liệu thô.

```bash
python Experiments/evaluation_scripts/tinh_lai_thong_ke.py
```

Kiểm các nguồn sai lệch của bộ trích C nêu ở Mục 2.4.5 của báo cáo (cần cài công cụ trước, không gọi mô hình):

```bash
cd Code && uv run python ../Experiments/evaluation_scripts/kiem_sai_lech_c.py
```

| Phần | Tính lại được từ kho? |
|---|---|
| So sánh B/C của 99 cảnh báo ngày 13/12 | Có, lệnh ở trên |
| Mốc không có bot, hết thời gian của C, chi phí, thời gian (19/12) | Có, từ dữ liệu từng dòng |
| Độ ổn định, tỉ lệ có kết luận (19/12) | Một phần: số tổng hợp cho cả hai mẫu, từng lượt chỉ cho 35 ca có nhãn |
| Đối chiếu với nhãn người trên 35 ca mã nguồn mở (19/12) | Có, phần 6 của `bang_pr_mo_19_12.py` |
| Đối chiếu với nhãn người (200 ca) | Không: dữ liệu công ty. Nhóm dùng `pr_triage.evaluation.sheet_kappa` và `model_vs_human` |
| So sánh bộ lọc v1 và v2 (200 ca) | Không: dữ liệu công ty. Kho có mã v2 (`--filter v2`), kiểm thử và [số tổng hợp](Experiments/raw_results/2026-12-20-v1-v2/README.md) |
| BenchmarkJava, mã nguồn mở, đo dao động | Không: đầu ra gốc đợt 18/11 không còn |
| Đợt thử trên PR (22 PR) | Không: đếm tay |

## 3. Chạy lại toàn bộ

Chạy lại chỉ cho kết quả **gần đúng**, không tái lập được số đã công bố.

Đã có: mã công cụ, cấu hình khóa trong `Code/configs/eval/` (model, bán kính, luật tự viết, mã băm), cách chọn mốc quét trong [kịch bản 18/11](Code/docs/test-records/2026-11-18/scenarios/03-kich-ban-danh-gia-oss.md).

Còn thiếu:

- 29 luật registry (không phân phối được; `manifest.json` chỉ giữ mã băm);
- danh sách commit đã quét của sáu dự án và danh sách 147 ca BenchmarkJava;
- tag `eval-freeze-1` chỉ có trong kho phát triển;
- đường gọi mô hình đã dùng ở công ty và trong đợt quét 13–14/12. Kho có client `claude -p` viết ngày 19/12 (`Code/src/pr_triage/llm/claude_cli.py`), không phải bản đã dùng ở các đợt đó.

Riêng đợt 19/12, danh sách PR kèm mã commit nằm ở [pr-da-quet.tsv](Experiments/raw_results/2026-12-19-pr-mo/pr-da-quet.tsv), quy trình ở [pr-ma-nguon-mo.md](Experiments/protocols/pr-ma-nguon-mo.md). Bộ luật phải tự tải và có thể khác bản đã dùng.

Cần thêm khóa API hoặc Claude Code đã đăng nhập. Kết quả mô hình có dao động: trong lần chạy ba lượt trên 90 cảnh báo, B đổi nhãn 12%, C đổi 22% (DeepSeek); đợt 19/12 với Claude Sonnet 5.5 là 5–12%; trên 200 cảnh báo công ty, B đổi 16%.

## Bảng đối chiếu kết luận

Xem [Experiments/README.md](Experiments/README.md).
