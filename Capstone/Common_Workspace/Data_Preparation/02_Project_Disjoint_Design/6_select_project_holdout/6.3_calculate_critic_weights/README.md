# Tính trọng số CRITIC

Tính ba trọng số từ tương quan Pearson và độ lệch chuẩn của toàn bộ 18 ứng viên trước lọc Pareto.

## Input

Hai file trong `input/` được sao chép từ `6.2_analyze_correlation/output/`:

- `correlation_matrix.csv`: ma trận Pearson 3×3.
- `standard_deviations.csv`: ba độ lệch chuẩn tổng thể (`ddof = 0`).

Dùng số đầy đủ trong CSV, không lấy số làm tròn từ báo cáo Markdown.

## Chạy

Python 3.11 trở lên, chỉ dùng thư viện chuẩn. Mở terminal tại folder này:

```powershell
python -B -X utf8 .\calculate_critic_weights.py
```

## Output và công thức

`output/critic_weights.csv` gồm ba dòng, mỗi dòng là một chỉ số:

| Cột | Cách tính |
|---|---|
| `indicator` | `oov_score`, `tfidf_score` hoặc `sbert_score` |
| `population_std` | Độ lệch chuẩn `σ_j` từ input |
| `conflict_sum` | `S_j = Σ_k (1 − r_jk)` |
| `information_content` | `C_j = σ_j × S_j` |
| `weight` | `w_j = C_j / Σ_k C_k` |

Tổng lấy trên cả ba chỉ số. Tự tương quan bằng 1 nên đóng góp bằng 0 vào tổng mức xung đột. Trọng số không âm và có tổng bằng 1 trong sai số số thực. Chương trình dừng nếu input không hợp lệ hoặc tổng lượng thông tin bằng 0.

CRITIC kết hợp độ phân tán và quan hệ giữa các chỉ số; trọng số không chỉ phụ thuộc độ lệch chuẩn. Trọng số mô tả tập ứng viên đang xét, chưa cho biết chỉ số nào dự báo hiệu năng mô hình tốt hơn. Bước này chưa tổng hợp điểm hoặc xếp hạng ứng viên.

Nguồn: [Diakoulaki, Mavrotas và Papayannakis (1995)](https://doi.org/10.1016/0305-0548(94)00059-H) và [công thức CRITIC trong tài liệu pymcdm](https://pymcdm.readthedocs.io/en/v1.3.0/modules/objective_weights.html#critic-method).
