# Thực nghiệm

Bảng truy xuất từng bảng/hình của bài báo tới dữ liệu nguồn và lệnh kiểm chứng: [TRACEABILITY.md](TRACEABILITY.md). Cấu hình các đợt chạy: [protocols/RUNS.md](protocols/RUNS.md).

| Phần | Nơi lưu |
|---|---|
| Dữ liệu thô đã ẩn danh (công ty Z) | [raw_results/2026-12-13/](raw_results/2026-12-13/) |
| Đợt mã nguồn mở 19/12 | [raw_results/2026-12-19-pr-mo/](raw_results/2026-12-19-pr-mo/) |
| So sánh bộ lọc v1 và v2, 20/12 (chỉ số tổng hợp) | [raw_results/2026-12-20-v1-v2/](raw_results/2026-12-20-v1-v2/) |
| Bộ lọc v3 và v4 trên 35 ca mã nguồn mở có nhãn, 22/12 | [raw_results/2026-12-22-v3-v4-ma-nguon-mo/](raw_results/2026-12-22-v3-v4-ma-nguon-mo/) |
| Bộ lọc v3 và v4 trên 200 cảnh báo công ty, 22/12 (chỉ số tổng hợp) | [raw_results/2026-12-22-v3-v4-cong-ty/](raw_results/2026-12-22-v3-v4-cong-ty/) |
| Giao thức và cấu hình | Chương 4 [báo cáo](../Report/Bao_cao_tieu_luan.pdf), `Code/configs/eval/` |
| Chương trình đánh giá | `Code/src/pr_triage/evaluation/` |
| Dựng lại bảng đợt 13/12 và 19/12 | [evaluation_scripts/](evaluation_scripts/) |
| Hồ sơ kiểm thử | `Code/docs/test-records/` |

## Đối chiếu kết luận với minh chứng

Trạng thái:

- **Kiểm chứng được:** chạy lại được từ kho này.
- **Chỉ nhóm kiểm được:** cần dữ liệu công ty, không công khai.
- **Thăm dò:** đếm tay, mẫu nhỏ hoặc nhãn không do người gán.
- **Chưa tái lập được:** đầu ra gốc không còn.
- **Dự kiến:** chưa thực hiện.

| Kết luận | Bảng trong bài báo | Dữ liệu nguồn | Lệnh hoặc tệp kiểm chứng | Trạng thái |
|---|---|---|---|---|
| Đợt 13/12: B và C trùng nhãn 72/99, kappa 0,494; khác biệt theo ngữ cảnh và nhóm luật | Bảng chéo, ngữ cảnh, nhóm luật | [canh-bao-an-danh.tsv](raw_results/2026-12-13/canh-bao-an-danh.tsv) | `python Experiments/evaluation_scripts/bang_dot_13_12.py` | Kiểm chứng được |
| Công cụ cho đúng cảnh báo ở ba kịch bản | — | `Code/demo/scenarios` | [USAGE.md](../USAGE.md) | Kiểm chứng được |
| Mã công cụ qua bộ kiểm thử | — | `Code/tests` | `uv run pytest` | Kiểm chứng được |
| Gitea, GitLab chạy đầu cuối | — | [Hồ sơ 23/11](../Code/docs/test-records/2026-11-23/results/e2e-scm-and-jenkins.md) | Ảnh chụp và biên bản | Chỉ có biên bản |
| B loại 42,1%, C 33,2% cảnh báo sai; loại nhầm 1,0% và 0,5% | Bảng nhãn người | Phiếu nhãn 200 ca | `python -m pr_triage.evaluation.model_vs_human --dir <đợt>` | Chỉ nhóm kiểm được |
| Hai người gán nhãn nhất trí: kappa 0,90 và 0,88 | Đoạn "Human labels" | Phiếu nhãn | `python -m pr_triage.evaluation.sheet_kappa` | Chỉ nhóm kiểm được |
| Bộ lọc v2 tăng kết luận đúng từ 108 lên 130 trên 200 ca, không thu gọn thêm cảnh báo sai (37/93) | Bảng v1 và v2 | Nhận định và nhãn 200 ca; số tổng hợp ở [bang-v1-v2.tsv](raw_results/2026-12-20-v1-v2/bang-v1-v2.tsv) | Không có lệnh công khai | Chỉ nhóm kiểm được, thăm dò |
| BenchmarkJava: C đúng 152/163, B 122/163 | Bảng BenchmarkJava | Không còn đầu ra; còn [bản tổng hợp 18/11](../Code/docs/test-records/2026-11-18/results/03-ket-qua-danh-gia-oss.md) | Không có | Chưa tái lập được |
| Mã nguồn mở: B và C cùng thu gọn 73/99 cảnh báo sai, không mất 13 cảnh báo thật | Bảng mã nguồn mở | Như trên; nhãn do mô hình gán | Không có | Chưa tái lập được, thăm dò |
| Không có bot, 28/94 cảnh báo (30%, 15–49%) biến mất trước merge ở bảy dự án mở | Đoạn RQ3 | [canh-bao-commit-dau.tsv](raw_results/2026-12-19-pr-mo/canh-bao-commit-dau.tsv) | `python Experiments/evaluation_scripts/bang_pr_mo_19_12.py` | Kiểm chứng được; chỉ là mốc tham khảo |
| Claude Sonnet 5.5: 0,007 USD mỗi lượt gọi (một cảnh báo, một lượt chạy) trên PR, 0,012 (B) và 0,023 (C) khi có luồng dữ liệu | Bảng đợt bổ sung | [luot-goi.tsv](raw_results/2026-12-19-pr-mo/luot-goi.tsv) | cùng lệnh trên | Kiểm chứng được |
| Ba lượt giữ nguyên nhận định: 38/40 và 38/40 trên PR; B 31/33, C 29/33 khi có luồng dữ liệu | Bảng đợt bổ sung | [tong-hop-nhan-dinh.json](raw_results/2026-12-19-pr-mo/tong-hop-nhan-dinh.json) | cùng lệnh trên | Một phần: số tổng hợp, từng lượt chỉ cho 35 ca có nhãn |
| Khi có luồng dữ liệu, C có kết luận 17/33, B 8/33 (không phải độ đúng) | Bảng đợt bổ sung | như trên | cùng lệnh trên | Một phần: như trên |
| Trên 35 ca có nhãn người: 15 ca PR, B và C đều thu gọn 13/13 Sai, 0/2 Thật; 20 ca luồng dữ liệu (đều Sai), B 4, C 10 (p = 0,031) | Mục kết quả đợt bổ sung | `nhan-35-ca.tsv` | cùng lệnh trên, phần 6 | Thăm dò; tính lại được từ kho |
| Trên cùng 35 ca, v3 và v4 thu gọn 32/33 cảnh báo sai (v1 cách B: 17/33), vẫn giữ 2/2 cảnh báo thật; mốc thu gọn tất cả đúng 33/35 | — | `nhan-35-ca.tsv`, [nhan-dinh-v3-v4.tsv](raw_results/2026-12-22-v3-v4-ma-nguon-mo/nhan-dinh-v3-v4.tsv) | `python Experiments/evaluation_scripts/bang_pr_mo_v3_v4.py` | Thăm dò; tính lại được từ kho |
| Trên 200 cảnh báo công ty, v3 đúng 160 và v4 đúng 183 (v4 là số trong mẫu) | — | Nhận định và nhãn 200 ca; số tổng hợp ở [README](raw_results/2026-12-22-v3-v4-cong-ty/README.md) | Không có lệnh công khai | Chỉ nhóm kiểm được, thăm dò |
| Bộ trích C hết thời gian ở 51/54 ca trước khi sửa, 0/54 sau khi sửa | Đoạn "An extraction defect" | [ung-vien-luong-du-lieu.tsv](raw_results/2026-12-19-pr-mo/ung-vien-luong-du-lieu.tsv) | cùng lệnh trên | Kiểm chứng được từ kết quả đã lưu |
| Chạy ba lần: B đổi nhãn 11/90, C 20/90 | Đoạn mã nguồn mở | Như trên | Không có | Chưa tái lập được, thăm dò |
| Đợt thử khảo sát ban đầu: 22 PR, 17 cảnh báo mới, 14 biến mất trước merge, 18% cảnh báo sai hiệu dụng (suy từ phản ứng tác giả PR, chưa có nhãn người) | Bảng hành vi | Ghi chép đếm tay | Không có (nhóm không giữ dữ liệu gốc) | Thăm dò |
| Jenkins tối đa 14 phút, 10.000–20.000 token mỗi PR | Bảng hành vi | Ghi chép của nhóm | Không có | Thăm dò |
| Công cụ hữu ích với lập trình viên ở công ty | — | 5 cuộc phỏng vấn ngày 15/12/2026: 4/5 muốn tiếp tục dùng bot; mẫu nhỏ, thăm dò | [Survey/README.md](../Industrial_Evaluation/Survey/README.md) | Thăm dò |
| Hiệu chuẩn bằng cặp phiên bản CVE (RQ4) | — | — | — | Dự kiến |

## Thư mục

[datasets/](datasets/), [protocols/](protocols/), [raw_results/](raw_results/), [analysis/](analysis/), [tables/](tables/), [figures/](figures/).
