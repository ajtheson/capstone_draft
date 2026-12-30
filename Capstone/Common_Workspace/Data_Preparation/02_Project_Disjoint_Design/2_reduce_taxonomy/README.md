# Rút gọn taxonomy

Khảo sát các phương án rút cây, sau đó áp dụng mapping đã được lựa chọn để tạo dataset và taxonomy thực nghiệm.

## Chạy

Python 3.11 trở lên. Mở terminal tại folder này:

```powershell
python -m pip install -r requirements.txt
python -B -X utf8 .\survey_taxonomy.py
python -B -X utf8 .\apply_taxonomy.py
```

## Dữ liệu và quyết định

- `input/`: dataset nguồn, guideline và danh sách nhóm test đạt quy mô.
- `constraints.json`: quy mô test và hỗ trợ nhãn 3–1–1.
- `taxonomy_proposals.json`: các phương án đưa vào khảo sát.
- `taxonomy_decision.md`: quyết định rút cây và lý do.
- `taxonomy_mapping.json`: mapping các nhãn theo quyết định rút cây.

Sau mapping, mỗi đường đi chỉ lưu nhãn sâu nhất. Ví dụ, `2.3.5,2.3.6` thành `2.3.5` khi `2.3.6` được nâng lên `2.3`; nhãn `2.3` đã được bao hàm bởi `2.3.5`. Các nhãn thuộc nhánh khác vẫn được giữ.

## Kết quả

- `output/taxonomy_feasibility.csv`, `output/survey_report.md`: số liệu khảo sát.
- `output/dataset_reduced.csv`, `output/taxonomy_reduced.json`: dataset và taxonomy sau mapping.
- `output/feasible_test_groups.csv`: các nhóm test có ít nhất một cách chia đạt 3–1–1 đồng thời.
- `output/taxonomy_tree.png`: hình cây rút gọn, đọc từ JSON.

Bộ chia chứng minh chưa được tối ưu tỷ lệ train–validation. Chạy lại ghi đè các file đầu ra.
