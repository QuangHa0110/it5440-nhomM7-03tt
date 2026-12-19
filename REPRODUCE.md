# Tái lập thực nghiệm

Bảng truy xuất từng bảng/hình của bài báo: [Experiments/TRACEABILITY.md](Experiments/TRACEABILITY.md). Cấu hình các đợt chạy: [Experiments/protocols/RUNS.md](Experiments/protocols/RUNS.md).

## 1. Kiểm tra môi trường (không cần mô hình)

Chạy ba kịch bản trong [USAGE.md](USAGE.md) và `uv run pytest` trong `Code/`. Ba kịch bản dùng luật trong kho nên không cần tải gì thêm ngoài thư viện.

Để chạy lại phần gọi mô hình mà không cần khóa, dùng [replay mode](USAGE.md#live-mode-và-replay-mode) trên thư mục đã ghi ở một lượt live. Các đợt thực nghiệm đã công bố **không có** thư mục này, nên không chạy lại được bằng replay.
Phần cơ chế replay được kiểm chứng bằng `cd Code && uv run pytest tests/llm/test_replay.py` (dùng mô hình kịch bản, không gọi mạng).

## 2. Tính lại chỉ số từ dữ liệu đã lưu

Chạy từ gốc kho:

```bash
python Experiments/evaluation_scripts/bang_dot_13_12.py
```

Kết quả mong đợi: 99 cảnh báo, B và C trùng nhãn 72, kappa 0,494, kèm bảng chéo, bảng theo ngữ cảnh và theo nhóm luật trùng với bài báo.

Khoảng Wilson và McNemar của các số đếm trong báo cáo tính lại được bằng lệnh dưới, kết quả lưu ở [thong-ke-tinh-lai.txt](Experiments/tables/thong-ke-tinh-lai.txt). Lệnh này chỉ kiểm phép tính: số đếm được chép từ báo cáo, không tái tạo từ dữ liệu thô.

```bash
python Experiments/evaluation_scripts/tinh_lai_thong_ke.py
```

| Phần | Tính lại được từ kho? |
|---|---|
| So sánh B/C của 99 cảnh báo ngày 13/12 | Có, lệnh ở trên |
| Đối chiếu với nhãn người (200 ca) | Không: dữ liệu công ty. Nhóm dùng `pr_triage.evaluation.sheet_kappa` và `model_vs_human` |
| BenchmarkJava, mã nguồn mở, đo dao động | Không: đầu ra gốc đợt 18/11 không còn |
| Đợt thử trên PR (22 PR) | Không: đếm tay |

## 3. Chạy lại toàn bộ

Chạy lại chỉ cho kết quả **gần đúng**, không tái lập được số đã công bố.

Đã có: mã công cụ, cấu hình khóa trong `Code/configs/eval/` (model, bán kính, luật tự viết, mã băm), cách chọn mốc quét trong [kịch bản 18/11](Code/docs/test-records/2026-11-18/scenarios/03-kich-ban-danh-gia-oss.md).

Còn thiếu:

- 29 luật registry (không phân phối được; `manifest.json` chỉ giữ mã băm);
- danh sách commit đã quét của sáu dự án và danh sách 147 ca BenchmarkJava;
- tag `eval-freeze-1` chỉ có trong kho phát triển;
- đường gọi mô hình dùng ở công ty và trong đợt quét 13–14/12.

Cần thêm khóa API. Kết quả mô hình có dao động: trong lần chạy ba lượt trên 90 cảnh báo, B đổi nhãn 12%, C đổi 22%.

## Bảng đối chiếu kết luận

Xem [Experiments/README.md](Experiments/README.md).
