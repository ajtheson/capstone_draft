# Tiền xử lý requirements cho mô hình

Áp dụng cùng một quy trình cho dataset chính và PROMISE. Các bước chuẩn hóa và lemmatization kế thừa nghiên cứu của Nguyen Van và Ahmed, được triển khai độc lập trong [text_preprocessing.py](text_preprocessing.py); không loại stopwords và không thêm domain tags. Xem [mô tả phương pháp và trích dẫn bài nguồn](requirements_preprocessing_methods_vi.md).

## Input

| File trong `input/` | Nguồn |
|---|---|
| `main.csv` | `02_Project_Disjoint_Design/2_reduce_taxonomy/output/dataset_reduced.csv` |
| `promise.csv` | `03_PROMISE_Preparation/output/promise_reduced.csv` |

Mỗi input gồm `project_id`, `requirement`, `label`. Nhãn đã theo cây rút gọn, văn bản chưa tiền xử lý. Bước này kiểm tra định dạng mã nhãn, phát hiện nhãn trùng hoặc tổ tiên dư thừa và giữ nguyên nhãn đầu vào hợp lệ.

## Chạy

Python 3.11 trở lên. Mở terminal tại folder này:

```powershell
python -m pip install -r requirements.txt
python -B -X utf8 .\preprocess_requirements.py
```

Nếu máy thiếu dữ liệu NLTK, chạy một lần với `--download-nltk` để tải `wordnet`. Các lần sau dùng tài nguyên đã lưu trên máy.

## Quy tắc

Chạy theo thứ tự: chữ thường và lọc ký tự → chuẩn hóa thuật ngữ, cụm từ và viết tắt → chuẩn hóa đơn vị → bỏ các mẫu boilerplate đã liệt kê → lemmatization.

`ENABLE_LEMMATIZE` bật. Giữ nguyên các regex chuẩn hóa của code nguồn. Lemmatization dùng `WordNetLemmatizer` với danh sách ngoại lệ cố định dưới đây. Không sinh `[PERF]`, `[SEC]`, `[USAB]`, `[REL]` hoặc `[MAINT]`. Đếm từ bằng `text.split()`.

### Lý do lựa chọn

- **Không loại stopwords:** việc loại các từ như `no`, `only`, `own`, `in`, `out` có thể làm mất thông tin về giới hạn, quyền truy cập hoặc thao tác. Khi kiểm tra dữ liệu, hai câu chứa `Check in` và `Check out` đã trở thành cùng văn bản sau loại stopwords; câu `Users may manage only their own profile` cũng mất phần giới hạn `only their own`. Giữ các từ này nhằm bảo toàn nội dung requirement.
- **Không thêm domain tags:** các tag như `[SEC]`, `[PERF]` hoặc `[USAB]` bổ sung tín hiệu thủ công gần với nhóm nhãn phân loại, có thể định hướng mô hình và làm bài toán dễ hơn nhờ các quy tắc gợi ý. Việc bỏ tags nhằm hạn chế ảnh hưởng đó và giữ đầu vào không có các tag phân loại bổ sung. Tác động làm tăng điểm số chưa được kiểm chứng bằng thí nghiệm.
- **Giữ lemmatization với ngoại lệ:** thống nhất các dạng như `users → user`, `instructions → instruction`, `fields → field` để giảm khác biệt hình thái không cần thiết cho phân loại. Hàm WordNet đang được gọi với từ loại mặc định là danh từ, không có bước gán từ loại theo ngữ cảnh. Vì vậy, một số từ chức năng có thể bị biến đổi không phù hợp. Các từ này được giữ nguyên theo danh sách `LEMMATIZATION_EXCEPTIONS` trong code:

| Từ được giữ nguyên | Biến đổi cần tránh | Lý do |
|---|---|---|
| `as` | `as → a` | Giữ từ nối hoặc quan hệ so sánh |
| `has` | `has → ha` | Giữ dạng động từ hoặc trợ động từ |
| `was` | `was → wa` | Giữ dạng động từ hoặc trợ động từ |
| `does` | `does → doe` | Giữ dạng động từ hoặc trợ động từ |
| `us` | `us → u` | Giữ đại từ |
| `its` | `its → it` | Giữ quan hệ sở hữu |

Các ngoại lệ được giữ trong câu, không bị loại bỏ. Những token khác tiếp tục được lemmatize như quy tắc đã kế thừa. Cùng một danh sách được áp dụng cho main và PROMISE; không sử dụng nhãn chuẩn hoặc kết quả mô hình để chọn cách xử lý từng câu. Đây là lựa chọn nhằm giảm các biến đổi từ không phù hợp, chưa phải kết luận rằng lemmatization làm tăng điểm phân loại.

Đây là tiền xử lý cho đầu vào mô hình, tách biệt với cách tạo văn bản để đo OOV, TF-IDF và SBERT khi chọn bộ chia. Giữ phân hoạch T1447 đã chọn. Quy tắc tiền xử lý không học vocabulary hoặc thống kê từ PROMISE.

## Output

- `output/main_processed.csv`: dataset chính sau tiền xử lý.
- `output/promise_processed.csv`: PROMISE sau cùng quy trình.

Hai CSV có các cột `req_id`, `project_id`, `requirement_text`, `label`, `valid_labels`, `word_count_before`, `word_count_after`, `processed_text`. `valid_labels` là chuỗi danh sách nhãn mà loader của model đọc được.

Giữ nguyên văn bản gốc, project ID, bộ nhãn và thứ tự của các dòng được giữ. `req_id` được gán theo thứ tự input, từ 1 riêng trong từng dataset; project ID của PROMISE thuộc tập nguồn riêng. Nếu đầu ra văn bản rỗng, chương trình dừng để kiểm tra trước khi xuất dữ liệu.

## Loại trùng trong PROMISE dùng để test ngoài

Quyết định và lý do cho từng cặp nằm trong [promise_duplicate_decisions.json](promise_duplicate_decisions.json). Giữ ID đầu: **498, 702, 753**; loại **503, 785, 810**. Mỗi cặp có cùng nhãn và cùng văn bản sau tiền xử lý; câu gốc chỉ khác khoảng trắng hoặc dấu chấm cuối câu.

Việc loại ba câu nhằm tránh cùng một nội dung yêu cầu được tính lặp trong tập đánh giá ngoài, làm tăng trọng số của nội dung đó trong kết quả. Áp dụng thống nhất cho cả các bản trùng cùng project và khác project. PROMISE còn **966 requirement thuộc 46 project**; không đánh lại ID để giữ khả năng truy vết với input. Project 39 chỉ có câu ID 810 nên không còn xuất hiện sau khi loại câu này; nội dung và nhãn tương ứng được giữ tại ID 753 của project 33.

Code chỉ thực hiện các quyết định đã ghi, đồng thời kiểm tra hai câu vẫn trùng văn bản sau xử lý và cùng bộ nhãn. Không tự loại các cặp khác. Input PROMISE giữ nguyên 969 câu; dataset main giữ nguyên 8.752 câu.

Dataset chính được dùng để chuẩn bị ba bộ chia Random, Word-length và Project-disjoint. PROMISE giữ riêng làm tập đánh giá ngoài dùng chung.
