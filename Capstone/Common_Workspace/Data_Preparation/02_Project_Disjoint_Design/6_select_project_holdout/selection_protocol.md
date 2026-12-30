# Quy tắc lựa chọn Project-holdout

## Chuẩn hóa ba chỉ số văn bản

### Phạm vi

Dùng toàn bộ 18 ứng viên trong `6.1_normalize_metrics/input/split_metrics.csv`, trước khi lọc Pareto. Mỗi chỉ số được chuẩn hóa riêng về khoảng 0–1, với điểm cao hơn biểu thị khác biệt lớn hơn theo chỉ số đó.

Không tính lại OOV, TF-IDF hoặc SBERT. Giữ ba giá trị gốc bên cạnh điểm chuẩn hóa. JSD, số câu và chỉ số từng dự án không tham gia phép chuẩn hóa này.

### Công thức

Trong từng công thức, `min` và `max` là giá trị nhỏ nhất và lớn nhất của chính chỉ số đó trong toàn bộ tập ứng viên:

| Điểm đầu ra | Cách tính | Chiều diễn giải |
|---|---|---|
| `oov_score` | `(OOV − min_OOV) / (max_OOV − min_OOV)` | OOV cao hơn có điểm cao hơn |
| `tfidf_score` | `(max_TFIDF − TFIDF) / (max_TFIDF − min_TFIDF)` | TF-IDF cosine thấp hơn có điểm cao hơn |
| `sbert_score` | `(max_SBERT − SBERT) / (max_SBERT − min_SBERT)` | SBERT cosine thấp hơn có điểm cao hơn |

Hai cosine được đảo chiều để cả ba cột điểm có cùng cách đọc. Nếu giá trị gốc trùng nhau thì điểm chuẩn hóa cũng trùng nhau; chưa cần xử lý thứ hạng hoặc chọn ngẫu nhiên.

### Ví dụ

Giả sử OOV thấp nhất là 5%, cao nhất là 8%. Ứng viên có OOV 6,5% nhận `oov_score = 0,5`.

Giả sử SBERT cosine thấp nhất là 0,94 và cao nhất là 0,98. Ứng viên có cosine 0,95 nhận `sbert_score = 0,75`, vì giá trị này gần phía ít tương đồng hơn trong phạm vi đã khảo sát.

Các số trên chỉ minh họa công thức, không phải kết quả dataset.

### Cách đọc và trường hợp cần lưu ý

- Điểm 1 là phía khác biệt lớn nhất và điểm 0 là phía khác biệt nhỏ nhất trong tập ứng viên, xét riêng từng chỉ số. Đây không phải độ khó tuyệt đối, xác suất hoặc hiệu năng mô hình.
- Min–max giữ quan hệ thứ tự và tỷ lệ chênh lệch trong từng chỉ số. Một khoảng chênh lệch gốc nhỏ vẫn có thể được kéo giãn thành 0–1; cần đọc cùng giá trị gốc.
- Nếu thêm hoặc bỏ ứng viên, các mốc min–max có thể thay đổi. Vì vậy, cố định tập ứng viên và không tính lại mốc chỉ trên các phương án còn lại sau lọc Pareto.
- Nếu `max = min`, chỉ số không phân biệt được các ứng viên. Phép chuẩn hóa dừng để xem xét cách xử lý, không tự gán điểm cho trường hợp này.
- ID phải duy nhất, khớp danh sách bộ chia; không chấp nhận giá trị trống, NaN, vô hạn hoặc ngoài miền của chỉ số.

Công thức min–max tham khảo [tài liệu MinMaxScaler của scikit-learn](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.MinMaxScaler.html). Việc chuẩn hóa trên tập ứng viên và đảo chiều cosine là cách áp dụng cho bài toán lựa chọn này.

## Lọc Pareto

### Điều kiện bị trội

Dùng ba điểm `oov_score`, `tfidf_score`, `sbert_score`, với chiều cao hơn biểu thị khác biệt lớn hơn. Ứng viên A trội hơn B nếu đồng thời:

1. Điểm A không thấp hơn B ở cả ba chỉ số.
2. Điểm A cao hơn B ở ít nhất một chỉ số.

Giữ ứng viên không bị bất kỳ ứng viên nào khác trội hơn. Nếu A hơn B ở một chỉ số nhưng kém ở chỉ số khác, hai phương án vẫn có sự đánh đổi; không loại chỉ dựa trên cặp đó. Nếu bằng nhau ở cả ba chỉ số thì giữ cả hai.

### Cách thực hiện

- So sánh tất cả cặp trong toàn bộ tập ứng viên; không so sánh riêng với một ứng viên được ưu tiên.
- Dùng giá trị số đầy đủ, không làm tròn trước khi so sánh và không thêm ngưỡng chênh lệch để coi là bằng nhau. Đây là quan hệ trội về số liệu, không phải kiểm định ý nghĩa thống kê.
- Giữ nguyên các mốc min–max của toàn bộ 18 ứng viên. Lọc Pareto không tính lại chuẩn hóa trên tập được giữ.
- Không dùng JSD, số câu, điểm mô hình hoặc PROMISE trong quan hệ trội này.

### Đầu ra

`6.4_filter_pareto/output/pareto_screening.csv` giữ đủ 18 dòng và các giá trị gốc, điểm chuẩn hóa. Hai cột bổ sung:

| Cột | Ý nghĩa |
|---|---|
| `is_pareto` | `true` nếu không bị ứng viên nào trội hơn; `false` nếu bị trội |
| `dominated_by` | Tất cả ID trội hơn ứng viên ở dòng đó, sắp theo ID tăng dần; trống nếu không có |

Danh sách `dominated_by` có thể chứa cả ứng viên cũng bị trội bởi phương án khác. Mỗi ID trong danh sách đều trực tiếp đáp ứng hai điều kiện so sánh ở trên.

`6.4_filter_pareto/output/pareto_candidates.csv` chỉ chứa các dòng có `is_pareto = true`, giữ ID, ba giá trị gốc và ba điểm chuẩn hóa. Các điểm được giữ nguyên từ toàn bộ tập ứng viên, không chuẩn hóa lại sau khi lọc. Không lặp hai cột kiểm tra Pareto trong bảng rút gọn này.

Pareto giữ những phương án còn có sự đánh đổi giữa ba chỉ số, chưa xác định một bộ chia cuối cùng. Khung lựa chọn đa tiêu chí được trình bày tại [tài liệu MCDM của pymoo](https://pymoo.org/mcdm/index.html).

## Tương quan và độ phân tán trước khi tính trọng số

### Phạm vi và cách tính

Dùng `oov_score`, `tfidf_score`, `sbert_score` của toàn bộ 18 ứng viên, với chuẩn hóa như phần đầu. Không chỉ lấy 6 ứng viên sau Pareto để tính các thống kê này.

- **Pearson:** trừ trung bình của từng cột, lấy tổng tích các độ lệch của hai cột rồi chia cho căn của tích hai tổng bình phương độ lệch. Kết quả nằm trong khoảng −1 đến 1.
- **Độ lệch chuẩn:** lấy căn của trung bình bình phương độ lệch quanh trung bình cột. Dùng mẫu số là số ứng viên (`ddof = 0`), vì đang mô tả toàn bộ tập ứng viên được đưa vào lựa chọn.
- Các biến đã cùng chiều. Pearson dương cho biết hai điểm thường cùng tăng/giảm; âm cho biết chúng thường biến động ngược chiều. Gần 0 không chứng minh độc lập hoặc không có quan hệ phi tuyến.
- Không làm tròn trước khi tính. Nếu một biến không có biến thiên, correlation không xác định và phép tính dừng; không điền 0 thay thế.

Đầu ra trong `6.2_analyze_correlation/output/` gồm `correlation_matrix.csv`, `standard_deviations.csv` giữ đầy đủ độ chính xác số thực và `correlation_summary.md` trình bày hai bảng. Chỉ làm tròn đến sáu chữ số thập phân trong Markdown.

### Căn cứ và phạm vi áp dụng

CRITIC được đề xuất trong Diakoulaki, Mavrotas và Papayannakis (1995), *Determining objective weights in multiple criteria problems: The CRITIC method*, *Computers & Operations Research*, 22(7), 763–770, [DOI](https://doi.org/10.1016/0305-0548(94)00059-H). Phương pháp kết hợp mức biến thiên và quan hệ giữa các tiêu chí để xác định trọng số.

[Tài liệu CRITIC của pymcdm](https://pymcdm.readthedocs.io/en/v1.3.0/modules/objective_weights.html#critic-method) trình bày chuẩn hóa min–max, công thức Pearson và công thức trọng số. Công thức độ lệch chuẩn với mẫu số là số phương án cũng có tại [mục Standard deviation method](https://pymcdm.readthedocs.io/en/v1.3.0/modules/objective_weights.html#standard-deviation-method).

Các kỹ thuật này có cơ sở riêng. Việc chọn OOV, TF-IDF cosine và SBERT cosine; dùng toàn bộ 18 ứng viên làm tập tham chiếu; giữ 6 phương án Pareto để xét lựa chọn là thiết kế áp dụng của nghiên cứu này. Các nguồn trên không xác nhận toàn bộ quy trình đó đã được kiểm chứng cho phân loại yêu cầu phân cấp.

Các ứng viên dùng chung nhiều dự án. Vì vậy, correlation được dùng để mô tả tập lựa chọn, không coi 18 dòng là 18 quan sát độc lập để kiểm định p-value. Độ lệch chuẩn và tương quan chưa cho biết chỉ số nào dự báo mức suy giảm hiệu năng mô hình tốt hơn. Trọng số CRITIC mô tả đặc điểm của các tiêu chí trong tập lựa chọn; cần phân biệt với tầm quan trọng đối với hiệu năng thực tế.

## Tính trọng số CRITIC

Áp dụng công thức CRITIC từ các nguồn trên cho ba điểm đã cùng chiều. Với mỗi chỉ số `j`:

1. Tính tổng mức xung đột: `S_j = Σ_k (1 − r_jk)`, với `r_jk` là tương quan Pearson giữa hai điểm. Tổng lấy trên cả ba chỉ số; phần tử tự tương quan bằng 1 nên đóng góp bằng 0.
2. Tính lượng thông tin: `C_j = σ_j × S_j`, với `σ_j` là độ lệch chuẩn tổng thể của điểm chuẩn hóa.
3. Tính trọng số: `w_j = C_j / Σ_k C_k`.

Toàn bộ phép tính dùng giá trị đầy đủ của 18 ứng viên trước Pareto. Hai bảng CSV từ 6.2 được sao chép vào `6.3_calculate_critic_weights/input/`, không dùng số làm tròn trong `correlation_summary.md`. Không chuẩn hóa lại hoặc tính lại trọng số riêng trên sáu ứng viên Pareto.

`6.3_calculate_critic_weights/output/critic_weights.csv` gồm ba dòng:

| Cột | Nội dung |
|---|---|
| `indicator` | Tên điểm chuẩn hóa tương ứng với OOV, TF-IDF hoặc SBERT |
| `population_std` | `σ_j`, dùng `ddof = 0` |
| `conflict_sum` | `S_j`, tổng `1 − r_jk` |
| `information_content` | `C_j`, tích độ lệch chuẩn và tổng mức xung đột |
| `weight` | `w_j`, không âm; tổng ba trọng số bằng 1 trong sai số số thực |

Chỉ số có biến thiên lớn hơn và ít biến động cùng chiều với các chỉ số khác có thể nhận trọng số cao hơn. Tương quan âm làm tăng thành phần xung đột; điều đó không đồng nghĩa hai chỉ số độc lập hoặc chỉ số đó dự báo hiệu năng tốt hơn. Nếu tổng lượng thông tin bằng 0, phép tính dừng vì không xác định được trọng số theo công thức này.

Bảng trọng số là input cho phép tổng hợp điểm tại 6.5. Trọng số riêng lẻ chưa xác định bộ chia cuối cùng.

## Tổng hợp điểm và đối chiếu trọng số

Trong `6.5_rank_candidates/`, dùng các bản sao của bảng sáu ứng viên Pareto từ 6.4 và bảng trọng số CRITIC từ 6.3. Giữ nguyên chuẩn hóa và trọng số đã tính trên toàn bộ 18 ứng viên.

- Cấu hình chính: `critic_score_i = Σ_j w_j × score_ij`, với `w_j` lấy đầy đủ từ CSV CRITIC.
- Cấu hình đối chiếu: `equal_score_i = (oov_score_i + tfidf_score_i + sbert_score_i) / 3`.
- Xếp điểm giảm dần, không làm tròn trước khi tính hoặc xếp hạng. Điểm bằng nhau được cùng hạng theo quy tắc 1, 1, 3; ID chỉ dùng để sắp thứ tự hiển thị các dòng bằng điểm.

`6.5_rank_candidates/output/candidate_ranking.csv` giữ ba giá trị gốc, ba điểm chuẩn hóa, ba phần đóng góp theo CRITIC, điểm tổng và thứ hạng của cả hai cấu hình. Không tự động chốt ứng viên.

Tổng có trọng số là phép tổng hợp có bù trừ: điểm cao ở một chỉ số có thể bù cho điểm thấp ở chỉ số khác. Mục tiêu là mức khác biệt văn bản tổng hợp cao, không bắt buộc từng chỉ số vượt một ngưỡng tối thiểu. Thứ hạng trùng nhau giữa hai cấu hình chỉ cho thấy tính nhất quán trong hai cấu hình đó; thứ hạng khác nhau cần được đọc cùng các điểm thành phần. Không điều chỉnh quy tắc để ưu tiên một ID sau khi xem kết quả.

Phương pháp tổng có trọng số được trình bày trong [tài liệu pymoo](https://pymoo.org/misc/decomposition.html#weighted-sum). Việc chọn CRITIC làm cấu hình chính và trọng số bằng nhau làm đối chiếu là thiết kế áp dụng của nghiên cứu, không phải bằng chứng rằng bộ chia đứng đầu sẽ gây suy giảm hiệu năng mô hình lớn nhất.
