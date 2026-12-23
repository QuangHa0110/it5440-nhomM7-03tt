# Tìm tài liệu bổ sung ngày 20/12/2026

Lần tìm này làm **sau khi đã có kết quả thực nghiệm**, để bổ sung phần tổng quan. Lần tìm ngày 07/11/2026 không ghi số bài qua từng bước, nên không có số liệu tương ứng.

- **Nguồn:** arXiv (API `export.arxiv.org`), tìm trong phần tóm tắt, chạy lúc 20h49 (giờ Việt Nam). Chỉ một nguồn, nên đây không phải tổng quan có hệ thống.
- **Người thực hiện:** Claude Code chạy truy vấn, sàng lọc theo tiêu đề và tóm tắt, rồi đối chiếu số liệu trích dẫn với toàn văn của chín bài giữ lại. Nó đọc các đoạn chứa số liệu được trích, không đọc kỹ toàn bộ từng bài. Chưa có hai người sàng lọc độc lập.
- **Tiêu chí giữ:** có số đo về lọc cảnh báo, về cách cung cấp ngữ cảnh cho mô hình, về cảnh báo bí mật, hoặc về phản hồi của lập trình viên. Loại các bài về hợp đồng thông minh, sinh mã, phát hiện lỗ hổng không từ cảnh báo có sẵn, và các bài trùng ý với bài đã giữ.

| Truy vấn | Chuỗi tìm | Kết quả |
|---|---|---|
| Q1 | `(abs:"false positive" OR abs:"false positives" OR abs:"false alarms") AND (abs:"static analysis" OR abs:"SAST") AND (abs:"LLM" OR abs:"LLMs" OR abs:"large language model" OR abs:"large language models")` | 67 |
| Q2 | `(abs:"secret detection" OR abs:"hard-coded secrets" OR abs:"hardcoded secrets" OR abs:"hard-coded credentials" OR abs:"secret leakage") AND cat:cs.*` | 44 |
| Q3 | `abs:"code review" AND (abs:"security" OR abs:"vulnerability") AND (abs:"LLM" OR abs:"large language model" OR abs:"large language models") AND (abs:"industrial" OR abs:"industry" OR abs:"deployment" OR abs:"practitioners")` | 9 |
| Q4 | `(abs:"actionable warnings" OR abs:"actionable alerts" OR abs:"alert prioritization" OR abs:"warning prioritization") AND abs:"static analysis"` | 3 |

| Bước | Số bài |
|---|---|
| Kết quả của bốn truy vấn (không trùng nhau) | 123 |
| Đã có trong danh mục | 4 |
| Loại theo tiêu đề | 95 |
| Loại sau khi đọc tóm tắt | 15 |
| Giữ lại | 9 |

Quyết định cho từng bài: [tim-bo-sung-2026-12-20.tsv](tim-bo-sung-2026-12-20.tsv). Chín bài giữ lại được trích ở Chương 2 của [báo cáo](../../Report/Bao_cao_tieu_luan.pdf). Bài báo tiếng Anh không trích các bài này.

Kang và cộng sự ghi 47% ở một chỗ và 660 ca (49%) ở chỗ khác cho cùng tỉ lệ cảnh báo đã đóng được người đọc coi là đáng xử lý, nên báo cáo viết "khoảng một nửa".

**Bổ sung ngày 23/12/2026.** SAST-Genius (arXiv:2509.15433) bị loại ở bước đọc tóm tắt. Theo góp ý lần 3 của giảng viên, nhóm đưa bài này vào danh mục ([35] của báo cáo). Các số đếm ở trên giữ nguyên như lần tìm ngày 20/12.
