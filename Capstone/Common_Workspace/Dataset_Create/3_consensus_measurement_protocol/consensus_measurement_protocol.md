# BỘ QUY TẮC ĐO ĐỒNG THUẬN TRƯỚC PHÂN XỬ (INTER-ANNOTATOR AGREEMENT PROTOCOL)

Tài liệu này quy định chi tiết các nguyên tắc, định nghĩa toán học và quy ước so sánh phục vụ việc đo lường mức độ đồng thuận giữa hai người gán nhãn độc lập (Inter-Annotator Agreement - IAA) trước khi bước vào giai đoạn thảo luận và phân xử bất đồng.

---

## 1. Giữ hai người gán nhãn ở vị trí ngang nhau

- **Nguyên tắc đối xứng:** Không xem nhãn của người thứ nhất hoặc người thứ hai là đáp án đúng (Ground Truth). Cả hai đều là đối tượng đo lường bình đẳng; mục tiêu duy nhất là đo mức độ thống nhất độc lập giữa hai người.
- **Dựa trên tập mã chuẩn hóa:** Phép so sánh được thực hiện trên tập mã đã được làm sạch và chuẩn hóa ở Bước 2. Các sai khác về hình thức biểu diễn (thứ tự mã trong ô, khoảng trắng thừa, mã trùng lặp vô tình) không được coi là bất đồng.
- **Bằng chứng (Evidence):** Cột bằng chứng phục vụ mục đích rà soát định tính và đối chiếu ngữ cảnh ở các bước sau, không bắt buộc phải giống hệt từng ký tự giữa hai người khi tính toán chỉ số định lượng.

---

## 2. Đo riêng việc đánh 0 hay khác 0

- Phép đo này được thực hiện trên toàn bộ các record đã qua chuẩn hóa, không loại trước các trường hợp `0`.
- Chia kết quả gán nhãn của hai người thành 4 trường hợp trong ma trận $2 \times 2$:

| Người 1 | Người 2 | Ghi nhận bản chất | Phân loại |
| :---: | :---: | :--- | :---: |
| **0** | **0** | Đồng thuận đánh 0 | Đồng thuận |
| **Khác 0** | **Khác 0** | Đồng thuận giữ lại để phân loại yêu cầu | Đồng thuận |
| **0** | **Khác 0** | Bất đồng về trạng thái gán `0`/khác `0` | Bất đồng |
| **Khác 0** | **0** | Bất đồng về trạng thái gán `0`/khác `0` | Bất đồng |

- **Tỷ lệ đồng thuận 0/khác 0:** Bằng tổng số record thuộc hai trường hợp đầu chia cho tổng số record đã đo.
- **Lưu ý diễn giải:** Do guideline gán nhãn hiện tại dùng mã `0` cho cả hai trường hợp: *"Không phải yêu cầu"* và *"Yêu cầu quá mơ hồ"*, nên chỉ gọi đây là *Tỷ lệ đồng thuận 0/khác 0*, không tự diễn giải thành khả năng nhận diện yêu cầu đúng/sai.
- **Tập đo phân cấp:** Chỉ các record mà **cả hai người đều đánh khác `0`** được đưa vào các chỉ số L1, L2 và L3. Các record `(0, 0)` không có nhãn phân cấp để so sánh; các record `0`/khác `0` là bất đồng về trạng thái giữ lại và được đưa vào danh sách phân xử. Vì vậy, cả hai loại này đều không thuộc tập đo phân cấp.

---

## 3. Suy ra nhãn từng tầng theo cùng một taxonomy

- Toàn bộ việc suy diễn nhãn phân cấp dựa trên cấu trúc cố định của Guideline hiện tại:
  - **Tầng 1 (L1):** 2 nhãn gốc gồm `1` (Functional Requirements - FR) và `2` (Non-Functional Requirements - NFR).
  - **Tầng 2 (L2):** 13 nhóm yêu cầu cụ thể (6 nhóm FR: `1.1` – `1.6`; 7 nhóm NFR: `2.1` – `2.7`).
  - **Tầng 3 (L3):** 48 nhãn lá chi tiết (20 nhãn lá FR; 28 nhãn lá NFR).

*Ví dụ minh họa:*
- Nhãn gốc được gán: `1.2.2, 1.4.1, 2.1.1`
  - **L1:** `1, 2`
  - **L2:** `1.2, 1.4, 2.1`
  - **L3:** `1.2.2, 1.4.1, 2.1.1`
- **Tính đa nhãn ở L1:** FR và NFR không loại trừ lẫn nhau (Non-mutually exclusive). Một câu hoàn toàn có thể mang đồng thời cả nhãn `1` và `2`.

---

## 4. Xác định record đủ điều kiện so sánh tại từng tầng (Conservative Eligibility)

- **Quy tắc bảo thủ:** Chỉ so sánh trọn vẹn tập nhãn ở tầng $k$ khi **cả hai người đều đã gán nhãn đến ít nhất tầng $k$ cho TẤT CẢ các khía cạnh** được ghi nhận trong câu.
- Trong file chuẩn hóa, điều kiện này được kiểm tra qua cờ `unspecified`: `L2:` cho biết người gán nhãn dừng ở Tầng 1, còn `L3:` cho biết người gán nhãn dừng ở Tầng 2. Do đó, sau khi đã giữ lại các record khác `0`: L1 luôn đủ điều kiện; L2 yêu cầu không còn cờ `L2:` ở cả hai người; L3 yêu cầu không còn cờ `L2:` hoặc `L3:` ở cả hai người.
- Ở một tầng đủ điều kiện, mã không xuất hiện trong tập nhãn được xem là không được chọn tại tầng đó. Quy ước này chỉ áp dụng sau khi đã xác nhận record đủ điều kiện; trạng thái *"chưa xác định"* ở một nhánh chưa đi sâu không được chuyển thành phủ định.

*Bảng quy tắc kiểm tra điều kiện:*

| Người 1 | Người 2 | Tầng 1 (L1) | Tầng 2 (L2) | Tầng 3 (L3) | Giải thích |
| :--- | :--- | :---: | :---: | :---: | :--- |
| `1.2` | `1.2.2` | Khớp | Khớp | **Chưa đủ thông tin** | Người 1 dừng lại ở L2, chưa rõ L3. |
| `1` | `1.4.1` | Khớp | **Chưa đủ thông tin** | **Chưa đủ thông tin** | Người 1 dừng lại ở L1. |
| `1.2.2` | `1.4.1` | Khớp | Không khớp | Không khớp | Cả hai cùng đi sâu đến L3 $\rightarrow$ Đủ thông tin so sánh ở cả 3 tầng. |
| `1.2.2, 2.5` | `1.2.2, 2.5.1` | Khớp | Khớp | **Chưa đủ thông tin** | Khía cạnh NFR của Người 1 dừng ở L2 $\rightarrow$ Chưa đủ thông tin toàn diện ở L3. |

- **Nguyên tắc toán học:**
  - Không biến trạng thái *"chưa xác định"* thành tập rỗng hoặc quyết định phủ định (Negative class).
  - Không bắt buộc hai người phải đồng thuận ở tầng trên mới được so sánh tầng dưới; chỉ cần **đủ thông tin** ở tầng đó là được đưa vào tập so sánh.

---

## 5. Tính Exact-set agreement và Jaccard riêng cho từng tầng

Với mỗi tầng (L1, L2, L3), các chỉ số được tính toán trên đúng tập record đủ điều kiện của tầng đó:

1. **Exact-set Agreement (Tỷ lệ khớp chính xác tập hợp):**
   Tỷ lệ phần trăm các record mà tập nhãn của Người 1 và tập nhãn của Người 2 trùng khớp nhau hoàn toàn:
   $$\text{Exact Match} = \frac{1}{N} \sum_{i=1}^{N} \mathbb{I}(A_i = B_i)$$

2. **Jaccard Similarity trung bình theo record (Mean Jaccard):**
   Với hai tập nhãn $A_i$ và $B_i$ của record thứ $i$:
   $$J_i = \frac{|A_i \cap B_i|}{|A_i \cup B_i|}$$
   Sau đó lấy trung bình trên toàn bộ $N$ record đủ điều kiện:
   $$\text{Mean Jaccard} = \frac{1}{N} \sum_{i=1}^{N} J_i$$
   *(Ví dụ: Tập $\{1.2, 1.4\}$ và $\{1.2\}$ có Exact Match = 0 nhưng Jaccard = 0.5, phản ánh đúng mức độ chồng lấn từng phần).*

- **Nguyên tắc độc lập:** Không gộp nhãn của các tầng vào một tập duy nhất để thay thế cho các kết quả riêng biệt của L1, L2, L3.

---

## 6. Tính Cohen’s Kappa riêng cho từng nhãn (Binary One-vs-Rest)

Trên tập record đủ điều kiện của một tầng, với mỗi mã nhãn cụ thể trong taxonomy:
- Gán giá trị `1` nếu record có chứa nhãn đó.
- Gán giá trị `0` nếu record không chứa nhãn đó.
*(Lưu ý: Giá trị nhị phân 0 ở đây thể hiện không có nhãn, hoàn toàn khác với mã đặc biệt 0 trong file dữ liệu).*

- **Tính toán:** Tính Cohen's Kappa ($\kappa$) từ hai chuỗi quyết định nhị phân độc lập của hai người; tuyệt đối không xem toàn bộ chuỗi đa nhãn như một lớp đơn lẻ.
- **Xử lý bất định (Prevalence Paradox & Zero-variance):**
  - Nếu Kappa không xác định được (do mẫu số bằng 0 hoặc cả hai cùng chọn/không chọn 100%), ghi rõ `NA` kèm lý do cụ thể, không tự ý thay thế bằng `0` hoặc `1`.
  - Bắt buộc luôn báo cáo số lượng mẫu dương của từng người để phát hiện các nhãn hiếm gặp.

---

## 7. Xác định nhãn và record cần thảo luận

1. **Ở cấp độ từng mã nhãn (Label-level):**
   Lập bảng thống kê 4 ô cho từng nhãn:
   - $a$: Cả hai người cùng chọn.
   - $b$: Chỉ Người 1 chọn (Người 2 không chọn).
   - $c$: Chỉ Người 2 chọn (Người 1 không chọn).
   - $d$: Cả hai người cùng không chọn.
   - **Xếp hạng:** Xếp hạng các nhãn theo số lượng bất đồng $(b + c)$ và tỷ lệ bất đồng trên số lần xuất hiện. Cần báo cáo rõ hai mẫu số:
     - tỷ lệ trên toàn bộ cohort đủ điều kiện ở tầng đó: $(b+c)/N_k$;
     - tỷ lệ trên số record có ít nhất một người chọn nhãn: $(b+c)/(a+b+c)$.
     Nếu $a+b+c=0$, tỷ lệ thứ hai được ghi là `NA`, không ghi `0`.
   - Các tỷ lệ này mô tả mức bất đồng của một mã nhãn trong cohort, không phải xác suất nhãn đó đúng hay sai và không phải ma trận cặp nhãn bị nhầm lẫn.

2. **Ở cấp độ từng câu yêu cầu (Record-level):**
   Phân loại các trường hợp bất đồng thành các nhóm nguyên nhân:
   - **Nhóm 1:** Bất đồng 0 vs khác 0.
   - **Nhóm 2:** Bất đồng nhánh gốc (FR vs NFR).
   - **Nhóm 3:** Cùng nhánh nhưng bất đồng nhóm (L2) hoặc nhãn lá (L3).
   - **Nhóm 4:** Bất đồng về số lượng khía cạnh (người gán thêm/thiếu nhãn).
   - **Nhóm 5:** Khác mức độ chi tiết (dừng ở cha vs xuống lá, chưa đủ thông tin so sánh sâu hơn).
   - Một record có thể đồng thời thuộc nhiều nhóm mô tả trên. Trước phân xử, các nhóm này chỉ ghi nhận dạng khác biệt quan sát được; không dùng chúng để kết luận người nào đúng hoặc nguyên nhân cuối cùng.

---

## 8. Công bố mẫu số và độ phủ của mọi kết quả

- **Tính minh bạch:** Mỗi chỉ số công bố bắt buộc phải đi kèm cỡ mẫu thực tế ($N$), số record `(0,0)`, số record `0`/khác `0`, số record chưa đủ thông tin ở tầng đang xét và quy tắc mẫu số của tỷ lệ. Các con số của L1, L2 và L3 đều được hiểu là kết quả có điều kiện trên cohort đủ điều kiện tương ứng, không phải kết quả trên toàn bộ corpus.
- **Đối chứng nhất quán (Intersection Cohort):**
  - Do tập record đủ điều kiện có thể khác nhau giữa L1, L2 và L3, nên ngoài việc báo cáo theo tập đủ điều kiện riêng của từng tầng, **bắt buộc phải tính thêm một bảng đối chứng trên cùng tập record đủ điều kiện ở cả ba tầng** ($N_{\text{intersection}}$).
  - Bảng đối chứng này giúp so sánh trực tiếp mức độ sụt giảm đồng thuận từ Tầng 1 $\rightarrow$ Tầng 2 $\rightarrow$ Tầng 3 mà không bị thay đổi cohort. Kết quả vẫn có điều kiện trên tập giao thoa này và không tự động đại diện cho mọi record trong corpus.
