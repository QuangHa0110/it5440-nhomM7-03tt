# Truy xuất bảng, hình trong bài báo

Cập nhật 20/12/2026. Bảng dưới đây nối từng bảng/hình của [Manuscript.pdf](../Paper/Manuscript.pdf) với dữ liệu nguồn, tệp hoặc lệnh kiểm chứng. Trạng thái dùng theo [README.md](README.md): **Kiểm chứng được** là chạy lại được từ kho này; **Chỉ nhóm kiểm được** là cần dữ liệu công ty không công khai; **Chưa tái lập được** là đầu ra gốc không còn; **Thăm dò** là đếm tay hoặc nhãn do AI gán; **Trình bày** là nội dung thiết kế/tổng quan, không phải kết quả thực nghiệm.

| Bảng/hình | Nội dung | Dữ liệu nguồn | Tệp hoặc lệnh kiểm chứng | Trạng thái |
|---|---|---|---|---|
| Bảng I | Nghiên cứu liên quan và câu hỏi tương ứng | [references.bib](../Paper/LaTeX/references.bib), phần Related Work của [main-short.tex](../Paper/LaTeX/main-short.tex) | — | Trình bày |
| Bảng II | Ý tưởng kế thừa và phần nhóm làm | Related Work của [main-short.tex](../Paper/LaTeX/main-short.tex) | — | Trình bày |
| Bảng III | Các mô-đun của công cụ | `Code/src/pr_triage/` | [architecture.md](../Code/docs/architecture.md) | Trình bày |
| Bảng IV | Ba cách A, B, C | [context/snippet.py](../Code/src/pr_triage/context/snippet.py), [context/dataflow.py](../Code/src/pr_triage/context/dataflow.py), [llm/prompt.py](../Code/src/pr_triage/llm/prompt.py) | `cd Code && uv run pytest` | Trình bày |
| Hình 1 | Luồng xử lý một PR | Vẽ bằng TikZ trong [main-short.tex](../Paper/LaTeX/main-short.tex) | — | Trình bày |
| Bảng V | Phạm vi bộ trích ngữ cảnh C | [context/dataflow.py](../Code/src/pr_triage/context/dataflow.py), [configs/context/java.yml](../Code/configs/context/java.yml) | [tests/context/test_dataflow.py](../Code/tests/context/test_dataflow.py) | Trình bày |
| Hình 2 | Bình luận thực tế của bot | [bot-comment-crop.png](../Paper/LaTeX/figures/bot-comment-crop.png) | [Biên bản chạy Gitea 23/11](../Code/docs/test-records/2026-11-23/results/e2e-scm-and-jenkins.md) | Trình bày (ảnh chụp từ một lượt chạy thử, kèm biên bản; không chạy lại được từ kho này) |
| Bảng VI | Phạm vi đo theo RQ | Thiết kế nghiên cứu, Chương 4 báo cáo | — | Trình bày |
| Bảng VII | Cảnh báo mới theo luật tại công ty Z | Đếm tay từ đợt thử Jenkins (22 PR, 17 cảnh báo); số tổng hợp ở [Industrial_Evaluation/Pilot/README.md](../Industrial_Evaluation/Pilot/README.md) | Bản ghi gốc không còn | Thăm dò, không tái lập được |
| Bảng VIII | Bảng chéo nhãn B/C trên 99 cảnh báo | [canh-bao-an-danh.tsv](raw_results/2026-12-13/canh-bao-an-danh.tsv) | `python Experiments/evaluation_scripts/bang_dot_13_12.py` | Kiểm chứng được |
| Bảng IX | Khác nhãn theo ngữ cảnh C nhận được | [canh-bao-an-danh.tsv](raw_results/2026-12-13/canh-bao-an-danh.tsv) | cùng lệnh trên | Kiểm chứng được |
| Bảng X | Nhận định theo nhóm luật | [canh-bao-an-danh.tsv](raw_results/2026-12-13/canh-bao-an-danh.tsv) | cùng lệnh trên | Kiểm chứng được |
| Bảng XI | Đối chiếu B/C với nhãn người (99 + 101 ca, gộp 361) | Phiếu nhãn 200 ca của công ty Z (không công khai; mô tả ở Chương 4–6 của [báo cáo](../Report/Bao_cao_tieu_luan.pdf)) | [evaluation/model_vs_human.py](../Code/src/pr_triage/evaluation/model_vs_human.py) với `--dir` trỏ tới thư mục nhãn nội bộ | Chỉ nhóm kiểm được |
| Hình 3 | Tỉ lệ cảnh báo bị thu gọn so với nhãn người (gộp) | Số ở Bảng XI, chép tay vào [main-short.tex](../Paper/LaTeX/main-short.tex) | Như Bảng XI | Chỉ nhóm kiểm được |
| Bảng XII | Phân loại trên OWASP BenchmarkJava | Đầu ra gốc đã mất; cấu hình còn [manifest.json](../Code/configs/eval/manifest.json), [eval-freeze-1-context-java.yml](protocols/eval-freeze-1-context-java.yml) | Không có bộ cảnh báo/đầu ra gốc | Chưa tái lập được |
| Bảng XIII | Đánh giá trên mã nguồn mở (nhãn AI) | Đầu ra gốc và nhãn AI không còn; cấu hình như trên | Không có dữ liệu gốc | Chưa tái lập được, thăm dò |
| Bảng XIV | Đợt bổ sung 19/12: độ ổn định, tỉ lệ có kết luận, chi phí, thời gian | [2026-12-19-pr-mo/](raw_results/2026-12-19-pr-mo/README.md) | `python Experiments/evaluation_scripts/bang_pr_mo_19_12.py` | Chi phí, thời gian: kiểm chứng được. Nhận định từng lượt: có cho 35 ca có nhãn người, còn lại chỉ có số tổng hợp |
| Bảng XV | Bộ lọc v1 và v2 trên 200 cảnh báo có nhãn người | Số tổng hợp ở [2026-12-20-v1-v2/](raw_results/2026-12-20-v1-v2/README.md); nhận định từng ca và nhãn không công khai | Mã bộ lọc: [secret_facts.py](../Code/src/pr_triage/context/secret_facts.py), [runner.py](../Code/src/pr_triage/pipeline/runner.py); `uv run pytest tests/pipeline/test_filter_v2.py` kiểm hành vi, không kiểm số | Chỉ nhóm kiểm được, thăm dò |
| Bảng XVI | Hành vi và vận hành trong đợt thử tại Z | Đếm tay từ PR, phản hồi và thời gian Jenkins; log công ty không công khai | Không có dữ liệu công khai | Thăm dò |
| Bảng XVII | Tiêu chí “đáng dùng” và bằng chứng hiện có | Tổng hợp từ các Bảng VIII–XVI; [thresholds.yml](../Code/configs/eval/thresholds.yml) | — | Trình bày |
| Bảng XVIII | Quy trình trước và sau khi có bot | [AS-IS](../Industrial_Evaluation/AS-IS/README.md), [TO-BE](../Industrial_Evaluation/TO-BE/README.md) | — | Trình bày |

Mốc không có bot (28/94) và số ca C hết thời gian (51/54, 0/54) nằm trong phần chữ của bài báo, tính lại bằng cùng lệnh với Bảng XIV.

Các bảng 6.x trong [báo cáo](../Report/Bao_cao_tieu_luan.pdf) dùng cùng nguồn với các bảng tương ứng ở trên. Bảng 6.9 ứng với Bảng XIV, Bảng 6.10 ứng với Bảng XV (cột v3, v4 chỉ có trong báo cáo; số ở [2026-12-22-v3-v4-cong-ty](raw_results/2026-12-22-v3-v4-cong-ty/README.md)). Bảng 6.12 (trả lời phỏng vấn 5 lập trình viên ngày 15/12/2026) chưa có trong bài báo; số tổng hợp nằm ở [Survey/README.md](../Industrial_Evaluation/Survey/README.md), phiếu trắng ở [Survey/phieu-phong-van.md](../Industrial_Evaluation/Survey/phieu-phong-van.md); bản ghi từng người do nhóm giữ nội bộ. Mẫu n=5 nên chỉ là bằng chứng thăm dò.

## Lệnh tái tạo chính

```bash
# Từ gốc kho: tái tạo ba bảng VIII, IX, X từ dữ liệu ẩn danh 99 cảnh báo
python Experiments/evaluation_scripts/bang_dot_13_12.py

# Đợt mã nguồn mở 19/12: Bảng XIV, mốc không có bot, hết thời gian của C
python Experiments/evaluation_scripts/bang_pr_mo_19_12.py
```

Kết quả mong đợi: 99 cảnh báo; B và C trùng nhãn 72; kappa 0,494; bảng chéo, bảng theo ngữ cảnh C và theo nhóm luật khớp [dot-13-12.txt](tables/dot-13-12.txt). Các bảng không có nguồn công khai được ghi rõ ở cột trạng thái; không có số liệu nào được tạo lại từ trí nhớ.
