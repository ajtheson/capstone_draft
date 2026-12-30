# Quyết định rút gọn taxonomy

Giữ các requirement trong dataset, nhưng giảm độ chi tiết của những nhánh không đủ cơ sở để chia theo nguyên dự án với mức hỗ trợ 3–1–1. Giữ nguyên số hiệu các mã còn lại.

## Các mã không có mẫu

Không giữ bảy mã sau trong taxonomy thực nghiệm:

`1.5.2`, `1.6.4`, `2.2.1`, `2.5.3`, `2.6.2`, `2.7.2`, `2.7.3`.

Dataset không có mẫu dương cho các mã này để huấn luyện và đánh giá. Việc bỏ mã chỉ giới hạn phạm vi của thí nghiệm, không có nghĩa những loại yêu cầu này không tồn tại trong thực tế.

## Các nhãn thiếu hỗ trợ

| Nhãn nguồn | Nâng lên | Số requirement | Phân bố theo dự án |
|---|---|---:|---|
| `1.6.3` — Packaging & transportation | `1.6` | 3 | 9: 1; 11: 2 |
| `2.2`, `2.2.2` — Compatibility / Interoperability | `2` | 2 | 14: 1; 15: 1 |
| `2.3.6` — Accessibility | `2.3` | 2 | 10: 1; 11: 1 |
| `2.6.5` — Testability | `2.6` | 2 | 2: 1; 9: 1 |

Các nhãn này có quá ít mẫu và chỉ xuất hiện trong hai dự án. Nâng lên cha giúp giữ requirement ở mức phân loại rộng hơn. Riêng hai mã `2.2` và `2.2.2` cùng được hỗ trợ bởi hai câu; không cộng thành bốn câu. Chỉ nâng `2.2.2` lên `2.2` vẫn thiếu hỗ trợ, nên nâng cả nhánh có mẫu lên NFR (`2`).

## Chọn nâng Resource utilization, giữ Modifiability

Sau các phép nâng trên, vẫn có mâu thuẫn giữa hai nhãn:

- `2.1.2` — Resource utilization: dự án 5 có 1 câu, dự án 15 có 3 câu và dự án 16 có 2 câu. Để đạt 3–1–1, dự án 15 phải thuộc train, còn dự án 16 phải thuộc validation hoặc test.
- `2.6.4` — Modifiability: dự án 4, 6, 9 mỗi dự án có 1 câu; dự án 16 có 4 câu. Để cả ba tập đều có mẫu và train có ít nhất 3 mẫu, dự án 16 phải thuộc train.

Không thể giữ cả hai ràng buộc. Chọn **nâng `2.1.2 → 2.1` và giữ `2.6.4`**, vì:

- Nhánh Performance efficiency vẫn còn hai nhãn L3 có hỗ trợ lớn hơn: Time behavior có 79 câu và Capacity có 31 câu. Sau khi nâng Resource utilization, nhánh vẫn có L3 trong đủ 18 dự án như trước.
- Nhánh Maintainability ít dữ liệu chi tiết hơn. Nếu nâng Modifiability, số câu còn ít nhất một L3 trong nhánh giảm từ 23 xuống 17; số dự án còn L3 giảm từ 8 xuống 7.
- Phương án nâng Resource utilization có 18 nhóm test khả thi; phương án nâng Modifiability có 7 nhóm. Đây là căn cứ bổ sung, không phải lý do duy nhất để lựa chọn.

Lựa chọn này đánh đổi độ chi tiết trong phạm vi dataset, không xem Resource utilization kém quan trọng hoặc đồng nghĩa với các nhãn còn lại.

## Gộp hai nhánh một cha–một con

Chọn **`1.5.1 → 1.5`** và **`2.7.1 → 2.7`**, để hai nhánh kết thúc ở L2.

Sau khi bỏ các mã không có mẫu, mỗi nhánh chỉ còn một nhãn con có mẫu. Trong dataset nguồn, cha và con có cùng tập requirement: 12 câu cho `1.5` và 31 câu cho `2.7`; không có câu chỉ dừng ở cha. Giữ cả cha lẫn con sẽ tạo hai mức đầu ra cùng phạm vi mẫu trong hai nhánh này.

Việc gộp làm cây thực nghiệm gọn hơn và không thay đổi các ràng buộc hỗ trợ, nên giữ nguyên 18 nhóm test khả thi. Điều này không khẳng định cha và con đồng nghĩa trong taxonomy đầy đủ.

## Phạm vi sau rút gọn

- Giữ 8.752 requirement thuộc 20 dự án; không xóa câu hoặc chuyển dự án.
- Cây có 48 mã: 2 mã L1, 12 mã L2 và 34 mã L3.
- Có 58 câu thay đổi tập nhãn theo mapping.
- Có 18 nhóm test khả thi đồng thời: 1 nhóm gồm 3 dự án và 17 nhóm gồm 4 dự án. Chưa chọn một nhóm test cuối cùng.

Số liệu đối chiếu: [report khảo sát](output/survey_report.md). Mapping nhãn: [taxonomy_mapping.json](taxonomy_mapping.json).
