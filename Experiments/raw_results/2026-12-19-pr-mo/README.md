# Đợt mã nguồn mở ngày 19/12/2026

Quy trình và các thay đổi có ghi ngày: [pr-ma-nguon-mo.md](../../protocols/pr-ma-nguon-mo.md). Tính lại: `python Experiments/evaluation_scripts/bang_pr_mo_19_12.py`, kết quả ở [pr-mo-19-12.txt](../../tables/pr-mo-19-12.txt).

| Tệp | Nội dung |
|---|---|
| `pr-da-quet.tsv` | 368 PR của bảy dự án: số PR, điểm rẽ nhánh, commit đầu, commit cuối |
| `canh-bao-commit-cuoi.tsv` | 225 cảnh báo mới ở commit cuối của PR (213 nếu bỏ trùng giữa các PR) |
| `canh-bao-commit-dau.tsv` | 94 cảnh báo mới ở commit đầu của PR có ít nhất hai commit; cột `bien_mat` bằng 1 khi không còn ở commit cuối |
| `mau-tren-pr.tsv` | Mẫu 40 cảnh báo trên PR (O01–O40) |
| `ung-vien-luong-du-lieu.tsv` | 54 cảnh báo có CWE luồng dữ liệu khi quét cả kho; tình trạng trích ngữ cảnh trước và sau khi sửa chỉ mục; 33 ca có mã (D01–D33) là mẫu so sánh B và C |
| `luot-goi.tsv` | 358 lượt gọi mô hình: token, chi phí, thời gian. Không ghi mã ca, thứ tự đã xáo |
| `tong-hop-nhan-dinh.json` | Nhận định của B và C qua ba lượt, chỉ số đếm |
| `nhan-35-ca.tsv` | Nhãn của hai người, nhãn cuối và nhận định từng lượt của B, C (v1) và v2 trên 35 ca có nhãn |
| `phan-xu-8-ca.tsv` | 8 ca lệch: nhãn hai người, nhãn cuối, lý do và căn cứ được chấp nhận |
| `ma-bam-nhan-dinh.txt` | SHA-256 của các tệp nhận định gốc, chốt trước khi có nhãn người |

Cột `loai_tep` ở tệp commit cuối xét cả nội dung tệp (dòng dài trên 2.000 ký tự coi là tệp đóng gói); ở tệp commit đầu chỉ xét đường dẫn.

## Giới hạn

- **Nhãn chỉ có cho 35 trên 73 ca và độ tin cậy còn thấp.** Kappa của hai người gán là 0,29; 8 ca lệch do nhóm trưởng phân xử, không mù ([chi tiết](../../protocols/pr-ma-nguon-mo.md#phân-xử-8-ca-lệch)). Chỉ có 2 ca Thật nên không đo được tỉ lệ loại nhầm. Số ca có kết luận hay độ ổn định không phải là độ đúng.
- Nhận định từng cảnh báo chỉ công bố cho 35 ca có nhãn. 38 ca còn lại chưa có nhãn nên chỉ có số tổng hợp và mã băm.
- 94 cảnh báo ở commit đầu chỉ đến từ 23 PR (46 cảnh báo trong mã chạy đến từ 14 PR), nên khoảng tin cậy rộng.
- Cảnh báo trong các tệp này là đầu ra của bộ quét, **chưa được xác minh**. Không được đọc là dự án đó có lỗ hổng.
- Lượt 1 trên mẫu 40 cảnh báo không lưu đầu ra gốc, nên `luot-goi.tsv` chỉ có lượt 2 và 3 của mẫu này.
- Bộ luật Semgrep `p/default` không được phân phối lại; mã băm của bản đã dùng ở [RUNS.md](../../protocols/RUNS.md).
