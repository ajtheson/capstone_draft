# Khảo sát tổ hợp dự án test

- Dữ liệu nguồn: 8,752 requirement, 20 dự án.
- Taxonomy nguồn: 63 mã; 56 mã có mẫu, 7 mã không có mẫu.
- Test gồm 3, 4 dự án; chiếm 15%–20% requirement, tương ứng 1313–1750 câu.
- Ngưỡng khảo sát hỗ trợ từng mã: train 3, validation 1, test 1 requirement.
- Nhãn con hỗ trợ tổ tiên; mỗi requirement được đếm một lần cho mỗi mã.

## Phạm vi duyệt

| Số dự án test | Tổng tổ hợp đã xét | Tổ hợp đạt quy mô |
|---|---:|---:|
| 3 | 1140 | 403 |
| 4 | 4845 | 1906 |

Tổng cộng **2309 tổ hợp** đạt quy mô. Đây là duyệt toàn bộ tổ hợp có số dự án quy định, không lấy ngẫu nhiên và không giới hạn ở một số candidate đầu tiên.

## Nhãn cần xem xét ở mức toàn dataset

Mã không có mẫu: 1.5.2, 1.6.4, 2.2.1, 2.5.3, 2.6.2, 2.7.2, 2.7.3.

Các mã có mẫu nhưng không đạt điều kiện cần để phân bổ theo nguyên dự án:

| Mã | Tên | Requirement | Dự án hỗ trợ |
|---|---|---:|---:|
| 1.6.3 | Packaging & transportation | 3 | 2 |
| 2.2 | Compatibility | 2 | 2 |
| 2.2.2 | Interoperability | 2 | 2 |
| 2.3.6 | Accessibility | 2 | 2 |
| 2.6.5 | Testability | 2 | 2 |

Đủ tổng số mẫu và số dự án chỉ là điều kiện cần.

## Ý nghĩa các cột trong test_groups.csv

- `test_id`: mã nhận diện tổ hợp theo thứ tự duyệt, không phải thứ hạng.
- `test_projects`, `test_project_count`: danh sách và số dự án test.
- `test_requirements`, `test_ratio`: số câu và tỷ lệ test trên toàn dataset.
- `development_requirements`: số câu còn lại để chia train–validation.
- `labels_missing_from_test`: mã có mẫu trong dataset nhưng test chưa đủ hỗ trợ.
- `labels_with_insufficient_remaining_requirements`: phần còn lại không đủ tổng mẫu cho train và validation, kể cả khi được chia theo từng câu.
- `labels_with_indivisible_remaining_support`: đủ tổng mẫu nhưng không phân bổ được RIÊNG mã đó vào train–validation khi giữ nguyên dự án.
- `labels_needing_review_count`: số mã có mẫu thuộc ít nhất một nhóm trở ngại trên. Không cộng ba nhóm vì một mã có thể thuộc nhiều nhóm. Các mã không có mẫu được ghi riêng trong báo cáo.

Ví dụ: phần còn lại có hỗ trợ một mã là 2 câu ở dự án A và 2 câu ở dự án B. Tổng là 4 nhưng không thể chia nguyên dự án thành train ≥ 3 và validation ≥ 1.

## Tần suất trở ngại theo mã có mẫu

Mỗi ô là số tổ hợp test có trở ngại tương ứng; một mã có thể xuất hiện ở nhiều cột.

| Mã | Test thiếu hỗ trợ | Phần còn lại thiếu tổng mẫu | Đủ tổng mẫu nhưng không tách được dự án |
|---|---:|---:|---:|
| 1.1.4 | 1 | 0 | 0 |
| 1.2.1 | 376 | 2 | 0 |
| 1.2.3 | 380 | 0 | 0 |
| 1.2.5 | 21 | 0 | 0 |
| 1.3.1 | 1 | 0 | 0 |
| 1.4.2 | 134 | 0 | 0 |
| 1.5 | 625 | 14 | 1 |
| 1.5.1 | 625 | 14 | 1 |
| 1.6 | 209 | 0 | 0 |
| 1.6.1 | 817 | 187 | 12 |
| 1.6.2 | 446 | 19 | 2 |
| 1.6.3 | 1405 | 2309 | 0 |
| 2.1.2 | 1358 | 459 | 0 |
| 2.1.3 | 27 | 0 | 0 |
| 2.2 | 1483 | 2309 | 0 |
| 2.2.2 | 1483 | 2309 | 0 |
| 2.3.1 | 299 | 0 | 0 |
| 2.3.2 | 123 | 0 | 0 |
| 2.3.5 | 6 | 0 | 0 |
| 2.3.6 | 1402 | 2309 | 0 |
| 2.4 | 10 | 0 | 0 |
| 2.4.1 | 860 | 204 | 0 |
| 2.4.2 | 624 | 12 | 0 |
| 2.4.3 | 762 | 93 | 1 |
| 2.4.4 | 565 | 5 | 0 |
| 2.5.4 | 57 | 0 | 0 |
| 2.6 | 219 | 0 | 0 |
| 2.6.1 | 565 | 10 | 0 |
| 2.6.3 | 1246 | 84 | 0 |
| 2.6.4 | 990 | 161 | 13 |
| 2.6.5 | 1417 | 2309 | 0 |
| 2.7 | 13 | 0 | 0 |
| 2.7.1 | 13 | 0 | 0 |

## Một số tổ hợp để đọc chi tiết

Bảng minh họa tối đa 10 tổ hợp có ít mã cần xem xét nhất, đồng hạng theo mã tổ hợp. Đây không phải danh sách test được chọn và không chứng minh số phép cắt tối thiểu: mã cha và con có thể cùng được đếm.

| Mã | Dự án test | Requirement test | Tỷ lệ test | Số mã cần xem xét |
|---|---|---:|---:|---:|
| T0844 | 2,4,5,10 | 1677 | 19.16% | 5 |
| T1351 | 4,5,9,11 | 1746 | 19.95% | 5 |
| T1355 | 4,5,10,11 | 1641 | 18.75% | 5 |
| T0082 | 2,4,5 | 1434 | 16.38% | 6 |
| T0085 | 2,4,18 | 1421 | 16.24% | 6 |
| T0091 | 2,6,16 | 1674 | 19.13% | 6 |
| T0093 | 2,7,16 | 1518 | 17.34% | 6 |
| T0097 | 2,9,16 | 1672 | 19.10% | 6 |
| T0099 | 2,10,16 | 1567 | 17.90% | 6 |
| T0103 | 2,12,16 | 1470 | 16.80% | 6 |

## Phạm vi kết quả

- Các dòng CSV là tổ hợp TEST đạt quy mô, chưa phải bộ train–validation–test hợp lệ.
- Kiểm tra từng mã riêng lẻ chưa chứng minh tồn tại một cách chia đáp ứng mọi mã đồng thời.
