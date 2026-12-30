# Bước 8 — Thống kê độ phủ dataset và taxonomy

Tập phân tích có **8,752 requirement thuộc 20 dự án**, đọc trực tiếp từ `../7_merge_annotations/final_dataset.xlsx`. Bước 8 không lọc thêm record hoặc thay đổi nhãn.

## 1. Nguồn dữ liệu và cách tính

- Dataset đầu vào có ba cột `project_id`, `requirement`, `label`, không có nhãn `0`.
- Bản hợp nhất bước 7 chỉ dùng để đối chiếu thứ tự, câu, dự án, nhãn và lấy ID nguồn, tên dự án, nguồn quyết định.
- Đối chiếu số lượng: **8,752 requirement + 20 record nhãn `0` đã loại ở bước 7 = 8,772 record hợp nhất**.
- Mỗi mã được tính tối đa một lần trên một requirement. Có mã con thì tính cả tổ tiên; không suy nhãn con từ nhãn cha.
- Tỷ lệ nhãn dùng tổng requirement làm mẫu số. Tỷ lệ theo dự án dùng số requirement của chính dự án đó.
- Nhãn có 0 mẫu và tổ hợp dự án–nhãn có 0 mẫu vẫn xuất hiện trong bảng.

## 2. Phân bố FR/NFR

| Nhóm loại trừ nhau | Requirement | Tỷ lệ |
|---|---:|---:|
| FR_only | 6,807 | 77.78% |
| NFR_only | 939 | 10.73% |
| FR_and_NFR | 1,006 | 11.49% |

Ba nhóm trên loại trừ nhau. Một requirement có thể mang cả FR và NFR; tổng số lượt nhãn có thể vượt số requirement.

## 3. Độ phủ theo tầng

| Tầng | Tổng nhãn | Có mẫu | Chưa có mẫu | Dưới 30 record | Dưới 3 dự án | Record chưa đủ thông tin ở tầng này |
|---|---:|---:|---:|---:|---:|---:|
| L1 | 2 | 2 | 0 | 0 | 0 | 0 |
| L2 | 13 | 13 | 0 | 4 | 1 | 20 |
| L3 | 48 | 41 | 7 | 27 | 11 | 100 |

Nhãn lá chưa có mẫu: **1.5.2, 1.6.4, 2.2.1, 2.5.3, 2.6.2, 2.7.2, 2.7.3**.
Nhãn lá có mẫu nhưng chỉ xuất hiện ở 1–2 dự án: **1.6.3, 2.2.2, 2.3.6, 2.6.5**.

Các cờ dưới 30 record, dưới 3 dự án, tập trung ít nhất 80% vào một dự án và kappa trước phân xử dưới 0,60 chỉ hỗ trợ đọc bảng. Đây không phải quy tắc tự loại hoặc gộp nhãn. Các tổng dưới ngưỡng bao gồm cả nhãn có 0 mẫu.

## 4. Độ phủ nhãn và dự án

| L2 | Tên | Requirement | Dự án có mẫu | Tỷ trọng ở dự án lớn nhất |
|---|---|---:|---:|---:|
| 1.1 | Functional requirements | 2,306 | 20 | 15.4% |
| 1.2 | Interfaces | 4,969 | 20 | 11.5% |
| 1.3 | Operations | 274 | 20 | 14.6% |
| 1.4 | Data | 3,258 | 20 | 10.5% |
| 1.5 | Verification | 12 | 5 | 33.3% |
| 1.6 | Life cycle | 27 | 8 | 40.7% |
| 2.1 | Performance | 113 | 18 | 24.8% |
| 2.2 | Compatibility | 2 | 2 | 50.0% |
| 2.3 | Usability | 248 | 19 | 12.5% |
| 2.4 | Reliability | 33 | 14 | 24.2% |
| 2.5 | Security | 1,509 | 20 | 13.5% |
| 2.6 | Maintainability | 25 | 9 | 20.0% |
| 2.7 | Portability | 31 | 14 | 16.1% |

Tỷ trọng ở dự án lớn nhất dùng tổng requirement có nhãn đó làm mẫu số. Nếu nhiều dự án bằng nhau, chọn project ID nhỏ nhất để hiển thị. Nhãn không có mẫu để trống dự án lớn nhất và tỷ trọng.

Một nhãn chỉ có ở một hoặc hai dự án sẽ hạn chế khả năng có mẫu ở cả ba tập project-disjoint. Có mặt ở ít nhất ba dự án vẫn chưa bảo đảm tồn tại một cách chia đáp ứng đồng thời mọi nhãn. Bước này chưa tạo hoặc xác nhận phương án chia dữ liệu.

## 5. Dừng ở nhãn cha

Có **100 requirement** có ít nhất một nhánh dừng trước L3. Danh sách nằm trong sheet `parent_stops`; ID là ID nguồn từ bản hợp nhất bước 7.

| Nhóm độ sâu trực tiếp | Requirement |
|---|---:|
| L1_only | 18 |
| L2_only | 49 |
| leaf_only | 8,652 |
| mixed_depth | 33 |

Số requirement đủ thông tin cho mọi nhánh ở L2: **8,732**; ở L3: **8,652**.

Một nhánh có mã lá không làm rõ nhánh khác đang dừng ở cha. Dừng ở nhãn cha đúng guideline không phải bất đồng chưa giải quyết. Không mở rộng nhãn cha thành các nhãn con và không coi tầng chưa xác định là nhãn âm.

## 6. Đồng thuận trước phân xử

Các cột `iaa_*` lấy từ bước 4 để tham khảo, không tính lại bằng nhãn cuối. Mẫu số riêng L1/L2/L3 lần lượt là **8,752 / 8,663 / 8,581**. Kappa không xác định giữ ô trống. Tỷ lệ bất đồng theo nhãn dùng positive union trong cohort tương ứng.

| Tầng | N giao thoa | Exact-set agreement | Mean Jaccard |
|---|---:|---:|---:|
| L1 | 8,581 | 92.58% | 0.9622 |
| L2 | 8,581 | 76.94% | 0.8790 |
| L3 | 8,581 | 72.52% | 0.8521 |

Các chỉ số này mô tả hai lượt gán nhãn độc lập, không phải độ chính xác của nhãn cuối hoặc hiệu năng mô hình.

## 7. Biểu đồ

| File | Nội dung |
|---|---|
| [fig01_fr_nfr_distribution.png](figures/fig01_fr_nfr_distribution.png) | Ba nhóm FR-only, NFR-only và FR+NFR. |
| [fig02_project_sizes.png](figures/fig02_project_sizes.png) | Số requirement của từng dự án. |
| [fig04_taxonomy_leaf_distribution.png](figures/fig04_taxonomy_leaf_distribution.png) | Phân bố đủ 48 nhãn lá. |
| [fig05_taxonomy_level2_distribution.png](figures/fig05_taxonomy_level2_distribution.png) | Độ phủ 13 nhóm L2: có nhãn lá và chỉ dừng ở nhóm. |
| [fig08_project_leaf_coverage.png](figures/fig08_project_leaf_coverage.png) | Ma trận hiện diện dự án × 48 nhãn lá. |
| [fig09_label_project_support.png](figures/fig09_label_project_support.png) | Số dự án có mẫu cho từng nhãn lá. |

Các hình dùng số liệu từ cùng kết quả tính đã xuất ra Excel. PNG được lưu ở 300 DPI. Cách trình bày bốn hình độ phủ được tham khảo từ `statistic_code`; bước 8 có code vẽ riêng và không đọc output của folder đó.

## 8. Kiểm tra và phạm vi bàn giao

- Đọc trực tiếp dataset ba cột, kiểm tra không có nhãn `0` và đối chiếu từng dòng với bước 7.
- Đếm độc lập 63 mã; đối chiếu số requirement, số dự án và tổng theo dự án.
- Đối chiếu tổng ba nhóm FR/NFR, bốn nhóm độ sâu và danh sách dừng ở cha.
- Thực hiện 6 kiểm tra ranh giới về nhãn tổ tiên, nhánh hỗn hợp, nhãn cha dư thừa và mã `0`.
- Đọc lại toàn bộ ô của năm sheet sau khi xuất; đối chiếu nội dung file nguồn trước/sau.

Bước 8 chỉ thống kê và trực quan hóa. Giữ nguyên taxonomy, nhãn và nội dung requirement. Các quyết định rút nhánh hoặc thiết kế train/validation/test cần được xem xét riêng.
