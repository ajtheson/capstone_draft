# Chuẩn hóa các chỉ số văn bản

Chuẩn hóa ba chỉ số trên toàn bộ 18 ứng viên về 0–1. Điểm cao hơn biểu thị khác biệt văn bản lớn hơn theo chỉ số tương ứng.

## Input

| File trong `input/` | Nguồn |
|---|---|
| `split_metrics.csv` | `4_measure_split_distances/output/split_metrics.csv` |
| `split_candidates.csv` | `3_split_train_validation/output/split_candidates.csv` |

Hai bảng được đối chiếu theo ID, danh sách dự án và số requirement trong mỗi tập.

## Chạy

Python 3.11 trở lên, chỉ dùng thư viện chuẩn. Mở terminal tại folder này:

```powershell
python -B -X utf8 .\normalize_metrics.py
```

## Output

`output/normalized_metrics.csv`: 18 dòng, gồm ID, ba giá trị gốc và ba điểm chuẩn hóa:

- `oov_score = (OOV − min_OOV) / (max_OOV − min_OOV)`.
- `tfidf_score = (max_TFIDF − TFIDF) / (max_TFIDF − min_TFIDF)`.
- `sbert_score = (max_SBERT − SBERT) / (max_SBERT − min_SBERT)`.

Min–max lấy từ toàn bộ ứng viên. Bảng sắp theo ID và giữ độ chính xác số thực, chưa làm tròn. Nếu một chỉ số không có biến thiên hoặc có giá trị không hợp lệ, chương trình dừng để kiểm tra.

Điểm 0–1 thể hiện vị trí tương đối trong tập ứng viên, không phải độ khó tuyệt đối. Công thức tham khảo [MinMaxScaler của scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.MinMaxScaler.html).
