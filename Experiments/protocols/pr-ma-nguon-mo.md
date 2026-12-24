# Đợt PR mã nguồn mở: quy trình chọn mẫu

Viết ngày 19/12/2026, **trước khi quét**. Mọi thay đổi sau đó ghi ở cuối tệp.

## Mục đích

Đo bộ lọc trên cảnh báo **mới xuất hiện trong pull request** và có nhãn người, điều không làm được với đợt thử tại công ty Z vì nhóm không giữ dữ liệu. Đợt này không thay thế số liệu của công ty Z và không nói gì về hành vi của lập trình viên công ty Z.

## Chọn dự án

Điều kiện: ứng dụng máy chủ viết chủ yếu bằng Java, giấy phép mã nguồn mở được GitHub nhận dạng, kho dưới 200 MB, có ít nhất 50 PR được gộp trong 01/06–30/11/2026, chưa dùng ở đợt mã nguồn mở trước (DSpace, OpenMRS Core, Roller, OFBiz, OpenCms, JSPWiki). Danh sách ứng viên do nhóm lập, không phải lấy mẫu ngẫu nhiên.

Được chọn: traccar/traccar, halo-dev/halo, apolloconfig/apollo, alibaba/nacos, apache/fineract, apache/shenyu, jenkinsci/jenkins.

## Chọn PR

PR gộp trong 01/09–30/11/2026, có sửa ít nhất một tệp Java không phải mã kiểm thử. Mỗi dự án lấy tối đa 60 PR gộp gần nhất.

## Quét

- Semgrep `p/default` và bộ quét secret của công cụ, so đầu PR với điểm rẽ nhánh. Bộ luật là bản tải ngày 15/12/2026, khác bản khóa của đợt công ty Z; mã băm ghi cùng kết quả.
- Sàng lọc chỉ quét các tệp PR có sửa. Cảnh báo mới chỉ có thể nằm ở tệp đã sửa, vì Semgrep CE phân tích từng tệp.
- Quét thêm ở commit đầu còn lại của PR, để đếm cảnh báo có ở commit đầu nhưng biến mất trước khi gộp. Đây là mốc **không có bot**. PR bị ép ghi đè (force-push) làm mất commit đầu thật, nên mốc này là ước lượng thấp.

## Gán nhãn

- Lấy mọi cảnh báo mới ở đầu PR. Nếu nhiều hơn 40 thì lấy ngẫu nhiên 40, hạt giống 20261219, tối đa 5 cảnh báo mỗi PR.
- Hai người gán độc lập, không xem nhận định của B hoặc C. Tiêu chí ở Phụ lục B của báo cáo. Ca bất đồng do hai người phân xử, có ghi lý do.
- Nhận định của B và C được giữ riêng, không đưa cho người gán trước khi cả hai nộp phiếu.

## Số đo

Tỉ lệ cảnh báo sai; tỉ lệ cảnh báo sai được thu gọn và cảnh báo thật bị thu gọn nhầm của B và C, kèm khoảng Wilson; kappa giữa hai người; tỉ lệ cảnh báo ở commit đầu biến mất trước khi gộp.

## Mô hình

`claude-sonnet-5-5` gọi qua `claude -p`, prompt v1, cửa sổ B 10 dòng mỗi phía. CLI không cho đặt temperature và seed. Mỗi cảnh báo chạy một lần mỗi cách.

## Thay đổi so với bản đầu

Ghi ngày 19/12/2026, **sau khi thấy kết quả quét, trước khi có nhận định của mô hình và nhãn người**:

- Quét ra 213 cảnh báo khác nhau (225 nếu tính cả trùng giữa các PR): 46 từ Semgrep, 167 từ bộ quét secret. Phần lớn là tên biến kiểu `password`, `token`, nhiều ca ở mã kiểm thử hoặc tệp JavaScript đã đóng gói. Lấy ngẫu nhiên đơn giản sẽ cho mẫu gồm gần hết là loại này.
- Vì vậy: bỏ mã kiểm thử và tệp đóng gói (còn 91), gộp cảnh báo trùng giữa các PR, lấy cảnh báo Semgrep trước rồi bù bằng secret cho đủ 40, vẫn tối đa 5 cảnh báo mỗi PR. Mẫu cuối: 24 Semgrep, 16 secret, từ 16 PR.
- Hệ quả: tỉ lệ trên mẫu **không đại diện** cho mọi cảnh báo; kết quả phải báo riêng cho Semgrep và secret.
- Sáu tệp mã chạy của shenyu không quét được vì đường dẫn quá dài trên Windows, và một PR của shenyu không lấy được commit gộp.

### Chạy lặp và cách tổng hợp

Ghi ngày 19/12/2026, **sau khi đã chạy B và C ba lượt, trước khi có nhãn người**:

- Mỗi cách chạy ba lượt độc lập trên cùng 40 cảnh báo, cùng ngữ cảnh và prompt, mô hình `claude-sonnet-5-5` qua `claude -p`. Cách gọi này không đặt được nhiệt độ và hạt giống.
- Khi có nhãn người: tính chỉ số cho **từng lượt**, báo trung bình, giá trị nhỏ nhất và lớn nhất. Không chọn lượt có kết quả tốt nhất. Kết quả theo đa số của ba lượt chỉ báo thêm.
- Độ ổn định là tỉ lệ cảnh báo nhận cùng một nhận định ở cả ba lượt.
- Thời gian và chi phí chỉ lấy từ lượt 2 và 3, vì lượt 1 không lưu đầu ra gốc. Chi phí là số do `claude -p` báo theo giá niêm yết.

### Mốc không có bot

Đếm cảnh báo mới ở commit đầu của PR không còn ở commit cuối, trên các PR có ít nhất hai commit. Cảnh báo chỉ đổi vị trí được tính là còn. Khoảng tin cậy lấy bằng bootstrap theo PR. Mốc này ở các dự án khác với công ty Z nên chỉ để tham khảo, không dùng để kết luận bot gây ra chênh lệch.

## Mẫu bổ sung để so sánh B với C

Ghi ngày 19/12/2026, **trước khi quét và trước khi chạy B, C trên mẫu này**.

**Lý do.** Trong mẫu 40 cảnh báo trên PR, C không lần luồng dữ liệu ở ca nào: 15 ca thuộc loại lỗi do cấu hình, thuật toán hoặc secret, 25 ca không có hàm Java bao quanh. Mẫu đó không so sánh được B với C. Nó vẫn được giữ nguyên để đo trên PR; mẫu bổ sung được báo cáo riêng, không gộp số.

**Nguồn.** Toàn bộ mã ở commit mới nhất của nhánh mặc định của bảy dự án nói trên, quét bằng cùng bộ luật. Đây là cảnh báo của cả kho, không phải cảnh báo mới trên PR.

**Điều kiện chọn**, chỉ dựa vào cảnh báo và ngữ cảnh, không dựa vào nhận định của mô hình:

1. Do Semgrep báo, trong mã Java không phải mã kiểm thử, có CWE nằm trong danh mục luồng dữ liệu của C (`Code/configs/context/java.yml`, mục `sinks`).
2. C thêm được thông tin so với hàm chứa vị trí báo: xác định được nguồn dữ liệu hoặc lấy được mã của hàm khác. Số cảnh báo đạt điều kiện 1 nhưng không đạt điều kiện 2 được báo cáo kèm.
3. Lấy ngẫu nhiên (hạt giống 20261219) tối đa 40 cảnh báo, mỗi dự án tối đa 12, mỗi tệp tối đa 3. Nếu bảy dự án có dưới 20 cảnh báo đạt điều kiện thì thêm dự án khác và ghi lại danh sách trước khi quét.

**Đánh giá.** B và C chạy ba lượt. Hai người gán nhãn độc lập, không thấy nhận định của mô hình và không thấy ngữ cảnh của C. Báo số ca C đúng B sai và ngược lại cho từng lượt, kiểm định McNemar chính xác trên nhận định theo đa số. Kết quả được báo dù B hơn C, C hơn B hay không khác biệt, và chỉ áp dụng cho cảnh báo mà C có thể thêm ngữ cảnh.

**Thay đổi ngày 19/12/2026, trước khi chạy B, C trên mẫu bổ sung.** Lần trích đầu tiên cho thấy 51 trên 54 cảnh báo đạt điều kiện 1 bị C dừng giữa chừng vì hết thời hạn 5 giây: mỗi lần tra tên hàm, công cụ duyệt lại toàn bộ kho. Nhóm sửa để lập chỉ mục một lần (`Code/src/pr_triage/context/symbols.py`), không tính thời gian lập chỉ mục vào thời hạn, nâng giới hạn từ 5.000 lên 20.000 tệp Java, rồi trích lại ngữ cảnh cho đúng 54 cảnh báo đó. Điều kiện chọn giữ nguyên. Kết quả trên mẫu này là của bản đã sửa, không phải của bản đã chạy ở công ty Z.

**Mẫu bổ sung đã chốt:** 54 cảnh báo đạt điều kiện 1, 51 đạt điều kiện 2, lấy được 33 (giới hạn mỗi dự án và mỗi tệp làm mẫu dưới 40).

**Cách chấm, ghi sau khi đã thấy nhận định của B và C, trước khi có nhãn người.** Nhận định "chưa rõ" được công cụ giữ lại như "giữ", nên: ca nhãn Thật được xử lý đúng khi không bị thu gọn; ca nhãn Sai được xử lý đúng khi bị thu gọn; ca Không xác định báo riêng, không tính vào kiểm định. Ca không có đa số qua ba lượt tính là "chưa rõ". Báo thêm tỉ lệ ca mà mỗi cách đưa ra được kết luận (khác "chưa rõ"); đây không phải là độ đúng.

## Rút gọn số ca gán nhãn

Ghi ngày 19/12/2026, **trước khi có nhãn người, sau khi đã thấy nhận định của B và C**. Nhóm chỉ có hai người gán và thời gian ngắn, nên chỉ gán 35 ca: 20 ca đầu của mẫu bổ sung (D01–D20) và 15 ca đầu của mẫu trên PR (O01–O15). Thứ tự ca trong cả hai mẫu đã được xáo ngẫu nhiên với hạt giống 20261219 trước khi chạy mô hình; nhóm lấy theo thứ tự đó, không chọn theo nhận định của B, C. Chỉ số cần nhãn người chỉ tính trên 35 ca này, báo riêng từng mẫu. Độ ổn định, thời gian và chi phí vẫn tính trên toàn bộ 40 và 33 ca. Mẫu nhỏ nên khoảng tin cậy rộng; không thấy khác biệt có ý nghĩa thì không được hiểu là B và C ngang nhau.

## Nhận phiếu gán nhãn

Ghi ngày 20/12/2026, **sau khi nhận phiếu, trước khi phân xử**.

- Người 1 nộp một phiếu đủ 35 ca: 25 Sai, 2 Thật, 8 Không xác định.
- Người 2 nộp hai bản. Bản đầu trùng cả 35 nhãn với Người 1, và phần căn cứ giống hệt ở 26 ca. Bản sau viết lại toàn bộ lý do và căn cứ: 33 Sai, 2 Thật.
- Tính theo bản sau, hai người trùng nhãn 27/35 ca, kappa 0,29, dưới ngưỡng 0,6. Cả 8 ca lệch (D05, D10, D11, D14, D15, D16, D20, O06) đều là "Không xác định" ở Người 1 và "Sai" ở Người 2.
- Theo nhóm trưởng, việc gán không dùng AI. Nhóm chưa kiểm chứng được mức độc lập giữa hai phiếu.
- Ngày 19/12/2026, trước khi nhận phiếu, hai tác tử AI đã gán thử riêng 40 ca trên PR (O01–O40). Kết quả đó không dùng làm nhãn; theo nhóm trưởng, người gán không tham khảo. Đối chiếu ngày 20/12 trên 15 ca chung (O01–O15) với bản của tác tử thứ hai: Người 1 trùng nhãn 14 ca, bản sau của Người 2 trùng 15 ca, không có câu lý do nào giống hệt. Phép đối chiếu này không chứng minh hay loại trừ việc tham khảo.
- Lúc ghi mục này, nhãn chưa được phân xử nên chưa dùng để so B với C hay v1 với v2 (xem mục sau). Khi có nhãn cuối, kết quả được báo dù nghiêng về cách nào, kèm kappa của lần gán đầu và thông tin về hai bản phiếu.

## Phân xử 8 ca lệch

Ghi ngày 20/12/2026, sau khi phân xử.

- **Người phân xử:** nhóm trưởng, không phải một trong hai người gán. Đây **không phải phân xử mù**: nhóm trưởng đã biết hai người lệch nhau thế nào, và xem nhãn cùng lý do của cả hai trước khi chọn. Quy trình ban đầu dự kiến hai người gán cùng đọc lại mã.
- **Cách làm:** lần lượt từng ca, trả lời Thật, Sai hoặc Không xác định. Claude Code trích đoạn mã, tra nơi gọi ở đúng commit và tóm tắt lý do của hai người; nó không đề xuất nhãn. Việc chọn đoạn mã để trình bày vẫn có thể ảnh hưởng tới quyết định.
- **Kết quả:** cả 8 ca được chọn là Sai, theo lý do của Người 2. Nhãn cuối của 35 ca: 33 Sai, 2 Thật (O08, O15), trùng hoàn toàn với bản sau của Người 2. Kappa của lần gán đầu vẫn là 0,29.
- **Ca cần xem lại:** D14. Khi tra mã, Claude Code nêu thêm rằng kết quả của một biểu thức được đưa lại vào chuỗi mẫu rồi tìm tiếp `${...}` (`GeneratorFactory.java:95-108`), điều hai người gán không nhắc. Nhóm trưởng giữ nhãn Sai; chưa ai chạy thử để kiểm. B và C đều trả "chưa rõ" ở ca này.
- **Dữ liệu:** [nhan-35-ca.tsv](../raw_results/2026-12-19-pr-mo/nhan-35-ca.tsv) có nhãn và nhận định từng lượt; [phan-xu-8-ca.tsv](../raw_results/2026-12-19-pr-mo/phan-xu-8-ca.tsv) có lý do được chấp nhận.

Kết quả theo cách chấm đã ghi ở trên (đa số ba lượt, "chưa rõ" tính là giữ):

| Mẫu | Cách | Thu gọn ca Sai | Loại nhầm ca Thật |
|---|---|---|---|
| 15 ca trên PR (13 Sai, 2 Thật) | B, C và v2 như nhau | 13/13 (77,2–100%) | 0/2 |
| 20 ca có luồng dữ liệu (20 Sai) | B | 4/20 (8,1–41,6%) | không đo được |
| | C | 10/20 (29,9–70,1%) | không đo được |
| | v2 | 11/20 (34,2–74,2%) | không đo được |

Trên 20 ca có luồng dữ liệu, C đúng và B chưa rõ ở 6 ca, không có ca ngược lại (McNemar chính xác p = 0,031). Cả 6 ca này hai người gán đã trùng nhãn từ đầu, nên việc phân xử không tạo ra chênh lệch giữa B và C. Kết quả là **thăm dò**: mẫu nhỏ, chọn theo điều kiện C thêm được ngữ cảnh, nhiều ca cùng dự án, không hiệu chỉnh cho nhiều phép so sánh. Mẫu này không có ca Thật nào, nên cách nào thu gọn nhiều hơn cũng được điểm cao hơn và không biết được C có loại nhầm nhiều hơn B hay không. Với 2 ca Thật trên PR, 0/2 cũng chưa nói được gì về tỉ lệ loại nhầm.
