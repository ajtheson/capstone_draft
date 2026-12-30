# Khảo sát các phương án rút gọn taxonomy

- Dữ liệu: 8,752 requirement, 20 dự án.
- Taxonomy nguồn: 63 mã.
- Hỗ trợ nhãn: train ≥ 3, validation ≥ 1, test ≥ 1 requirement; giữ nguyên dự án.

## Kết quả kiểm tra đồng thời

Các phương án dùng mapping chung và mapping riêng trong `taxonomy_proposals.json`. Các mã không có mẫu không tham gia ràng buộc hỗ trợ của khảo sát.

| Phương án | L1 | L2 | L3 | Câu đổi nhãn | Nhóm test đạt quy mô | Qua kiểm tra riêng từng mã | Khả thi đồng thời | Vô nghiệm | Chưa xác định | Test 3 dự án khả thi | Test 4 dự án khả thi |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| support_only | 2 | 12 | 37 | 9 | 2309 | 3 | 0 | 3 | 0 | 0 | 0 |
| raise_resource_utilization | 2 | 12 | 36 | 15 | 2309 | 23 | 18 | 5 | 0 | 1 | 17 |
| raise_modifiability | 2 | 12 | 36 | 16 | 2309 | 13 | 7 | 6 | 0 | 5 | 2 |

## Kiểm tra gộp nhánh

Mapping khảo sát: `1.5.1 → 1.5`, `2.7.1 → 2.7`.

| Phương án | Số mã sau gộp | Câu đổi nhãn so với nguồn | Ràng buộc hỗ trợ tương đương |
|---|---:|---:|---|
| support_only | 49 | 52 | Có |
| raise_resource_utilization | 48 | 58 | Có |
| raise_modifiability | 48 | 59 | Có |

## Đọc bảng chi tiết

`taxonomy_feasibility.csv` chỉ liệt kê các nhóm vượt kiểm tra riêng từng mã rồi được kiểm tra đồng thời.

- `scenario`: tên phương án trong cấu hình khảo sát.
- `test_id`, `test_projects`, `test_requirements`, `test_ratio`: nhóm test và quy mô.
- `joint_status`: `feasible` có nghiệm; `infeasible` đã duyệt hết mà không có nghiệm; `undetermined` dừng tại giới hạn tìm kiếm nên chưa kết luận.
- `proof_train_projects`, `proof_validation_projects`: một bộ chia chứng minh sự tồn tại của nghiệm.
- `proof_train_requirements`, `proof_validation_requirements`: số câu trong bộ chia chứng minh.
- `search_nodes`: số trạng thái tìm kiếm đã xét.

Số nhóm khả thi là số tập dự án test khác nhau, không phải tổng số cách chia ba tập. Bộ chia chứng minh chưa được tối ưu tỷ lệ train–validation.
