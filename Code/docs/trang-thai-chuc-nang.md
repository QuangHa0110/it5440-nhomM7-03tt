# Trạng thái chức năng (20/12/2026)

## Đã hoàn thành

Có mã và có kiểm thử tự động.

| Chức năng | Đã chạy ngoài kiểm thử tự động |
|---|---|
| Quét Semgrep và quét secret, chỉ giữ cảnh báo mới (cách A) | Đợt thử ở công ty Z |
| Nhận định với cửa sổ mã (cách B) | Đợt thử ở công ty Z, BenchmarkJava, mã nguồn mở |
| Ngữ cảnh luồng dữ liệu (cách C), chỉ cho Java. Từ 19/12 lập chỉ mục tên hàm một lần, không duyệt lại kho ở mỗi lần tra | Quét ghép cặp ở công ty Z, BenchmarkJava, mã nguồn mở (bản trước khi sửa); đợt 19/12 (bản đã sửa) |
| Một bình luận tổng hợp trên PR, cập nhật tại chỗ | Đợt thử ở công ty Z (qua Jenkins) |
| Thu phản hồi `fp`/`tp` và trạng thái PR | [Lần chạy 23/11](test-records/2026-11-23/results/e2e-scm-and-jenkins.md) |
| Kích hoạt bằng Jenkins | Đợt thử ở công ty Z |
| Gitea và GitLab tự lưu trữ | Máy chủ thật trong Docker, [lần chạy 23/11](test-records/2026-11-23/results/e2e-scm-and-jenkins.md) |
| Chạy lại lịch sử commit đã merge (`pr-triage replay`) | Chưa dùng trong đợt thử |
| Lưu và dùng lại nhận định (`--llm-cache`, `--llm-replay`), thêm ngày 17/12 | Ghi thật trên sáu nhánh demo ngày 19/12 (`demo/llm-cache`) và cho v2 ngày 20/12 (`demo/llm-cache-v2`), replay khớp trên kho demo dựng lại |
| Gọi mô hình qua `claude -p` (`claude-cli:<mô hình>`), thêm ngày 19/12 | Đã chạy thật trên demo và đợt PR mã nguồn mở 19/12 |

## Thử nghiệm

| Chức năng | Lý do |
|---|---|
| Bộ lọc v2 (`--filter v2`), thêm ngày 19/12: gọi B trước, chỉ gọi C khi B chưa rõ; mô tả giá trị bị che; prompt v2 cho CWE-798 | Mới đo trên 200 cảnh báo đã biết số tổng hợp; thu gọn nhầm một mật khẩu ở kho demo; mô tả giá trị bị che có thể giúp đoán ra giá trị, chưa nên dùng trên mã thật; mặc định vẫn là v1 |
| Bộ lọc v3 (`--filter v3`), thêm ngày 20/12: cách B nhận thêm dữ kiện tra từ kho (nơi gọi, cấu hình, JWT, bcrypt, PEM) và đoạn mã người gọi; prompt v3; sửa các điểm yếu đã biết của v2 | Có kiểm thử tự động và đo độ phủ trên kết quả đã lưu (153/159 ca B chưa rõ ở đợt 13–14/12 nhận thêm ngữ cảnh). Trên 35 cảnh báo mã nguồn mở có nhãn người đúng 34/35 ([kết quả](../../Experiments/raw_results/2026-12-22-v3-v4-ma-nguon-mo/README.md)); trên 200 cảnh báo có nhãn của công ty đúng 160/200 ([số tổng hợp](../../Experiments/raw_results/2026-12-22-v3-v4-cong-ty/README.md)). Gửi thêm mã người gọi nên cần Z duyệt trước khi chạy trên mã của Z ([ADR 0022](adr/0022-bo-loc-v3-them-ngu-canh-tu-kho.md)); mặc định vẫn là v1 |
| Bộ lọc v4 (`--filter v4`), thêm ngày 22/12: như v3, thêm dữ kiện "mã không ai chạy được" (hàm không nơi gọi, hàm chỉ gọi từ `main()` hay test, lớp không ai nhắc tên), che chuỗi giống khóa trước khi gửi, prompt v4 | Có kiểm thử tự động. Trên 35 cảnh báo mã nguồn mở có nhãn người đúng 34/35, cùng nhận định với v3 trên cả 72 cảnh báo đã chạy ([kết quả](../../Experiments/raw_results/2026-12-22-v3-v4-ma-nguon-mo/README.md)). Trên 200 cảnh báo có nhãn của công ty đúng 183/200 ([số tổng hợp](../../Experiments/raw_results/2026-12-22-v3-v4-cong-ty/README.md)). Bốn thay đổi rút ra sau khi xem nhãn của chính 200 cảnh báo đó, nên số này chỉ là số trong mẫu. Quy tắc coi kho là toàn bộ tập người gọi, nên có thể thu gọn nhầm cảnh báo thật ở thư viện dùng chung. Cần Z duyệt trước khi chạy trên mã của Z và trước khi đưa số đo của Z vào báo cáo công khai ([ADR 0023](adr/0023-bo-loc-v4-ma-khong-ai-chay-duoc-va-che-chuoi-giong-khoa.md)); mặc định vẫn là v1 |
| GitHub App | Dùng cho minh họa công khai, không dùng ở công ty |
| Bitbucket Server | Mới chạy với máy chủ giả viết theo tài liệu API |
| Chương trình đánh giá trong `pr_triage.evaluation` | Công cụ nghiên cứu, không phải chức năng cho người dùng |

## Lỗi đã biết

- **Che secret chỉ theo mẫu.** `core/secrets.py` nhận bảy loại mẫu. Dạng như `postgres://user:pass@host/db` hoặc mật khẩu dưới 6 ký tự không bị che. Thông điệp của Semgrep cũng được gửi nguyên văn.
- **Bộ nhớ đệm khi C lỗi.** Khi C lỗi và chuyển sang cửa sổ mã của B, khóa đệm không phân biệt hai cách, nên C có thể nhận lại nhận định đã lưu của B.
- **Trần token ở GitHub App (TD-4).** Trần "mỗi PR" cộng dồn mọi PR cho tới khi khởi động lại; vượt trần thì cảnh báo được giữ với nhãn `unknown`. Trần ngày mất khi khởi động lại.
- **Cập nhật bình luận trên GitHub.** Bot sửa bình luận đầu tiên chứa dấu riêng mà chưa kiểm tra tác giả.

## Mô phỏng

Kiểm thử dùng máy chủ GitHub/GitLab giả và mô hình trả lời theo kịch bản. Repo demo (`scripts/demo_repo.py`) là mã viết riêng để minh họa, không phải mã doanh nghiệp.

## Chưa có, dự kiến

- Hiệu chuẩn bằng cặp phiên bản theo CVE (RQ4).
- Ngữ cảnh luồng dữ liệu cho ngôn ngữ ngoài Java. Với Java, công cụ lần sang tệp khác tối đa hai bước gọi, khớp theo tên hàm và số tham số.
- Đường gọi mô hình bằng `claude -p` đã dùng khi quét ghép cặp ở công ty: **không có trong kho** (client `claude-cli:` viết sau, ngày 19/12).
- Đo chi phí tiền trên mỗi PR ở công ty (mới đo mỗi cảnh báo trên mã nguồn mở).
