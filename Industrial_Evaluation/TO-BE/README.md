# Quy trình khi có bot (TO-BE)

```mermaid
flowchart LR
  PR[Mở hoặc cập nhật PR] --> J[Công việc Jenkins quét hai phiên bản]
  J --> S[Semgrep lấy cảnh báo mới]
  S --> L[LLM nêu nhận định kèm lý do]
  L --> C[Một bình luận tổng hợp trên PR]
  C --> R[Người rà soát đọc]
  R --> M[Con người quyết định hợp nhất]
```

Bot không chặn hợp nhất và không sửa mã.

## Theo vai trò

| Vai trò | Công việc khi có bot |
|---|---|
| Tác giả PR | Nhận bình luận, sửa mã hoặc phản hồi cảnh báo |
| Người rà soát | Đọc thêm bình luận; vẫn quyết định hợp nhất |
| Trưởng nhóm, người phụ trách bảo mật | Không có thao tác riêng trong đợt thử |
| Người vận hành Jenkins | Thêm, bỏ kho được quét bằng cấu hình chung |
