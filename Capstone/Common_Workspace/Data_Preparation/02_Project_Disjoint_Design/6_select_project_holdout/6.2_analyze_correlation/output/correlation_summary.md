# Tương quan và độ phân tán của các chỉ số

- Số ứng viên: 18; dùng toàn bộ tập ứng viên trước lọc Pareto.
- Biến phân tích: ba điểm chuẩn hóa, đã cùng chiều cao hơn = khác biệt lớn hơn.

## Ma trận tương quan Pearson

| Chỉ số | oov_score | tfidf_score | sbert_score |
|---|---:|---:|---:|
| oov_score | 1.000000 | -0.088133 | 0.485541 |
| tfidf_score | -0.088133 | 1.000000 | 0.317422 |
| sbert_score | 0.485541 | 0.317422 | 1.000000 |

## Độ lệch chuẩn

| Chỉ số | Độ lệch chuẩn |
|---|---:|
| oov_score | 0.262599 |
| tfidf_score | 0.249804 |
| sbert_score | 0.219419 |

Độ lệch chuẩn tính theo tổng thể (`ddof = 0`), chia phương sai cho số ứng viên. Bảng hiển thị sáu chữ số thập phân; phép tính dùng giá trị đầy đủ.
