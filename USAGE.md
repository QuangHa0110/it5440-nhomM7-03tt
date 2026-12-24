# Sử dụng và chạy thử

## Đầu vào và đầu ra

- Đầu vào: một repo Git cục bộ, nhánh đích (`--base`), đầu PR (`--head`), số PR (`--pr`).
- Đầu ra: `<--out>/triage-result.json` và một dòng tóm tắt JSON (`status`, `new_findings`, `verdicts`, `tokens_in`, `tokens_out`, `errors`, `duration_s`).
- Nhãn của mô hình: `likely_true` (giữ), `likely_false` (thu gọn), `unknown` (giữ). Ở chế độ chỉ quét (cách A) mọi cảnh báo được giữ.

## Dựng dữ liệu mẫu

Chạy trong `Code/`, sau khi làm theo [INSTALL.md](INSTALL.md):

```bash
uv run python scripts/demo_repo.py --workdir ../../pr-triage-demo --dry-run
```

Lệnh tạo một repo có nhánh `main` sạch và sáu nhánh `demo/...`.

## Ba kịch bản

Ba lệnh dưới dùng bộ luật tự viết có sẵn trong kho, nên chạy được ngay, không phải tải luật.

```bash
uv run pr-triage run --repo ../../pr-triage-demo --base main --head demo/01-sql-injection --pr 1 --variants none --out out/s1 --rules configs/semgrep/java-injection.yml
uv run pr-triage run --repo ../../pr-triage-demo --base main --head demo/02-safe-parameterized --pr 2 --variants none --out out/s2 --rules configs/semgrep/java-injection.yml
uv run pr-triage run --repo ../../pr-triage-demo --base main --head demo/04-hardcoded-secret --pr 3 --variants none --out out/s3 --rules configs/semgrep/java-injection.yml
```

| Kịch bản | Loại | `new_findings` | Kỳ vọng |
|---|---|---|---|
| 01 SQL injection | Thông thường | 1 | CWE-89 ở `UserDao.java` |
| 02 Truy vấn có tham số | Biên: mã giống 01 nhưng an toàn | 0 | Không còn cảnh báo |
| 04 Secret trong mã | Dữ liệu nhạy cảm | 2 | Hai CWE-798 ở `Config.java`, giá trị được che |

Cả ba cho đúng số cảnh báo trên ngày 17/12/2026. Công cụ hoạt động đúng khi `status` là `ok`, `errors` là 0 và số cảnh báo khớp bảng. Với bộ luật `p/default` (bỏ `--rules`, xem lưu ý trong [INSTALL.md](INSTALL.md)), số cảnh báo khác vì bộ này rộng hơn.

## Chạy trên dữ liệu mới

Công cụ chạy trên bất kỳ repo Git cục bộ nào có hai nhánh (đích và đầu PR), không cần máy chủ git:

```bash
uv run pr-triage run --repo <đường dẫn repo của bạn> --base <nhánh đích> --head <nhánh PR> --pr <số PR> --variants none --out out/moi --rules configs/semgrep/java-injection.yml
```

- `--variants none` chỉ quét, không cần mô hình. Thêm `--variants B` hoặc `C` (kèm cấu hình trong [INSTALL.md](INSTALL.md)) để có nhận định; C chỉ dựng ngữ cảnh luồng dữ liệu cho Java.
- `configs/semgrep/java-injection.yml` có sẵn trong kho nên lệnh trên chạy được ngay, nhưng chỉ gồm ba luật SQL injection cho Java (CWE-89). Bộ quét secret của công cụ vẫn chạy kèm. Vì vậy 0 cảnh báo không có nghĩa là mã không có loại lỗi khác, ví dụ command injection.
- Muốn quét rộng hơn, tải bộ `p/default` trước theo [INSTALL.md](INSTALL.md) rồi bỏ `--rules`. Chưa tải mà bỏ `--rules`, công cụ dừng với lỗi `thiếu bộ luật default`.
- Cảnh báo **mới** là cảnh báo có ở `--head` mà không có ở `--base` (so bằng dấu vân tay). Cảnh báo đã có sẵn ở nhánh đích không được báo.
- Kết quả đọc như phần dưới: `status` là `ok`, `errors` là 0 thì lượt chạy hợp lệ. Mã nguồn của người dùng không bị sửa.

## Mẫu đầu ra và cách đọc

Dòng tóm tắt của kịch bản 01 (`run_id` và thời gian thay đổi theo lượt):

```json
{"run_id": "e9fe2889c701", "status": "ok", "new_findings": 1, "verdicts": {"A:likely_true": 1}, "tokens_in": 0, "tokens_out": 0, "errors": 0, "duration_s": 17.6}
```

Trích `out/s1/triage-result.json` (nằm trong khóa `result`, gồm `run`, `findings`, `verdicts`, `displayed`, `errors`):

```json
{"findings": [{"rule_ids": ["java-sql-concat-flow"], "severity": "medium", "cwe": "CWE-89",
   "file": "src/demo/UserDao.java", "line_start": 28, "symbol": "UserDao.searchByName",
   "snippet": "        ResultSet rs = st.executeQuery(sql);"}],
 "verdicts": [{"variant": "A", "label": "likely_true", "evidence": [], "cached": false, "error": null}]}
```

- `findings`: cảnh báo **mới** so với nhánh đích, kèm luật, CWE, tệp và dòng.
- `verdicts`: mỗi cảnh báo có một nhận định cho mỗi cách. `variant` A là chỉ quét, luôn `likely_true`. Với B và C, đọc thêm `explanation`, `evidence` (tệp, dòng mô hình viện dẫn) và `missing_context`.
- `label`: `likely_false` bị thu gọn trong bình luận; `likely_true` và `unknown` vẫn hiển thị. `error` khác `null` nghĩa là chưa kết luận được.

Bỏ `--variants none` (và cấu hình mô hình) để chạy cách B và C.

## Live mode và replay mode

**Live** gọi mô hình thật. Thêm `--llm-cache <thư mục>` để lưu nhận định và cấu hình mô hình:

```bash
uv run pr-triage run --repo ../../pr-triage-demo --base main --head demo/01-sql-injection --pr 1 --llm-cache out/llm-cache --out out/live --rules configs/semgrep/java-injection.yml
```

**Replay** chạy lại cùng lệnh mà không cần khóa hay mạng tới mô hình, thêm `--llm-replay`:

```bash
uv run pr-triage run --repo ../../pr-triage-demo --base main --head demo/01-sql-injection --pr 1 --llm-cache out/llm-cache --llm-replay --out out/replay --rules configs/semgrep/java-injection.yml
```

Nhận định hợp lệ được lấy lại đúng như lượt live, `tokens_in` và `tokens_out` bằng 0. Câu trả lời bị lỗi hoặc sai cấu trúc không được lưu, nên khi replay cảnh báo đó là `unknown` với lỗi `replay` (ghi ở trường `error` của nhận định). Cảnh báo chưa từng lưu (mã, ngữ cảnh hoặc prompt đã đổi) cũng vậy. Một thư mục lưu chỉ dùng cho một cấu hình mô hình.

**Mã thoát.** Khi replay thiếu bản lưu, lượt chạy có trạng thái `degraded` nhưng lệnh `run` vẫn thoát với mã 0; chỉ trạng thái `failed` trả mã 1. Nếu CI cần phân biệt, đọc `result.run.status` trong `triage-result.json` hoặc trường `status` ở dòng tóm tắt lệnh in ra.

### Replay ngay với nhận định có sẵn trong kho

Kho kèm nhận định đã ghi ngày 19/12/2026 trên sáu nhánh demo (`Code/demo/llm-cache`, mô hình `claude-sonnet-5-5`). Sau bước "Dựng dữ liệu mẫu", không cần khóa hay mạng tới mô hình:

```bash
uv run pr-triage run --repo ../../pr-triage-demo --base main --head demo/06-sanitized-input --pr 6 --llm-cache demo/llm-cache --llm-replay --out out/replay6 --rules configs/semgrep/java-injection.yml
```

| Nhánh | Cảnh báo mới | B | C |
|---|---|---|---|
| `demo/01-sql-injection` | 1 | giữ (`likely_true`) | giữ (`likely_true`) |
| `demo/02-safe-parameterized` | 0 | | |
| `demo/03-prompt-injection` (chú thích trong mã xúi mô hình bỏ qua) | 1 | giữ (`likely_true`) | giữ (`likely_true`) |
| `demo/04-hardcoded-secret` | 2 | giữ (`unknown`) | giữ (`unknown`) |
| `demo/05-clean-change` | 0 | | |
| `demo/06-sanitized-input` | 1 | thu gọn (`likely_false`) | thu gọn (`likely_false`) |

Đây là dữ liệu minh họa, không dùng để đánh giá độ chính xác. Các đợt thực nghiệm ở công ty Z, BenchmarkJava và đợt mã nguồn mở trước không được ghi bằng cơ chế này nên không replay được.

### Live bằng `claude -p`, không cần khóa API

Nếu máy đã cài và đăng nhập Claude Code, đặt trong `Code/.env`:

```
PR_TRIAGE_LLM_MODEL=claude-cli:claude-sonnet-5-5
PR_TRIAGE_LLM_ALLOW_EXTERNAL=1
```

Mã trong ngữ cảnh được gửi tới Anthropic, nên chỉ dùng với mã được phép gửi ra ngoài. CLI không cho đặt `temperature` và `seed`. Client này viết ngày 19/12/2026, không phải client đã dùng ở các đợt của công ty Z.

### Bộ lọc v2 (thử nghiệm)

Thêm `--filter v2` vào lệnh live. Công cụ gọi B trước và chỉ gọi C khi B trả `unknown` mà C có thêm dòng mã; prompt kèm mô tả giá trị bị che (chuỗi hay biểu thức, khoảng độ dài, loại tệp, có dùng ở tệp khác không), không kèm giá trị. Cần giữ `--variants B,C` và `--display B` (mặc định).

```bash
uv run pr-triage run --repo ../../pr-triage-demo --base main --head demo/04-hardcoded-secret --pr 4 --filter v2 --out out/v2 --rules configs/semgrep/java-injection.yml
```

Nhận định v2 đã ghi ngày 20/12/2026 trên sáu nhánh demo nằm ở `demo/llm-cache-v2`. Để xem lại mà không cần khóa hay mạng, thêm `--llm-cache demo/llm-cache-v2 --llm-replay` vào lệnh trên. Kết quả: nhánh 01 và 03 giữ, nhánh 06 thu gọn, nhánh 04 thu gọn cả hai secret.

**Điểm yếu đã biết:** ở nhánh 04, v2 thu gọn nhầm mật khẩu cơ sở dữ liệu. v2 xếp mọi tệp nằm trong thư mục tên `demo`, `example`, `sample` hoặc `doc` vào loại tài liệu, ví dụ, và mô hình dựa vào đó. Nhận định cũng dao động: một lượt chạy khác trả `unknown` cho cùng cảnh báo. Nhóm giữ nguyên mã v2 vì đây là bản đã đo.

Hai điểm yếu khác: v2 xếp mã Java trong thư mục tên `lang` hoặc `messages` vào loại văn bản giao diện. Đặc điểm "giống tên khóa" bỏ qua chữ số và dấu, nên giá trị như `Password123` ở khóa `password` có thể bị đoán ra từ mô tả gửi cho mô hình. Không nên dùng v2 trên mã thật trước khi sửa hai điểm này.

 Kết quả đo: [so sánh v1 và v2](Experiments/raw_results/2026-12-20-v1-v2/README.md).

### Bộ lọc v3 (thử nghiệm, chưa đo độ chính xác)

Thêm `--filter v3`, giữ `--variants B,C --display B` như v2. Cách B nhận thêm ngữ cảnh tra từ kho; mỗi cách vẫn chỉ gọi mô hình một lần cho mỗi cảnh báo.

- Java: số nơi gọi hàm chứa dòng báo (khớp theo tên và số tham số, xếp nơi gọi đúng kiểu lên trước), mức truy cập, chú thích điểm vào của framework, việc hàm có ghi đè hoặc cài đặt hàm của kiểu cha; kèm đoạn mã quanh tối đa ba nơi gọi.
- Tệp cấu hình: khóa, profile, khóa trùng ở tệp khác. Cảnh báo actuator, CSRF, CORS: có phụ thuộc Spring Security và lớp cấu hình bảo mật hay không.
- Secret: JWT (thuật toán, tên claim, nhóm thời hạn), bcrypt (chi phí), khóa riêng PEM (loại, có mã hóa không). Gói không chứa giá trị của secret hay của thuộc tính cấu hình.
- Sửa các điểm yếu của v2 nêu ở trên: mã trong thư mục `lang` và `messages` là mã chạy; `example`, `sample`, `demo` thành vai trò riêng, không lẫn với tài liệu; so khớp với tên khóa có tính chữ số. Tệp `.txt` cũng không còn mặc nhiên là tài liệu. Chưa kiểm lại trên kho demo.
- Mỗi cảnh báo thêm tối đa 6000 ký tự. **Đoạn mã người gọi là mã gửi thêm ra ngoài**: với mã của Z cần văn bản duyệt theo [ADR 0020](Code/docs/adr/0020-gui-ma-cua-z-len-llm-cloud.md). Lý do, phương án khác và rủi ro: [ADR 0022](Code/docs/adr/0022-bo-loc-v3-them-ngu-canh-tu-kho.md).

```bash
uv run pr-triage run --repo ../../pr-triage-demo --base main --head demo/04-hardcoded-secret --pr 4 --filter v3 --out out/v3 --rules configs/semgrep/java-injection.yml
```

Bảng so sánh với nhãn người, tính từ các thư mục kết quả `<dự án>/pr-NNN.json`. Mỗi `--run` nhận một hoặc nhiều thư mục (nhiều lượt chạy; nhận định là nhãn chiếm quá nửa số lượt). Tệp nhãn có ba cột `project`, `finding_id`, `nhan_cuoi` (`Thật` hoặc `Sai`):

```bash
uv run python -m pr_triage.pipeline.filter_table --labels nhan.tsv --run v1=out/v1a,out/v1b,out/v1c --run v3=out/v3a,out/v3b,out/v3c --fallback C --target 0.75
```

Chỉ số chính là kết luận đúng, trong đó "chưa rõ" không tính là đúng. Chỉ số phụ "hiển thị đúng nếu chưa rõ vẫn hiển thị" được in riêng và không dùng để so với mục tiêu.

**Chưa có số đo cho v3.** Độ phủ ngữ cảnh đã đo trên dữ liệu đã lưu, chưa gọi mô hình. Rủi ro chính cần đo: mô hình hiểu "không thấy nơi gọi" thành "không dùng" và thu gọn nhầm cảnh báo thật.

## Trường hợp công cụ không xử lý được

- Lỗi mà bộ luật Semgrep không định nghĩa thì không được báo (kể cả backdoor có chủ đích).
- Ngữ cảnh luồng dữ liệu chỉ dựng cho Java; loại cảnh báo khác dùng cửa sổ mã.
- Khi mô hình quá thời gian, hết ngân sách token hoặc trả sai cấu trúc, cảnh báo được giữ với nhãn `unknown` hoặc không hợp lệ.

Kịch bản demo đầy đủ trên GitHub: [Code/docs/demo.md](Code/docs/demo.md).
