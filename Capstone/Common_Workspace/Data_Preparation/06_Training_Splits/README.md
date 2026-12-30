# Chia dữ liệu cho huấn luyện

Tạo ba bộ chia từ cùng dataset đã tiền xử lý: Random, Project-holdout và Word-length. Mỗi bộ xuất `train.xlsx`, `val.xlsx`, `test.xlsx` theo định dạng loader của model.

Xuất PROMISE sau tiền xử lý thành `output/promise/test.xlsx` để đánh giá ngoài.

## Input

| File trong `input/` | Nguồn |
|---|---|
| `main_processed.csv` | `04_Requirements_Preprocessing/output/main_processed.csv` |
| `promise_processed.csv` | `04_Requirements_Preprocessing/output/promise_processed.csv` |
| `taxonomy_reduced.json` | `02_Project_Disjoint_Design/2_reduce_taxonomy/output/taxonomy_reduced.json` |
| `project_holdout.json` | Phân hoạch T1447 trong `02_Project_Disjoint_Design/3_split_train_validation/output/split_candidates.csv` |

`config.json` quy định Random 70–20–10, ngưỡng Word-length, seed 42 và mức hỗ trợ nhãn train/val/test 3–1–1.

## Chạy

Python 3.11 trở lên. Mở terminal tại folder này:

```powershell
python -m pip install -r requirements.txt
python -B -X utf8 .\split_datasets.py
```

Xuất PROMISE:

```powershell
python -B -X utf8 .\prepare_promise_test.py
```

## Quy tắc chia

**Random:** dùng hai lần `train_test_split` như code gốc: giữ 70% cho train, chia phần còn lại thành val/test theo tỷ lệ 2:1; cả hai lần dùng seed 42. Làm tròn theo scikit-learn nên số câu là 6.126/1.750/876.

Code kiểm tra hỗ trợ nhãn và tự hoán đổi từng cặp requirement nếu thiếu, giữ nguyên số câu từng tập. Xử lý nhãn hiếm đang thiếu trước, ưu tiên câu bổ sung được nhiều nhãn thiếu. Khi các lựa chọn tương đương, dùng thứ tự ngẫu nhiên cố định theo seed 42. Mỗi lần đổi phải giảm thiếu hụt và không làm nhãn khác thiếu thêm; nếu không có hoán đổi hợp lệ thì dừng. Kết quả là **Random seed 42 có điều chỉnh độ phủ nhãn**.

**Project-holdout:** dùng phân hoạch T1447, số câu 5.376/1.797/1.579. Mỗi dự án chỉ thuộc một tập.

**Word-length:** ban đầu validation ≤14 từ, train 15–25 từ, test ≥26 từ, tính bằng `word_count_after`. Quyết định và lý do trong [word_length_decision.md](word_length_decision.md).

Code bổ sung độ phủ bằng cách chuyển câu, xử lý các thiếu hụt của train trước. Train ưu tiên nhận từ validation rồi test; validation/test ưu tiên nhận từ train, sau đó từ tập còn lại nếu train không thể cho câu mà vẫn giữ độ phủ. Mỗi lần chuyển phải giảm thiếu hụt và không tạo hoặc tăng thiếu hụt ở tập cho. Trong cùng tập cho, ưu tiên câu gần khoảng độ dài của tập nhận nhất, rồi câu bổ sung được nhiều nhãn thiếu; nếu còn tương đương, dùng thứ tự cố định theo seed 42. Tối đa 5 lần chuyển nhằm bổ sung mỗi mã nhãn. Nếu không tìm được cách chuyển hợp lệ, chương trình dừng trước khi xuất dữ liệu.

Cả ba bộ chia phải đạt train ≥3, val ≥1, test ≥1 requirement cho **tất cả 48 mã trong taxonomy**, gồm L1, L2, L3. Mỗi requirement được tính một lần cho nhãn ghi nhận và các tổ tiên; không suy ra nhãn con từ nhãn cha.

## Output

```text
output/
├── random/
│   ├── train.xlsx
│   ├── val.xlsx
│   └── test.xlsx
├── project_holdout/
│   ├── train.xlsx
│   ├── val.xlsx
│   └── test.xlsx
├── promise/
│   └── test.xlsx
├── word_length/
│   ├── train.xlsx
│   ├── val.xlsx
│   └── test.xlsx
├── label_vocab/
│   ├── labels_L1.txt
│   ├── labels_L2.txt
│   └── labels_L3.txt
├── label_support.csv
├── random_repairs.csv
├── word_length_repairs.csv
└── split_report.md
```

Mỗi Excel chỉ có một sheet dữ liệu với tám cột giữ nguyên từ input: `req_id`, `project_id`, `requirement_text`, `label`, `valid_labels`, `word_count_before`, `word_count_after`, `processed_text`. `valid_labels` là chuỗi danh sách như `['1.2.2', '1.4.1']`, loader hiện tại đọc được. Các dòng trong mỗi tập giữ thứ tự của input; ID không được đánh lại.

`label_support.csv` ghi số câu theo từng mã của ba bộ chia. `random_repairs.csv` ghi từng lần hoán đổi Random. `word_length_repairs.csv` ghi từng lần chuyển Word-length, gồm ID, tập cho/nhận, nhãn cần bổ sung và độ dài câu. `split_report.md` tổng hợp quy mô, độ phủ, phân hoạch dự án và các ngoại lệ độ dài. Ba file vocabulary gồm 2/12/34 mã, dùng chung cho ba bộ chia.

