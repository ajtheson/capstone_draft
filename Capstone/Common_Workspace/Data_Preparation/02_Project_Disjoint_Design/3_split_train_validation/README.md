# Chia train–validation theo dự án

Với mỗi nhóm test trong `input/feasible_test_groups.csv`, chia các dự án còn lại thành train và validation. Mọi nhãn phải đạt hỗ trợ 3–1–1 trong train–validation–test.

## Quy tắc lựa chọn

1. Giữ nguyên dự án test. Một dự án chỉ thuộc một trong ba tập.
2. Duyệt các cách chia nguyên dự án còn lại, giữ những cách đạt hỗ trợ nhãn tối thiểu.
3. Chọn cách có số requirement validation gần 25% phần ngoài test nhất; train nhận phần còn lại. Tỷ lệ 75–25 tính theo requirement, không theo số dự án và không theo toàn dataset.
4. Nếu nhiều cách cùng gần mục tiêu nhất, sắp danh sách dự án validation của từng cách theo ID tăng dần, rồi sắp các cách theo thứ tự đó. Chọn một cách bằng seed `42` trong `config.json`.

Ví dụ: phần ngoài test có 6.000 câu thì validation mục tiêu là 1.500 câu. Nếu hai cách chia đều đạt hỗ trợ nhãn và cùng có 1.500 câu validation, seed dùng để chọn một trong hai. Nếu có một cách 1.480 câu và một cách 1.520 câu, chúng cũng cùng lệch 20 câu nên được xử lý như nhau. “Tương đương” ở đây chỉ xét điều kiện hỗ trợ và độ lệch tỷ lệ, không có nghĩa phân bố nhãn hoặc nội dung giống nhau.

Cả các phương án lệch mục tiêu vẫn được xét nếu đạt hỗ trợ nhãn; không ép đúng 75–25 khi phải giữ nguyên dự án. “25%” luôn tính lại trên phần ngoài test của từng nhóm. Khởi tạo lại cùng seed cho mỗi nhóm nên đổi thứ tự xử lý các nhóm không làm đổi kết quả. Giữ cùng dữ liệu, cấu hình và phiên bản Python để tái hiện phép chọn; không thử các seed theo kết quả mô hình.

## Chạy

Python 3.11 trở lên, không cần cài thêm thư viện. Mở terminal tại folder này:

```powershell
python -B -X utf8 .\split_train_validation.py
```

## Dữ liệu và kết quả

- `input/`: dataset, taxonomy rút gọn và các nhóm test khả thi.
- `config.json`: tỷ lệ train–validation trên phần ngoài test và seed xử lý đồng hạng.
- `output/split_candidates.csv`: một bộ chia cho mỗi nhóm test, số câu, tỷ lệ và số phương án đồng hạng.
- `output/label_support.csv`: số requirement hỗ trợ từng mã trong ba tập.
- `output/split_report.md`: thống kê các bộ chia.

`feasible_partition_count` là tổng số cách chia train–validation đạt hỗ trợ nhãn cho một nhóm test. `optimal_partition_count` là số cách cùng gần tỷ lệ mục tiêu nhất. Hai số này không phải số mô hình được huấn luyện.

Các cột `*_ratio_total` lấy toàn dataset làm mẫu số. Các cột `*_ratio_development` lấy phần ngoài test làm mẫu số. Chạy lại ghi đè các file đầu ra.
