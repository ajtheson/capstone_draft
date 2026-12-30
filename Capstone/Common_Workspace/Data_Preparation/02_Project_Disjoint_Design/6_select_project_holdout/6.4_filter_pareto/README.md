# Lọc Pareto

Giữ các phương án không bị trội khi so sánh ba điểm chuẩn hóa, với chiều cao hơn biểu thị khác biệt văn bản lớn hơn.

## Input

`input/normalized_metrics.csv`: sao chép từ `6.1_normalize_metrics/output/normalized_metrics.csv`, gồm đầy đủ 18 ứng viên. Không dùng trọng số CRITIC trong phép lọc Pareto.

## Chạy

Python 3.11 trở lên, chỉ dùng thư viện chuẩn. Mở terminal tại folder này:

```powershell
python -B -X utf8 .\filter_pareto.py
```

## Quy tắc và output

A trội hơn B nếu A không thấp hơn B ở cả ba điểm và cao hơn ở ít nhất một điểm. Chỉ giữ ứng viên không bị bất kỳ ứng viên nào khác trội hơn. Nếu bằng nhau ở cả ba điểm, giữ cả hai.

So sánh bằng số đầy đủ, không làm tròn, không thêm ngưỡng coi là bằng nhau và không chuẩn hóa lại. Các cột giá trị gốc và điểm chuẩn hóa được giữ nguyên.

| File trong `output/` | Nội dung |
|---|---|
| `pareto_screening.csv` | Toàn bộ ứng viên, thêm `is_pareto` và `dominated_by` |
| `pareto_candidates.csv` | Chỉ các ứng viên được giữ; gồm ID, ba giá trị gốc và ba điểm chuẩn hóa |

`is_pareto = true` nghĩa là không bị trội. `dominated_by` liệt kê tất cả ID trực tiếp trội hơn dòng đó, sắp theo ID; có thể gồm cả ID cũng bị trội bởi phương án khác.

Pareto giữ các phương án còn sự đánh đổi, chưa xếp hạng hoặc chọn bộ chia cuối cùng. Quan hệ trội về số liệu không phải kiểm định ý nghĩa thống kê. Khung lựa chọn đa tiêu chí tham khảo [tài liệu MCDM của pymoo](https://pymoo.org/mcdm/index.html).
