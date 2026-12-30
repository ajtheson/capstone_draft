# Khảo sát nhóm dự án test

Duyệt các nhóm test gồm 3–4 dự án, chiếm 15–20% requirement. Ghi nhận các nhãn thiếu hỗ trợ để khảo sát rút cây; chưa chọn test cuối cùng.

## Chạy

Python 3.11 trở lên, không cần cài thêm thư viện. Mở terminal tại folder này:

```powershell
python -B -X utf8 .\survey_test_groups.py
```

## Dữ liệu và kết quả

- `input/final_dataset.csv`: dữ liệu ba cột `project_id,requirement,label`, không có nhãn `0`.
- `input/annotation_guildline_en.md`: guideline chứa taxonomy ban đầu.
- `config.json`: quy mô test và hỗ trợ nhãn mục tiêu 3–1–1, tính theo requirement.
- `output/test_groups.csv`: toàn bộ nhóm test đạt quy mô và các trở ngại hỗ trợ nhãn.
- `output/survey_report.md`: thống kê và giải thích các cột.

Nhãn con được tính hỗ trợ cho tổ tiên, không suy thêm nhãn con từ nhãn cha. Kiểm tra train–validation trong khảo sát này thực hiện riêng từng nhãn, chưa xác nhận một cách chia đồng thời cho toàn bộ nhãn. Các mã không có mẫu được ghi riêng trong report.

Chạy lại sẽ ghi đè hai file trong `output/`; input được giữ nguyên.
