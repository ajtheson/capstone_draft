# Khảo sát phân bố độ dài requirement

- Input: `input/main_processed.csv`.
- Dataset: 8,752 requirement, 20 dự án.

## Thống kê độ dài

| Văn bản | Phạm vi | Số câu | Min | Q1 | Median | Q3 | Max | Độ dài phổ biến nhất |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Trước tiền xử lý | Toàn bộ | 8752 | 5 | 15 | 18 | 22 | 86 | 17 |
| Sau tiền xử lý | Toàn bộ | 8752 | 5 | 15 | 18 | 22 | 86 | 17 |
| Trước tiền xử lý | Trong ngưỡng IQR | 8588 | 5 | 15 | 18 | 22 | 32 | 17 |
| Sau tiền xử lý | Trong ngưỡng IQR | 8579 | 5 | 15 | 18 | 22 | 32 | 17 |

## Ngưỡng lọc IQR

| Văn bản | Cận dưới | Cận trên | Câu ngoài ngưỡng | Tỷ lệ ngoài ngưỡng |
|---|---:|---:|---:|---:|
| Trước tiền xử lý | 4.5 | 32.5 | 164 | 1.87% |
| Sau tiền xử lý | 4.5 | 32.5 | 173 | 1.98% |

IQR được tính riêng cho độ dài trước và sau tiền xử lý. Mỗi bảng hoặc biểu đồ lọc dùng các câu nằm trong ngưỡng tương ứng; hai tập câu này có thể khác nhau. Dataset nguồn vẫn giữ toàn bộ câu.

## Tần suất sau tiền xử lý theo khoảng 5 từ

| Số từ | Số câu | Tỷ lệ toàn dataset |
|---|---:|---:|
| 1–5 | 6 | 0.07% |
| 6–10 | 463 | 5.29% |
| 11–15 | 1841 | 21.04% |
| 16–20 | 3467 | 39.61% |
| 21–25 | 2015 | 23.02% |
| 26–30 | 691 | 7.90% |
| 31–35 | 186 | 2.13% |
| 36–40 | 53 | 0.61% |
| 41–45 | 11 | 0.13% |
| 46–50 | 6 | 0.07% |
| 51–55 | 5 | 0.06% |
| 56–60 | 4 | 0.05% |
| 61–65 | 1 | 0.01% |
| 66–70 | 2 | 0.02% |
| 71–75 | 0 | 0.00% |
| 76–80 | 0 | 0.00% |
| 81–85 | 0 | 0.00% |
| 86–90 | 1 | 0.01% |
