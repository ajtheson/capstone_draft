# Khảo sát độ dài requirement

Kế thừa cách tính tần suất và lọc outlier.

## Input

`input/main_processed.csv`: bản sao của `04_Requirements_Preprocessing/output/main_processed.csv`. Dùng hai cột `word_count_before`, `word_count_after` để khảo sát độ dài trước và sau tiền xử lý.

## Chạy

Python 3.11 trở lên. Mở terminal tại folder này:

```powershell
python -m pip install -r requirements.txt
python -B -X utf8 .\word_distribution.py
```

## Output

- `output/word_count_distribution.png`: bốn biểu đồ trước/sau tiền xử lý, mỗi loại có bản đầy đủ và bản lọc IQR.
- `output/word_count_distribution.csv`: số câu, tỷ lệ phần trăm và tỷ lệ tích lũy theo từng độ dài. Mẫu số là số câu của từng phạm vi khảo sát.
- `output/survey_report.md`: thống kê độ dài, ngưỡng IQR và tần suất sau tiền xử lý theo khoảng 5 từ để review.

Lọc IQR dùng cận `Q1 − 1,5×IQR` và `Q3 + 1,5×IQR`, tính riêng cho từng cột. Quartile dùng nội suy tuyến tính như code gốc. Việc lọc chỉ áp dụng cho khảo sát; input giữ nguyên. Các khoảng 5 từ trong báo cáo chỉ là bảng tần suất, chưa phải ngưỡng chia dữ liệu.