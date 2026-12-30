# Quyết định chia dữ liệu theo độ dài

Chọn ngưỡng theo số từ sau tiền xử lý (`word_count_after`):

| Tập | Khoảng độ dài ban đầu | Số requirement |
|---|---|---:|
| Validation | ≤14 từ | 1795 |
| Train | 15–25 từ | 5997 |
| Test | ≥26 từ | 960 |

## Cơ sở lựa chọn

[Khảo sát phân bố](../05_Word_Length_Survey/output/survey_report.md) trên 8752 requirement cho thấy độ dài phổ biến nhất là 17 từ, median 18 từ, Q1 15 từ và Q3 22 từ. Chọn khoảng 15–25 từ cho train để bao gồm vùng tập trung quanh đỉnh phân bố; phần ngắn hơn dành cho validation, phần dài hơn dành cho test.

Kế thừa nguyên tắc dùng câu ngắn/trung bình/dài của [bài báo gốc, mục 3.4.4 và Algorithm 1](../../02_References/10_Evaluating%20Robustness%20of%20Hierarchical%20and%20Multi-Label%20Requirements%20Classification%20Effects%20of%20Data%20Partitioning%20and%20Supervision%20Design.pdf), với ngưỡng phù hợp dữ liệu hiện tại. Tỷ lệ từng tập là kết quả của ngưỡng đã chọn, không ép về 70–20–10. Validation ban đầu chiếm 20,51%, nên không cần bổ sung để đạt mục tiêu khoảng 20% như bài gốc.

## Điều chỉnh độ phủ

Sau phân chia theo độ dài, cho phép chuyển một số requirement để đạt train ≥3, validation ≥1, test ≥1 cho toàn bộ 48 mã của cây rút gọn. Số hỗ trợ được tính cho nhãn ghi nhận và tổ tiên; nhãn cha không tự tạo nhãn con.

Việc bổ sung độ phủ có thể tạo ngoại lệ ngoài khoảng độ dài ban đầu. Mọi lần chuyển được ghi trong `output/word_length_repairs.csv`; `output/split_report.md` nêu quy mô trước/sau, độ dài và số câu nằm ngoài khoảng của mỗi tập. Giữ toàn bộ requirement, kể cả các câu ngoài ngưỡng IQR của phần khảo sát.

Các ngưỡng được chốt trước huấn luyện; việc sửa độ phủ chỉ dựa trên độ dài và annotation.
