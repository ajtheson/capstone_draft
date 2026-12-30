# Data Preparation

Chuẩn bị dữ liệu cho bài toán phân loại yêu cầu phần mềm FR/NFR đa nhãn phân cấp, từ lựa chọn SRS đến các bộ dữ liệu dùng để huấn luyện và đánh giá.

Luồng chính: **Tạo dataset → thiết kế chia theo project và rút taxonomy → tiền xử lý → khảo sát độ dài → tạo các bộ chia.** PROMISE được ánh xạ theo taxonomy rút gọn, tiền xử lý theo cùng quy tắc và giữ riêng làm tập đánh giá ngoài.

| Bước | Folder | Nội dung |
| :---- | :---- | :---- |
| 1 | [01\_Dataset\_Creation](http://01_Dataset_Creation/README.md) | Chọn SRS, trích xuất, khử trùng, gán nhãn độc lập, đo đồng thuận, phân xử, hợp nhất dataset và thống kê độ phủ. |
| 2 | [02\_Project\_Disjoint\_Design](http://02_Project_Disjoint_Design/) | Khảo sát hỗ trợ nhãn theo project, rút gọn taxonomy, tạo ứng viên, đo khác biệt và lựa chọn Project-holdout T1447. |
| 3 | [03\_PROMISE\_Preparation](http://03_PROMISE_Preparation/README.md) | Ánh xạ nhãn PROMISE sang cùng taxonomy với dataset chính. |
| 4 | [04\_Requirements\_Preprocessing](http://04_Requirements_Preprocessing/README.md) | Tiền xử lý văn bản cho dataset chính và PROMISE; thực hiện các quyết định loại trùng PROMISE đã xác nhận. |
| 5 | [05\_Word\_Length\_Survey](http://05_Word_Length_Survey/README.md) | Khảo sát độ dài trước và sau tiền xử lý để hỗ trợ lựa chọn ngưỡng chia theo số từ. |
| 6 | [06\_Training\_Splits](http://06_Training_Splits/README.md) | Tạo train/validation/test cho Random, Word-length và Project-holdout; xuất PROMISE test và vocabulary dùng chung. |

Đầu ra dùng cho mô hình nằm trong [06\_Training\_Splits/output](http://06_Training_Splits/output/), gồm các file Excel, vocabulary, báo cáo hỗ trợ nhãn và lịch sử điều chỉnh bộ chia.

Mỗi bước có hướng dẫn và dữ liệu đầu vào–đầu ra riêng. Xem [quy trình tạo dataset](http://01_Dataset_Creation/dataset_create_process.md) để theo dõi phần xây dựng dữ liệu.

Với requirement dừng ở nhãn cha vẫn còn nhãn con, các hậu duệ chưa xác định được masking: bỏ qua khi tính loss, chọn threshold và đánh giá, đồng thời vẫn sử dụng các nhãn đã xác định. PROMISE không tham gia huấn luyện hoặc chọn threshold; threshold được chọn trên validation.