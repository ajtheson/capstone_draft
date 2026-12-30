# Tổng hợp điểm và xếp hạng

Xếp hạng sáu ứng viên Pareto theo tổng có trọng số CRITIC. Đối chiếu thêm với trọng số bằng nhau để xem thứ hạng thay đổi ra sao.

## Input

| File trong `input/` | Nguồn |
|---|---|
| `pareto_candidates.csv` | `6.4_filter_pareto/output/pareto_candidates.csv` |
| `critic_weights.csv` | `6.3_calculate_critic_weights/output/critic_weights.csv` |

Giữ điểm chuẩn hóa và trọng số từ toàn bộ 18 ứng viên. Không chuẩn hóa lại, không tính lại trọng số trên sáu ứng viên và không dùng số phần trăm đã làm tròn.

## Chạy

Python 3.11 trở lên, chỉ dùng thư viện chuẩn. Mở terminal tại folder này:

```powershell
python -B -X utf8 .\rank_candidates.py
```

## Output và cách tính

`output/ranking_summary.csv` là bảng rút gọn sáu dòng, gồm đúng bốn cột: `test_id`, `critic_score`, `critic_rank`, `equal_rank`. Điểm giữ độ chính xác số thực; thứ tự theo điểm CRITIC giảm dần.

`output/candidate_ranking.csv` gồm sáu dòng, sắp theo điểm CRITIC giảm dần:

| Cột | Nội dung |
|---|---|
| `test_id` | ID ứng viên |
| `oov_rate`, `tfidf_cosine`, `sbert_cosine` | Ba giá trị gốc |
| `oov_score`, `tfidf_score`, `sbert_score` | Ba điểm chuẩn hóa, giữ nguyên từ input |
| `critic_oov_contribution`, `critic_tfidf_contribution`, `critic_sbert_contribution` | Điểm chuẩn hóa nhân trọng số CRITIC tương ứng |
| `critic_score` | Tổng ba phần đóng góp |
| `critic_rank` | Hạng theo điểm CRITIC, điểm cao hơn đứng trước |
| `equal_score` | Trung bình cộng ba điểm chuẩn hóa, tương ứng trọng số 1/3 mỗi chỉ số |
| `equal_rank` | Hạng theo điểm khi trọng số bằng nhau |

Xếp hạng bằng số đầy đủ. Nếu điểm bằng nhau thì cùng hạng theo quy tắc 1, 1, 3; ID chỉ xác định thứ tự hiển thị giữa các dòng bằng điểm. Không thêm ngưỡng coi là bằng nhau. Chương trình dừng nếu ID trùng, giá trị không hợp lệ, thiếu trọng số hoặc tổng trọng số khác 1 ngoài sai số số thực.

Tổng có trọng số cho phép chỉ số cao bù cho chỉ số thấp. Vì vậy, bảng dùng để chọn mức khác biệt văn bản tổng hợp cao, không bảo đảm từng chỉ số đều cao hoặc mô hình sẽ có hiệu năng thấp nhất. So sánh CRITIC với trọng số bằng nhau chỉ kiểm tra hai cấu hình này, chưa chứng minh ổn định với mọi trọng số. Code tính điểm và thứ hạng, chưa chốt bộ chia cuối cùng.

Phương pháp tổng có trọng số tham khảo [tài liệu pymoo](https://pymoo.org/misc/decomposition.html#weighted-sum). Việc dùng CRITIC làm cấu hình chính và trọng số bằng nhau để đối chiếu là thiết kế lựa chọn của nghiên cứu này.
