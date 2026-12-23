# IT5440 – Nhóm M7 – Đề tài 3TT

**Lọc cảnh báo bảo mật bằng LLM kết hợp phân tích luồng dữ liệu trên pull request: nghiên cứu trường hợp tại công ty Z**

Học phần IT5440 Nguyên lý và kỹ thuật phân tích chương trình, học kỳ 2026.1, ĐHBK Hà Nội. Hướng triển khai thực tế (TT). Giảng viên: PGS.TS. Huỳnh Quyết Thắng.

## Thành viên

Đặng Văn Quang Hà (nhóm trưởng), Trần Đức Tuấn Kiên, Nguyễn Hoàng Giang Anh, Vũ Đình Minh, Lê Quỳnh Lan, Nguyễn Hoàng Sơn, Nguyễn Quang Tri. Phân công: [CONTRIBUTIONS.md](CONTRIBUTIONS.md).

**Bài báo (tiếng Anh):** *Filtering Security Warnings on Pull Requests with LLMs and Data-Flow Context: An Industrial Case Study*. **Công cụ:** `pr_triage` phiên bản 1.0.0 ([Code/](Code/)).

## Bài toán

Công ty Z (đơn vị phối hợp, ẩn danh) chưa có công cụ quét bảo mật trên pull request. Bot `pr_triage` quét cảnh báo mới bằng Semgrep, dùng LLM nhận định từng cảnh báo và đăng một bình luận trên PR. Bot không chặn merge và không sửa mã.

## Mục tiêu

Đo, trên mã và quy trình thật của một công ty, bot lọc cảnh báo phân tích tĩnh bằng mô hình ngôn ngữ lớn trên pull request làm được gì: loại được bao nhiêu cảnh báo sai, loại nhầm bao nhiêu cảnh báo thật, thêm ngữ cảnh luồng dữ liệu có giúp không, và lập trình viên phản ứng ra sao. Công cụ chỉ hỗ trợ rà soát, không chặn hợp nhất và không sửa mã.

## Câu hỏi nghiên cứu

| RQ | Nội dung |
|---|---|
| RQ1 | Công cụ quét báo bao nhiêu cảnh báo trên mã của công ty, bao nhiêu là sai, lập trình viên xử lý ra sao? |
| RQ2 | LLM loại được bao nhiêu cảnh báo sai, loại nhầm bao nhiêu lỗi thật? Ngữ cảnh luồng dữ liệu (cách C) có giúp so với cửa sổ mã (cách B) không? Mô hình chạy tại chỗ so với trên đám mây: **chưa thực hiện**. |
| RQ3 | Cảnh báo trên PR có được xử lý không, lập trình viên đánh giá ra sao, tốn thêm bao nhiêu thời gian và chi phí? |
| RQ4 | (mở rộng, để lại cho nghiên cứu tiếp theo) Thứ tự ba cách trên các cặp phiên bản theo CVE có tương ứng với mã công ty không? **Chưa thực hiện.** |

Chi tiết và đóng góp: [báo cáo tiểu luận](Report/Bao_cao_tieu_luan.pdf).

## Đóng góp chính

1. Công cụ `pr_triage` quét cả hai phiên bản của PR, chỉ giữ cảnh báo mới, thêm nhận định của LLM và cập nhật một bình luận tổng hợp; chạy được qua Jenkins và GitHub App.
2. Số liệu triển khai tại công ty: 22 PR trên ba kho Java trong hai tuần.
3. So sánh ghép cặp cửa sổ mã (B) với ngữ cảnh luồng dữ liệu (C) trên cùng cảnh báo: C hơn trên BenchmarkJava, không hơn trên mã nguồn mở và mẫu của công ty. Kèm chỉ số đánh đổi giữa cảnh báo sai được bỏ và lỗi thật bị mất.

## Kiến trúc và phương pháp

```mermaid
flowchart LR
  PR[Pull request] --> S[Semgrep và quét secret ở hai phiên bản]
  S --> N[Chuẩn hóa, lấy cảnh báo mới bằng dấu vân tay]
  N --> A[A: giữ nguyên]
  N --> B[B: cửa sổ mã + LLM]
  N --> C[C: ngữ cảnh luồng dữ liệu + LLM]
  A --> Cm[Một bình luận trên PR]
  B --> Cm
  C --> Cm
```

Secret khớp các mẫu định sẵn được che trước khi gửi mô hình; công cụ không bảo đảm che được mọi bí mật ([lỗi đã biết](Code/docs/trang-thai-chuc-nang.md#lỗi-đã-biết)). Cảnh báo mô hình không kết luận được vẫn hiển thị. Mô-đun: `scan`, `normalize`, `context`, `llm`, `pipeline`, `bot`, `scm`, `store`, `app`, `triggers`, `evaluation` trong [Code/src/pr_triage/](Code/src/pr_triage/); chi tiết ở [architecture.md](Code/docs/architecture.md) và [trạng thái chức năng](Code/docs/trang-thai-chuc-nang.md).

## Kết quả chính

Trên 361 cảnh báo (ước lượng gộp hai đợt quét, nhãn do hai người gán trên 200 ca):

| Chỉ số | Cách B | Cách C |
|---|---|---|
| Cảnh báo sai được thu gọn (KTC 95%) | 42,1% (21,1–64,9) | 33,2% (14,2–54,6) |
| Cảnh báo thật bị thu gọn nhầm | 1,0% (0–3,4) | 0,5% (0–1,9) |

Đây là kết quả của một lượt chạy, với bản C còn lỗi hết thời gian, nên chưa đủ để kết luận B tốt hơn C nói chung.

Đợt thử khảo sát ban đầu hai tuần trên pull request: 22 PR, 17 cảnh báo mới, 14 cảnh báo biến mất khi quét lại trước khi merge. Cả B và C không thu gọn cảnh báo nào trong 17 cảnh báo này, nên con số phản ánh tác dụng của việc quét, chưa phải của bộ lọc LLM. Nhóm hiện không có dữ liệu gốc của đợt này nên 17 cảnh báo chưa có nhãn người, và công ty chưa có mốc so sánh trước khi dùng bot; độ chính xác của bộ lọc dựa vào 200 cảnh báo có nhãn người ở trên.

**Bản cải tiến v2 (thăm dò).** v1 trả "chưa rõ" quá nhiều, nên nhóm viết bản v2: gọi B trước, chỉ gọi C khi B chưa rõ, và mô tả secret bị che mà không gửi giá trị gốc. Trên cùng 200 cảnh báo có nhãn người, đa số ba lượt ([chi tiết](Experiments/raw_results/2026-12-20-v1-v2/README.md)):

| Chỉ số | v1 (cách B chạy lại) | v2 |
|---|---|---|
| Kết luận đúng | 108/200 | 130/200 |
| Kết luận sai | 26/200 | 31/200 |
| Chưa rõ | 66/200 | 39/200 |
| Cảnh báo sai được thu gọn | 37/93 | 37/93 |
| Cảnh báo thật bị thu gọn nhầm | 2/107 | 0/107 |

v2 xác nhận được nhiều lỗi thật hơn nhưng cũng có thêm kết luận sai và chưa lọc thêm cảnh báo sai. Ý tưởng v2 đến từ số tổng hợp của chính tập này, nên cần một tập mới để xác nhận. Trên kho demo, v2 thu gọn nhầm một mật khẩu vì tệp nằm trong thư mục tên `demo` ([chi tiết](USAGE.md#bộ-lọc-v2-thử-nghiệm)).

Mặc định của công cụ vẫn là v1. Hai bản tiếp theo, v3 và v4, đang được phát triển ở nhánh riêng, không có trong bản nộp (Mục 7.2 của báo cáo).

Phỏng vấn 5 lập trình viên đã dùng bot ngày 15/12/2026: 4/5 muốn tiếp tục dùng bot và 3/5 không thấy bot làm chậm công việc; mẫu nhỏ, chỉ thăm dò ([chi tiết](Industrial_Evaluation/Survey/README.md)).

Trên OWASP BenchmarkJava, C phân loại đúng 152/163 và B 122/163; trên mã nguồn mở hai cách cùng thu gọn 73/99 cảnh báo sai (nhãn do AI gán). Hai số này lấy từ bản tổng hợp, **không tính lại được** vì đầu ra gốc không còn. Xem [bảng đối chiếu](Experiments/README.md).

Đợt bổ sung ngày 19/12/2026 trên PR của bảy dự án mã nguồn mở, cùng mô hình Claude Sonnet 5.5 ([dữ liệu](Experiments/raw_results/2026-12-19-pr-mo/README.md), tính lại được):

- Qua ba lượt chạy, nhận định giữ nguyên ở 88–95% cảnh báo. Chi phí 0,007–0,023 USD cho mỗi cảnh báo trong một lượt chạy.
- Trên 33 cảnh báo có luồng dữ liệu, C có kết luận ở 17 ca, B ở 8 ca. Trong 20 ca đã có nhãn người (đều là cảnh báo sai), C thu gọn đúng 10, B 4. Trên 15 cảnh báo của PR có nhãn, B và C như nhau: thu gọn 13/13 cảnh báo sai, không loại nhầm 2 cảnh báo thật. Kết quả này là **thăm dò**: kappa giữa hai người gán chỉ 0,29, 8 ca lệch do nhóm trưởng phân xử không mù, và mẫu có quá ít cảnh báo thật để đo tỉ lệ loại nhầm ([chi tiết](Experiments/protocols/pr-ma-nguon-mo.md#phân-xử-8-ca-lệch)).
- Không có bot, 28/94 cảnh báo (30%, KTC 95%: 15–49%) tự biến mất trước khi merge; 94 cảnh báo này chỉ đến từ 23 PR. Đây là mốc tham khảo từ dự án khác, không đủ để kết luận tác động của bot ở công ty Z.

## Hướng phát triển

Đo trên nhiều PR hơn có nhãn người, có mốc trước khi dùng bot, và thực hiện hiệu chuẩn bằng cặp phiên bản CVE. Chi tiết: [Research_Blueprint.md](Research/Research_Blueprint.md).

## Tài liệu

| Nội dung | Đường dẫn |
|---|---|
| Báo cáo tiểu luận (tiếng Việt) | [Report/](Report/) |
| Bài báo (tiếng Anh) và mã LaTeX | [Paper/](Paper/) |
| Mã nguồn công cụ | [Code/](Code/) |
| Trạng thái từng chức năng | [trang-thai-chuc-nang.md](Code/docs/trang-thai-chuc-nang.md) |
| Thư viện bên thứ ba, mô hình và cấu hình | [ben-thu-ba-va-mo-hinh.md](Code/docs/ben-thu-ba-va-mo-hinh.md) |
| Cài đặt / chạy thử / tái lập | [INSTALL.md](INSTALL.md), [USAGE.md](USAGE.md), [REPRODUCE.md](REPRODUCE.md) |
| Thực nghiệm và dữ liệu | [Experiments/](Experiments/) |
| Bảng truy xuất bằng chứng và cấu hình đợt chạy | [TRACEABILITY.md](Experiments/TRACEABILITY.md), [RUNS.md](Experiments/protocols/RUNS.md) |
| Hồ sơ triển khai tại doanh nghiệp | [Industrial_Evaluation/](Industrial_Evaluation/) |
| Khảo sát lập trình viên (5 người, 15/12/2026) | [Industrial_Evaluation/Survey/](Industrial_Evaluation/Survey/README.md) |
| Tài liệu tham khảo | [Reference/](Reference/) |
| Đề xuất nghiên cứu tiếp | [Research/](Research/) |
| Slide | [Presentation/](Presentation/) |
| Đóng góp, khai báo AI, giải trình góp ý | [CONTRIBUTIONS.md](CONTRIBUTIONS.md), [AI_USAGE.md](AI_USAGE.md), [REVIEW_RESPONSE.md](REVIEW_RESPONSE.md) |

## Trạng thái và giới hạn

Công cụ chạy được từ đầu đến cuối. Còn thiếu: khảo sát trên mẫu lớn hơn, mốc lịch sử cho RQ3, thí nghiệm CVE (RQ4), nhãn được công ty rà lại.

## Bảo mật dữ liệu

Kho không chứa tên công ty Z, mã nguồn hay kết quả quét thô của công ty. Số liệu công bố chỉ ở dạng tổng hợp, ẩn danh.
