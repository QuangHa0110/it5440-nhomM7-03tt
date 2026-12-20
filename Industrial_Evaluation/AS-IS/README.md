# Quy trình trước đợt thử (AS-IS)

```mermaid
flowchart LR
  PR[Mở hoặc cập nhật PR] --> CI[Jenkins chạy CI, không quét bảo mật]
  CI --> R[Người rà soát tự đọc mã và nhận xét]
  R --> M[Con người quyết định hợp nhất]
```

Công ty Z chưa có công cụ quét tĩnh bảo mật trên PR. Theo giấy xác nhận ngày 26/11/2026, công ty chủ yếu kiểm thử bảo mật thủ công ở giai đoạn UAT. Chi tiết: chương 5 [báo cáo](../../Report/Bao_cao_tieu_luan.pdf).

## Theo vai trò

| Vai trò | Công việc trước đợt thử |
|---|---|
| Tác giả PR | Mở PR; không nhận cảnh báo bảo mật tự động |
| Người rà soát | Tự đọc mã để tìm lỗi |
| Trưởng nhóm, người phụ trách bảo mật | Chưa khảo sát |
| Người vận hành Jenkins | Vận hành CI |
