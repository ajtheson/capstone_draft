# Đo khác biệt giữa train và test

Đo ba chỉ số văn bản cho 18 bộ chia và từng dự án test. JSD nhãn được tính bổ sung cho toàn nhóm test, riêng theo L1, L2, L3.

## Chạy

Python 3.11 trở lên. Mở terminal tại folder này, trong môi trường Python có các thư viện sau:

```powershell
python -m pip install -r requirements.txt
python -B -X utf8 .\measure_split_distances.py --check-inputs
python -B -X utf8 .\measure_split_distances.py
```

Mặc định nạp model từ cache trên máy. Trên máy chưa có model, cho phép tải trong lần chạy đầu:

```powershell
python -B -X utf8 .\measure_split_distances.py --allow-model-download
```

Chạy thử một ứng viên vào folder riêng:

```powershell
python -B -X utf8 .\measure_split_distances.py --max-candidates 1 --output .\output_trial
```

Có thể dùng `--skip-sbert --output .\output_lexical` để kiểm tra OOV, TF-IDF và JSD mà không nạp model. Khi đó các cột SBERT và số câu bị cắt để trống. Chạy thử và chạy bỏ SBERT phải dùng output riêng; không ghi đè kết quả đầy đủ. `--check-inputs` không tải model và không ghi file.

## Input và output

- `input/dataset_reduced.csv`: dataset ba cột.
- `input/taxonomy_reduced.json`: cây, hỗ trợ nhãn và các nhóm test đã kiểm tra.
- `input/split_candidates.csv`: các bộ train–validation–test đã xác định.
- `config.json`: tên model, giới hạn token, batch size và thiết bị SBERT.
- `output/split_metrics.csv`: 18 dòng, chỉ số toàn nhóm test, danh sách dự án và số câu của ba tập.
- `output/split_metrics_by_project.csv`: 71 dòng, ba chỉ số văn bản của từng dự án test với train của ứng viên tương ứng.

Chạy đầy đủ ghi đè hai CSV đầu ra. Dataset, nhãn và cách chia được giữ nguyên.

## Tiền xử lý

- **OOV và TF-IDF:** chuẩn hóa Unicode NFKC, khoảng trắng, chuyển chữ thường; tách token bằng `(?u)\b\w\w+\b`, chỉ giữ token có ít nhất hai ký tự. Lọc đúng tám từ `the, a, an, when, if, then, while, shall`; không xóa toàn bộ mệnh đề điều kiện, không stemming hoặc lemmatization.
- **SBERT:** chuẩn hóa Unicode NFKC và khoảng trắng; giữ câu đầy đủ, chữ hoa/thường, dấu câu và các từ điều kiện. Dùng `sentence-transformers/all-mpnet-base-v2` cố định, không fine-tune, L2-normalize từng embedding. Giới hạn 384 token, tính cả token đặc biệt; cắt bên phải và đếm số câu bị cắt. Mặc định chạy CPU.

Đây là cấu hình cho phép đo khác biệt dữ liệu.

## Cách tính và đọc các cột

| Cột | Cách tính | Cách đọc |
|---|---|---|
| `oov_rate` | Lượt token target chưa xuất hiện trong vocabulary train / tổng lượt token target | Cao hơn: nhiều từ mới hơn |
| `oov_unseen_tokens`, `oov_target_tokens` | Tử số và mẫu số của OOV | Đếm theo lượt xuất hiện, không phải số từ duy nhất |
| `tfidf_cosine` | Fit vocabulary và IDF trên train; tạo vector từng requirement, lấy trung bình mỗi tập rồi tính cosine | Thấp hơn: centroid ít giống nhau về từ vựng; khoảng 0–1 |
| `sbert_cosine` | Lấy trung bình các embedding đã chuẩn hóa trong từng tập rồi tính cosine | Thấp hơn: centroid ít giống nhau trong không gian embedding; khoảng −1–1 |
| `label_jsd_L1`, `label_jsd_L2`, `label_jsd_L3` | JSD tỷ lệ ghi nhận từng mã, trung bình riêng theo tầng | Cao hơn: lệch phân bố nhãn nhiều hơn; khoảng 0–1 |
| `*_sbert_truncated_requirements` | Số requirement vượt giới hạn token SBERT | Không phải số token bị loại |

Trong bảng chính, target là toàn nhóm test. Trong bảng phụ, target là một dự án test. Một dự án có thể xuất hiện ở nhiều ứng viên với train khác nhau, nên các dòng đó là các phép so sánh khác nhau.

**TF-IDF:** TF = `1 + ln(count)` khi count > 0; IDF = `ln((1 + N_train)/(1 + df_train)) + 1`; L2-normalize từng vector requirement. Vocabulary gồm toàn bộ token train đã lọc. Token test ngoài vocabulary không có chiều TF-IDF, nhưng vẫn được OOV ghi nhận. Tất cả dự án test của cùng ứng viên dùng chung vocabulary, IDF và centroid train; không fit lại theo từng dự án test.

**SBERT:** mỗi requirement được dùng để đo chỉ mã hóa một lần trong một lần chạy; giữ centroid và số câu theo dự án trong bộ nhớ để tái sử dụng. Gộp centroid dự án theo trọng số số requirement, tương đương trung bình tất cả requirement trong tập. Cache model trên ổ đĩa không phải cache embedding dataset; lệnh mới sẽ mã hóa lại.

**JSD:** mỗi requirement hỗ trợ mã được gán và tổ tiên, tối đa một lần cho mỗi mã. Với tỷ lệ ghi nhận `p` ở train và `q` ở test, tính JSD giữa `[p, 1-p]` và `[q, 1-q]`, trọng số 0,5–0,5, log cơ số 2. Không lấy căn, không smoothing. Các mã cùng trọng số trong mỗi tầng; không chuẩn hóa tỷ lệ các nhãn để tổng bằng 1. Không ghi nhận nhãn con chưa biết không đồng nghĩa xác nhận nhãn đó là âm; JSD mô tả tỷ lệ annotation được ghi nhận.

Điểm toàn nhóm được tính từ dữ liệu gộp; không trung bình các cosine dự án. Centroid có thể che khác biệt giữa các nhóm câu, nên dùng bảng dự án để đọc bổ sung. Ba chỉ số văn bản phục vụ khảo sát độ khác biệt, JSD phục vụ giải thích; không cộng trực tiếp các chỉ số thành một điểm hoặc xem chúng là hiệu năng mô hình. Không có xếp hạng hoặc lựa chọn bộ chia tự động.

Nếu không có token để tính OOV hoặc centroid bằng 0, phép đo dừng và báo lỗi thay vì ghi 0. Cột SBERT trống chỉ xuất hiện khi chủ động chạy `--skip-sbert`.

## Cơ sở tham khảo

- OOV theo lượt token tham khảo UNKWORDS trong [McClosky và cộng sự (2010)](https://aclanthology.org/N10-1004/); ở đây vocabulary tham chiếu là train và target là test.
- TF-IDF: [công thức và chuẩn hóa trong scikit-learn](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting). [Wang và cộng sự (2022)](https://aclanthology.org/2022.icnlsp-1.4/) dùng TF-IDF cosine giữa corpus; ở đây chọn trung bình vector requirement, không gộp corpus thành một document như bài đó.
- SBERT: [Reimers và Gurevych (2019)](https://aclanthology.org/D19-1410/); cách so sánh centroid miền tham khảo [Ding và cộng sự (2025)](https://aclanthology.org/2025.acl-long.487/). Encoder ở đây khác encoder trong bài của Ding và cộng sự.
- JSD: [Lin (1991)](https://www.cise.ufl.edu/~anand/sp06/jensen-shannon.pdf). Biểu diễn ghi nhận nhãn và tổng hợp theo tầng là quy ước của nghiên cứu. Hàm [SciPy `jensenshannon`](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.jensenshannon.html) trả về căn của JSD; muốn đối chiếu cần bình phương kết quả với `base=2`.
