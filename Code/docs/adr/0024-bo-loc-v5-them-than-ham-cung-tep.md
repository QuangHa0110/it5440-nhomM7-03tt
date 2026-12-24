# ADR 0024 — Bộ lọc v5 cho cách B đọc thêm thân hàm cùng tệp mà dòng bị báo dùng tới, chưa là mặc định

- **Status:** proposed (2026-12-22)
- **Người quyết định:** chưa có; cần nhóm trưởng, và Z nếu chạy trên mã của Z (ADR 0020)
- **Liên quan:** [ADR 0003](0003-llm-goi-mot-lan-khong-dung-agent.md), [ADR 0020](0020-gui-ma-cua-z-len-llm-cloud.md), [ADR 0023](0023-bo-loc-v4-ma-khong-ai-chay-duoc-va-che-chuoi-giong-khoa.md)

## Bối cảnh

Trên tập mã nguồn mở công khai có nhãn người, v4 còn giữ một cảnh báo SpEL mà nhãn sau phân xử là Sai. Lời giải thích của mô hình nói mức nguy hiểm tùy vào hàm dựng ngữ cảnh đánh giá, và gói gửi đi không có hàm đó. Hàm nằm cùng tệp, ngay ngoài cửa sổ ±10 dòng của cách B. Cách B vẫn trả một nhãn chứ không trả "chưa rõ", nên cách C không được gọi.

## Quyết định

- **D1. `RepoContext(local_helpers=True)`, chỉ v5.** Với cảnh báo Java, trừ thông tin xác thực, gói B thêm tối đa hai thân hàm cùng tệp: hàm được gọi ngay trên dòng bị báo, hoặc hàm tạo ra giá trị cho biến dùng ở dòng đó. Chỉ tính lời gọi không có đối tượng nhận, `this.` và `TênLớp.`. Bỏ hàm đã nằm trọn trong đoạn được gửi và hàm dài hơn 40 dòng. Đoạn thêm đứng trước các đoạn khác để trần dung lượng không cắt mất, và vẫn đi qua che secret.
- **D2. `--filter v5`** là v4 cộng D1, dùng lại prompt v4 và thứ tự B rồi C. v4 giữ nguyên, nên số đo v4 đã ghi không đổi. Cảnh báo không có hàm cần thêm thì gói v5 trùng từng byte với gói v4. Mặc định vẫn là v1.
- **D3. Cách đọc số đo.** Thay đổi này rút ra SAU khi xem nhãn người của tập mã nguồn mở, nên số đo v5 trên chính tập đó là số trong mẫu, không còn là kiểm độc lập. Tập đó lệch mạnh về cảnh báo Sai, nên mỗi lần báo cáo phải kèm mốc "thu gọn tất cả" và số cảnh báo thật được giữ.
- **D4. Gửi mã của Z.** v5 gửi nhiều mã hơn v4. Chưa chạy trên mã của Z. Chạy thì cần văn bản duyệt theo ADR 0020.

## Phương án khác

- **Gọi C mỗi khi B nêu thiếu ngữ cảnh**, kể cả khi B đã cho nhãn. Không chọn: đổi thứ tự B rồi C cho mọi cảnh báo và tốn thêm nhiều lời gọi.
- **Nới cửa sổ B** lên ±30 dòng. Không chọn: gửi thêm mã cho mọi cảnh báo, đổi mọi gói nên mất so sánh với v4, và vẫn bỏ sót hàm ở xa.
- **Thu gọn cứng cảnh báo SpEL khi thấy `SimpleEvaluationContext`.** Không chọn: chỉ đúng cho một luật và một cách dựng, và sai khi ngữ cảnh cho gọi phương thức.

## Hệ quả

- **Tốt hơn:** mô hình đọc được đúng hàm mà nó nói là thiếu, áp cho mọi luật chứ không riêng SpEL.
- **Rủi ro:** thêm mã có thể làm mô hình đổi nhãn ở ca đang đúng, kể cả thu gọn một cảnh báo thật. Mỗi lần đo phải báo riêng số cảnh báo thật bị thu gọn.
- **Giới hạn:** chỉ cùng tệp và một bước. Hàm ở lớp cha, ở tệp khác, hoặc hàm mà hàm thêm vào gọi tiếp thì không được gửi.
