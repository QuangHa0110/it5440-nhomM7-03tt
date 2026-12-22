# ADR 0022 — Bộ lọc v3 thêm dữ kiện và đoạn mã người gọi từ kho, có trần kích thước, chưa là mặc định

- **Status:** proposed (2026-12-20)
- **Người quyết định:** chưa có; cần nhóm trưởng, và Z nếu chạy trên mã của Z (ADR 0020)
- **Liên quan:** [ADR 0003](0003-llm-goi-mot-lan-khong-dung-agent.md), [ADR 0013](0013-quet-secret-tich-hop.md), [ADR 0020](0020-gui-ma-cua-z-len-llm-cloud.md), [so sánh v1 và v2](../../../Experiments/raw_results/2026-12-20-v1-v2/README.md)

## Bối cảnh

Trên 200 cảnh báo có nhãn người, v2 kết luận đúng 130, chưa rõ 39, sai 31. Kết luận sai tăng từ 26 (v1) lên 31 nhưng độ chính xác trên các kết luận đã đưa ra gần như không đổi (108 trên 134 và 130 trên 161, cùng khoảng 81%): v2 đưa ra nhiều kết luận hơn, không phải kém hơn. Mọi ca sai của v2 là cảnh báo sai bị giữ lại; không có cảnh báo thật nào bị thu gọn.

Truy vết trên 361 cảnh báo đã lưu của đợt 13–14/12, 38 dự án có cảnh báo (`Experiments/evaluation_scripts/phan_loai_chua_ro.py`, chạy trên dữ liệu công ty không công khai):

- Cách B chưa rõ 159/361, cách C chưa rõ 195/361. Gọi C sau B chỉ gỡ 18 trong 159 ca B chưa rõ.
- 240/361 cảnh báo thuộc CWE nằm trong `no_dataflow_cwes` (secret, mật mã, TLS, cấu hình), nên C chỉ gửi thêm hàm chứa dòng báo.
- Ở 138/159 ca B chưa rõ, mô hình nêu thứ còn thiếu thuộc loại tra được từ kho: nơi gọi, nguồn đầu vào, cấu hình hoặc phụ thuộc. Đây là lời của mô hình, không phải sự thật nền.
- Prompt v1 và v2 dặn "không đoán", nên khi gói không có dữ kiện mô hình trả `unknown`.
- Với secret, v2 chỉ có dữ kiện cho CWE-798 (63 trong 108 cảnh báo secret). Không có dữ kiện cho JWT (CWE-321) và mã băm bcrypt; dòng đầu của khóa PEM bị báo là đã chú thích.

## Quyết định

- **D1.** `--filter v3` bọc cách B bằng `RepoContext`. Với cảnh báo Java, công cụ tra nơi gọi hàm chứa dòng báo theo tên và số tham số, xếp theo kiểu khai báo của vế người nhận; thêm vào gói số nơi gọi, theo kiểu người nhận, mức truy cập, chú thích điểm vào của framework, việc hàm ghi đè hoặc cài đặt hàm của kiểu cha. Với tệp cấu hình, công cụ nêu khóa, profile và khóa trùng ở tệp khác. Với cảnh báo actuator, CSRF, CORS, công cụ nêu có phụ thuộc Spring Security hay lớp cấu hình bảo mật không.
- **D2.** Dữ kiện mới không chứa giá trị secret hay giá trị thuộc tính cấu hình. JWT chỉ nêu tên claim (tối đa 8), thuật toán, nhóm thời hạn; bcrypt chỉ nêu chi phí; PEM chỉ nêu loại khóa, có mã hóa không, khối có đủ không.
- **D3.** Trần kích thước: đoạn mã thêm chỉ lấy tối đa 3 nơi gọi, 6000 ký tự mỗi cảnh báo. Đo trên 361 cảnh báo: phần thêm có trung vị 0, p95 1438, lớn nhất 1794 ký tự. Lỗi bất ngờ ở phần thêm không làm hỏng lượt chạy: gói quay về như v2 và ghi lỗi vào `missing`.
- **D4.** `SecretFacts(version="v3")` sửa các điểm yếu đã biết của v2: tệp `.txt` không mặc nhiên là tài liệu; mã trong thư mục `lang`, `messages` là mã chạy; `examples`, `samples`, `demo` thành vai trò riêng, không lẫn với tài liệu; so khớp giá trị với tên khóa tính cả chữ số; thêm CWE-321.
- **D5.** Prompt v3 thay lệnh "không đoán" bằng quy tắc theo họ cảnh báo, và coi dòng `fact:` là sự thật do công cụ tra. `SYSTEM` (v1) và `SYSTEM_V2` giữ nguyên từng byte, có kiểm thử bằng mã băm.
- **D6.** v3 không là mặc định. Dùng trên mã của Z chỉ sau khi Z duyệt phần gửi thêm là đoạn mã người gọi (ADR 0020, D4 "gửi tối thiểu").
- **D7.** Cách đánh giá: thiết kế v3 chỉ dựa trên dữ liệu không nhãn; ghi mã băm của `src/pr_triage` trước khi chạy; áp nhãn một lần trên 200 ca; bảng so sánh lập bằng `python -m pr_triage.pipeline.filter_table`. Kết quả phải ghi rõ 200 ca này cũng là tập mà v2 đã được thiết kế sau khi biết số tổng hợp, nên chưa phải tập kiểm độc lập.

## Phương án khác

- **Lấy luồng dữ liệu của C cho mọi CWE.** Không chọn: secret, mật mã, cấu hình không có cặp nguồn–đích kiểu taint để lần theo.
- **Cho mô hình tự tra kho bằng vòng lặp agent.** ADR 0003 đã loại: nhiều lần gọi, khó kiểm, khó giới hạn thứ gửi ra ngoài.
- **Gửi cả tệp liên quan.** Trái D4 của ADR 0020.
- **Chỉ sửa prompt.** Không tạo thêm dữ kiện, trong khi 138/159 ca chưa rõ thiếu đúng loại thông tin tra được từ kho.
- **Tính "chưa rõ" như "hiển thị đúng".** Tăng con số mà không đổi chất lượng; bảng vẫn in chỉ số đó nhưng tách riêng và gọi đúng tên.

## Hệ quả

- **Tốt hơn:** 153/159 ca B chưa rõ ở đợt 13–14/12 nhận thêm dữ kiện hoặc đoạn mã (v2: 55/159 có dữ kiện). Tính offline, không cần gọi mô hình: mỗi cảnh báo trung vị 5,5 ms, p95 296 ms, lớn nhất 3,3 giây. Độ phủ chưa phải độ chính xác.
- **Tệ hơn:** gửi thêm mã người gọi cho mô hình. Khớp nơi gọi theo tên có thể trượt (phản xạ, tham chiếu hàm, ngôn ngữ khác). Rủi ro chính: "không thấy nơi gọi" bị hiểu thành "không dùng" rồi thu gọn nhầm lỗi thật; chưa đo.
- **Từ nay phải đúng:** gói thêm không được chứa giá trị secret; dữ kiện chỉ nêu điều công cụ kiểm được; mọi lần đo v3 ghi mã băm mã nguồn và nói rõ độ phủ khác độ chính xác; không dùng v3 trên mã của Z khi chưa có văn bản duyệt.
