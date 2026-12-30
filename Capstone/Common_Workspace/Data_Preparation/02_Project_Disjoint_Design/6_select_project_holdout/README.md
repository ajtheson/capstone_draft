# Lựa chọn Project-holdout

Khảo sát các ứng viên dựa trên ba chỉ số khác biệt văn bản. Mỗi folder có input, output, code và hướng dẫn chạy riêng.

| Folder | Công việc | Input lấy từ |
|---|---|---|
| [6.1_normalize_metrics](6.1_normalize_metrics/README.md) | Chuẩn hóa ba chỉ số về 0–1 và cùng chiều | Bảng chỉ số của folder 4 và danh sách bộ chia của folder 3 |
| [6.2_analyze_correlation](6.2_analyze_correlation/README.md) | Tính Pearson và độ lệch chuẩn | Bảng chuẩn hóa của 6.1 |
| [6.3_calculate_critic_weights](6.3_calculate_critic_weights/README.md) | Tính ba trọng số CRITIC | Hai bảng thống kê CSV của 6.2 |
| [6.4_filter_pareto](6.4_filter_pareto/README.md) | Giữ các phương án không bị trội | Bảng chuẩn hóa của 6.1 |
| [6.5_rank_candidates](6.5_rank_candidates/README.md) | Tổng hợp điểm CRITIC và đối chiếu trọng số bằng nhau | Sáu ứng viên từ 6.4 và trọng số từ 6.3 |

Luồng tính trọng số: **6.1 → 6.2 → 6.3**, dùng toàn bộ 18 ứng viên. Luồng lọc: **6.1 → 6.4**, không dùng trọng số CRITIC và không chuẩn hóa lại.

Hai luồng gặp nhau tại **6.5** để tính điểm và xếp hạng sáu ứng viên; chưa chốt bộ chia cuối cùng.

Input được sao chép vào từng folder; khi thay đổi dữ liệu nguồn, cần thay bản sao tương ứng trước khi chạy lại. Lệnh chạy có trong README của từng folder.

Quy tắc, nguồn tham khảo và giới hạn diễn giải: [selection_protocol.md](selection_protocol.md).
