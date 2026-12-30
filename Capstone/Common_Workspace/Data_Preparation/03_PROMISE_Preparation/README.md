# Chuẩn bị PROMISE theo cây rút gọn

Ánh xạ nhãn PROMISE sang cùng taxonomy với dataset chính. Giữ nguyên văn bản, nguồn gốc dự án, thứ tự và số requirement.

## Input

- `input/PROMISE_exp.xlsx`: file nguồn, sheet `data`, các cột `project_id`, `text`, `labels`.
- `input/taxonomy_reduced.json`: bản sao từ `02_Project_Disjoint_Design/2_reduce_taxonomy/output/taxonomy_reduced.json`.

Dùng bảng `removed_code_to_retained_ancestor` trong JSON, bao gồm cả các mã không xuất hiện trong dataset chính nhưng có thể xuất hiện ở PROMISE. Các mã còn trong cây được giữ nguyên. Sau ánh xạ, bỏ nhãn lặp và nhãn tổ tiên dư thừa nếu cùng câu đã ghi nhận nhãn con. Nhãn ngoài cây và bảng ánh xạ làm chương trình dừng, không tự bỏ câu hoặc đoán nhãn mới.

## Chạy

Python 3.11 trở lên. Mở terminal tại folder này:

```powershell
python -m pip install -r requirements.txt
python -B -X utf8 .\prepare_promise.py
```

## Output

| File trong `output/` | Nội dung |
|---|---|
| `promise_reduced.csv` | Dataset ba cột `project_id`, `requirement`, `label`; nhiều nhãn cách nhau bằng dấu phẩy |
| `label_mapping_trace.csv` | Chỉ các câu thay đổi bộ nhãn: dòng Excel nguồn, project ID, nhãn gốc và nhãn sau ánh xạ |
| `label_coverage.csv` | Số requirement và số dự án có từng nhãn của cây rút gọn, tính cả tổ tiên |
| `preparation_report.md` | Số câu, dự án, số câu thay đổi, độ phủ nhãn và các nhãn dừng ở cha còn nhãn con |

CSV lưu UTF-8 có BOM. Input không bị ghi đè. Chưa tiền xử lý văn bản hoặc chia lại PROMISE.

Nhãn dừng ở một cha vẫn còn con không xác định được nhãn con nào đúng. Giữ file gốc và dòng truy vết để chuẩn bị masking sau này; không tự coi mọi nhãn con chưa ghi nhận là âm. Nhãn L2 đã trở thành nhãn cuối của cây không thuộc trường hợp này. PROMISE là tập đánh giá ngoài, không dùng để thay đổi taxonomy, chọn bộ chia, huấn luyện hoặc chọn threshold.
