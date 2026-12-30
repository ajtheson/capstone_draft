# Kết quả chia dữ liệu

- Dataset: 8752 requirement, 20 dự án.
- Số mã trong taxonomy: 48.
- Điều kiện hỗ trợ nhãn train/val/test: 3–1–1.

| Cách chia | Tập | Requirement | Tỷ lệ | Số dự án | Nhãn có mặt | Hỗ trợ nhãn nhỏ nhất |
|---|---|---:|---:|---:|---:|---:|
| random | train | 6126 | 69.9954% | 20 | 48/48 | 4 |
| random | val | 1750 | 19.9954% | 20 | 48/48 | 1 |
| random | test | 876 | 10.0091% | 20 | 48/48 | 1 |
| project_holdout | train | 5376 | 61.4260% | 10 | 48/48 | 3 |
| project_holdout | val | 1797 | 20.5324% | 6 | 48/48 | 1 |
| project_holdout | test | 1579 | 18.0416% | 4 | 48/48 | 1 |
| word_length | train | 5996 | 68.5101% | 20 | 48/48 | 3 |
| word_length | val | 1792 | 20.4753% | 20 | 48/48 | 1 |
| word_length | test | 964 | 11.0146% | 20 | 48/48 | 1 |

## Điều chỉnh độ phủ Random

- Số ô nhãn/tập chưa đạt điều kiện ở bộ chia ban đầu: 9.
- Số lần hoán đổi: 8. Mỗi lần đổi một câu giữa hai tập, giữ nguyên số câu từng tập.

## Project-holdout

- Phương án: T1447.
- Dự án train: 1, 2, 3, 9, 10, 13, 14, 16, 17, 20.
- Dự án val: 5, 6, 8, 12, 15, 19.
- Dự án test: 4, 7, 11, 18.

## Word-length

- Khoảng ban đầu: validation ≤14 từ; train 15–25 từ; test ≥26 từ.
- Số ô nhãn/tập chưa đạt điều kiện ban đầu: 9.
- Số lần chuyển để bổ sung độ phủ: 8.

| Tập | Số câu ban đầu | Số câu cuối | Min / Median / Max cuối | Câu cuối ngoài khoảng ban đầu | Tỷ lệ trong khoảng |
|---|---:|---:|---|---:|---:|
| train | 5997 | 5996 | 11 / 19 / 25 | 3 | 99.95% |
| val | 1795 | 1792 | 5 / 12 / 16 | 1 | 99.94% |
| test | 960 | 964 | 12 / 28 / 86 | 4 | 99.59% |
