# Phân tích

| Phân tích | Chương trình | Dữ liệu |
|---|---|---|
| Trùng nhãn B/C, kappa, bảng theo ngữ cảnh và nhóm luật (13/12) | [bang_dot_13_12.py](../evaluation_scripts/bang_dot_13_12.py) | Có trong kho |
| Mốc không có bot, hết thời gian của C, độ ổn định, chi phí (19/12) | [bang_pr_mo_19_12.py](../evaluation_scripts/bang_pr_mo_19_12.py) | Có trong kho; nhận định từng lượt chỉ có cho 35 ca có nhãn |
| Tỉ lệ, khoảng tin cậy Wilson, McNemar, bootstrap | [Code/src/pr_triage/evaluation/](../../Code/src/pr_triage/evaluation/) | Cần đầu ra của đợt đánh giá |
| Đối chiếu nhãn người | `model_vs_human.py`, `sheet_kappa.py` trong thư mục trên | Dữ liệu công ty, không công khai |
| So sánh bộ lọc v1 và v2 (20/12) | Chương trình trong kho phát triển | [Số tổng hợp](../raw_results/2026-12-20-v1-v2/README.md); nhận định từng ca không công khai |
| Nguyên nhân "chưa rõ" của B và C trên 361 cảnh báo đã lưu (20/12), không cần nhãn | [phan_loai_chua_ro.py](../evaluation_scripts/phan_loai_chua_ro.py) | Dữ liệu công ty, không công khai; chương trình nhận đường dẫn qua tham số |
| Bảng kết luận đúng, sai của v1, v2, v3 theo nhãn người, khoảng tin cậy Wilson và bootstrap theo dự án | [filter_table.py](../../Code/src/pr_triage/pipeline/filter_table.py) | Cần thư mục kết quả `pr-triage run` và tệp nhãn; dữ liệu công ty, không công khai |

Chương trình giữ ở `evaluation_scripts/` và `Code/`; thư mục này chỉ dẫn đường.
