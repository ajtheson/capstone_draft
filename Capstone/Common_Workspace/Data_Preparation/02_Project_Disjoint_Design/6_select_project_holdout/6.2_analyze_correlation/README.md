# Tương quan và độ lệch chuẩn

Tính Pearson và độ lệch chuẩn trên ba điểm chuẩn hóa của toàn bộ 18 ứng viên, trước lọc Pareto.

## Input

`input/normalized_metrics.csv`: sao chép từ `6.1_normalize_metrics/output/normalized_metrics.csv`. Giữ đầy đủ ứng viên và độ chính xác số; không chuẩn hóa lại.

## Chạy

Python 3.11 trở lên, chỉ dùng thư viện chuẩn. Mở terminal tại folder này:

```powershell
python -B -X utf8 .\analyze_correlation.py
```

## Output

| File trong `output/` | Nội dung |
|---|---|
| `correlation_matrix.csv` | Ma trận Pearson 3×3, giữ độ chính xác số thực để tính CRITIC |
| `standard_deviations.csv` | Ba độ lệch chuẩn tổng thể (`ddof = 0`), giữ độ chính xác số thực |
| `correlation_summary.md` | Hai bảng thống kê, hiển thị sáu chữ số thập phân để đọc |

Pearson lấy tổng tích độ lệch quanh trung bình, chia cho căn của tích hai tổng bình phương độ lệch. Độ lệch chuẩn lấy căn của trung bình bình phương độ lệch, mẫu số là số ứng viên.

Các điểm đã cùng chiều: tương quan dương thể hiện thường cùng tăng/giảm, âm thể hiện thường biến động ngược chiều. Gần 0 không chứng minh độc lập. Các ứng viên dùng chung dự án nên đây là thống kê mô tả, không dùng để kiểm định p-value hoặc kết luận ảnh hưởng đến hiệu năng mô hình.

Công thức phục vụ CRITIC tham khảo [tài liệu pymcdm](https://pymcdm.readthedocs.io/en/v1.3.0/modules/objective_weights.html#critic-method). Chương trình dừng nếu ID trùng, điểm không hợp lệ hoặc một cột không có biến thiên.
