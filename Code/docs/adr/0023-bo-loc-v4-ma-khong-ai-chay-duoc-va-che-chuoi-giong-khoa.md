# ADR 0023 — Bộ lọc v4 thêm dữ kiện "mã không ai chạy được", che chuỗi giống khóa và bốn sửa prompt, chưa là mặc định

- **Status:** proposed (2026-12-22)
- **Người quyết định:** chưa có; cần nhóm trưởng, và Z nếu chạy trên mã của Z (ADR 0020)
- **Liên quan:** [ADR 0003](0003-llm-goi-mot-lan-khong-dung-agent.md), [ADR 0013](0013-quet-secret-tich-hop.md), [ADR 0020](0020-gui-ma-cua-z-len-llm-cloud.md), [ADR 0022](0022-bo-loc-v3-them-ngu-canh-tu-kho.md)

## Bối cảnh

Sau lượt chạy v3 trên 200 cảnh báo có nhãn người, nhóm đọc lại lời giải thích của mô hình cho các ca còn sai hoặc chưa rõ (đã che định danh, chạy trên máy nhóm, không đưa vào kho). Các ca đó dồn vào một số nhóm nguyên nhân lặp lại. Tài liệu này chỉ ghi nguyên nhân và cách sửa, không ghi số đo trên mã của Z.

1. **Mật mã yếu trong mã không ai chạy.** MD5, SHA-1, DES, Blowfish, chế độ ECB, vectơ khởi tạo cố định nằm trong hàm mà dữ kiện v3 báo "không thấy nơi gọi", hoặc chỉ được gọi từ `main()`. Mô hình vẫn kết luận "hàm public của lớp tiện ích có thể được gọi từ bên ngoài, hoặc qua phản xạ" và giữ cảnh báo. Người gán nhãn xếp các ca này là Sai vì mã không chạy được (Phụ lục B của quy ước nhãn).
2. **Lớp không ai nhắc tên.** Dòng báo nằm trong khối `static {}` hoặc hàm tạo của một lớp mà không tệp nào khác nhắc tới. v3 chỉ tra nơi gọi của hàm, nên với các dòng này gói không có dữ kiện nào.
3. **Lớp chặn của cầu nối làm hỏng lời gọi.** Cầu nối có lớp chặn thứ hai (`guard`, do người khác quản lý) chặn cả lời gọi khi còn chuỗi trông như khóa. Một chuỗi định danh dài trong mã lân cận làm hai cảnh báo thật thành "chưa rõ" dù mô hình chưa được hỏi.
4. **Secret trong dòng đã chú thích.** Prompt v3 để mô hình coi "dòng không chạy" là lý do thu gọn. Khóa vẫn nằm trong kho và lịch sử, ai đọc được kho đều thấy.
5. **Cờ cấu hình bật chế độ tin mọi chứng chỉ.** Cùng một kiểu cờ, mô hình lúc thu gọn vì "cờ gỡ lỗi theo tên", lúc giữ vì "cấu hình triển khai". Kết quả phụ thuộc cách mô hình diễn đạt.

Không sửa ở v4, và lý do:

- **XML parser trong tiện ích đọc chuỗi.** Các ca Thật và Sai có dữ kiện và lời giải thích không phân biệt được; phân biệt cần lần theo nhiều bước gọi.
- **"Tác động thấp, chỉ là hardening".** Quy ước của người gán nhãn đi theo từng luật (có luật toàn Thật, có luật toàn Sai). Một quy tắc chung sửa ca này thì làm sai ca khác, nên không phải sửa có nguyên tắc.

## Quyết định

- **D1. Dữ kiện "không ai chạy được" (`RepoContext(reachability=True)`, chỉ v4).** Với cảnh báo Java, công cụ thêm:
  - hàm không có nơi gọi, không là điểm vào của framework (kể cả chú thích tiêm phụ thuộc như `@Autowired`), không ghi đè, không có kiểu cha: "unreachable from the repository";
  - mọi nơi gọi đều nằm trong mã test hoặc trong hàm `main()` (chương trình chạy tay): "no call site is application code";
  - dòng báo nằm trong khối `static {}`, khối khởi tạo hay hàm tạo: số tệp Java khác và số tệp cấu hình (`.xml`, `.properties`, `.yml`, `.yaml`, `.factories`, `.json`, `.conf`, `.imports`, tệp dưới thư mục `services`) có nhắc tên lớp; lớp không ai nhắc, không có chú thích framework, không có kiểu cha, không có `main()` thì ghi rõ "không ai tạo hay nạp nên không chạy", kèm giới hạn "nạp bằng phản xạ từ tên tính toán thì không phát hiện được".
- **D2. Che chuỗi giống khóa (`mask_opaque`, `OpaqueMask`, chỉ v4).** Che chuỗi từ 20 ký tự trở lên, lẫn chữ và số, không chứa `/`, entropy Shannon từ 3,8, khi chuỗi nằm ngay sau dấu nháy, `=` hoặc `:`, hoặc không giống tên định danh. Tên thuật toán chuẩn của Java (`PBKDF2WithHmac…`, `PBEWith…`) được giữ. `OpaqueMask` bọc ngoài cùng nên đoạn mã do `RepoContext` thêm cũng được che. Gói không đổi thì giữ mã băm, bộ nhớ đệm cũ vẫn dùng được. Chỉ che thêm, nên lượng gửi ra ngoài giảm, không tăng. **Không nới lớp chặn của cầu nối**: đó là kiểm soát bảo mật do người khác quản lý.
- **D3. Prompt v4 = v3 cộng bốn thay đổi.** (a) Quy tắc "Reachability" áp cho mọi họ cảnh báo trừ thông tin xác thực: không nơi gọi, không điểm vào, không ghi đè thì mã không chạy được, nhãn `likely_false`; không được tự nghĩ ra người gọi (phản xạ, mô-đun khác) mà dữ kiện không nêu. (b) Secret trên dòng đã chú thích vẫn là `likely_true` trừ khi là giá trị mẫu, giữ chỗ hay mã test. (c) Cờ cấu hình bật chế độ tin mọi chứng chỉ là cấu hình triển khai; "cờ phát triển" chỉ khi dữ kiện hay mã cho thấy cờ chỉ bật ở profile phát triển hoặc test, không suy từ tên cờ. (d) Mật mã yếu kể thêm Blowfish và vectơ khởi tạo cố định, áp Reachability trước rồi mới xét mục đích. Bỏ "is not public" khỏi dòng SQL, giải tuần tự hóa, phản xạ cho nhất quán. `SYSTEM_V3` giữ nguyên từng byte, có kiểm thử bằng mã băm.
- **D4. `--filter v4`.** Gọi B trước và chỉ gọi C khi B chưa rõ, như v2 và v3. Mã băm cấu hình khác v1, v2 và v3 nên bộ nhớ đệm không lẫn. Mặc định vẫn là v1.
- **D5. Cách đọc số đo.** Bốn thay đổi trên rút ra SAU khi xem nhãn người của 200 ca, nên số đo trên chính 200 ca đó là số trong mẫu, chưa phải kiểm độc lập (cùng giới hạn đã ghi ở D7 của ADR 0022). Kiểm độc lập cần người gán nhãn một mẫu cảnh báo chưa có nhãn mà v4 đổi kết luận so với v3. "Chưa rõ" không bao giờ được tính là đúng.
- **D6. Gửi mã của Z.** Chạy v4 trên mã của Z cần văn bản duyệt theo ADR 0020; số đo trên mã của Z cần Z duyệt trước khi vào báo cáo công khai. Mã nguồn mở công khai không bị ràng buộc này.

## Phương án khác

- **Nới lớp chặn của cầu nối cho chuỗi dạng định danh.** Không chọn: kiểm soát bảo mật của người khác, và sai lệch về phía lộ secret nặng hơn sai lệch về phía chặn nhầm. Che sớm phía mình đạt cùng mục đích mà không đụng tới lớp chặn.
- **Thu gọn cứng theo luật Semgrep** (ví dụ mọi cảnh báo `use-of-sha1`). Không chọn: dựa vào nhãn của mẫu, không dựa vào bằng chứng trong mã, nên đổi kho là sai.
- **Bắt mô hình tự tra nơi gọi bằng vòng lặp agent.** ADR 0003 đã loại.
- **Tính "chưa rõ" như "đúng".** Không chọn: tăng con số mà không đổi chất lượng.

## Hệ quả

- **Tốt hơn:** hai thông tin quyết định (không ai gọi; không ai nhắc lớp) do công cụ tra và nêu thành dữ kiện, mô hình không phải đoán. Hai lời gọi bị chặn nhầm đi được mà không gửi thêm gì.
- **Tệ hơn, rủi ro chính:** quy tắc coi kho là toàn bộ tập người gọi. Thư viện dùng chung, mã được gọi từ mô-đun hay kho khác, nạp bằng phản xạ từ tên tính toán, cấu hình nằm ngoài kho đều khiến "không ai gọi" sai, và một cảnh báo thật có thể bị thu gọn nhầm. Cảnh báo thật bị thu gọn nhầm nặng hơn cảnh báo sai bị giữ lại, nên phải đo riêng số ca này ở mỗi lần chạy.
- **Từ nay phải đúng:** dữ kiện chỉ nêu điều công cụ kiểm được và ghi giới hạn của phép tra; mọi lần đo v4 ghi mã băm mã nguồn, nói rõ số trong mẫu khác số kiểm độc lập, và báo riêng số cảnh báo thật bị thu gọn; không dùng v4 trên mã của Z khi chưa có văn bản duyệt.
