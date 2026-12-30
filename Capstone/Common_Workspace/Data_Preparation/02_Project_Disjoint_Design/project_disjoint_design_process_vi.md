# Quá trình thiết kế bộ chia dữ liệu theo dự án

> Bản thảo tiếng Việt. Số liệu được đối chiếu với dữ liệu và kết quả tính toán đã lưu của nghiên cứu; các giá trị trong bảng được làm tròn để trình bày.

## 1. Tổng hợp dữ liệu và xác định cách đếm hỗ trợ nhãn

Quá trình thiết kế bộ chia bắt đầu với 8.752 yêu cầu thuộc 20 dự án. Mỗi bản ghi gồm mã dự án, nội dung yêu cầu và tập nhãn đã gán. Dữ liệu đầu vào của giai đoạn này không còn nhãn `0`; tuy nhiên, một yêu cầu vẫn có thể chỉ được gán đến cấp cha trong cây phân loại. Taxonomy ban đầu có 63 mã, gồm 2 mã ở cấp L1, 13 mã ở cấp L2 và 48 mã ở cấp L3. Khi tính cả các nhãn tổ tiên được suy ra từ nhãn con, 56 mã có mẫu hỗ trợ và 7 mã không có mẫu hỗ trợ. Các thống kê này được tổng hợp từ dữ liệu đầu vào và kết quả khảo sát, ký hiệu E1 trong phần nguồn số liệu thực nghiệm.

Hỗ trợ của một mã được tính theo số yêu cầu mang mã đó trực tiếp hoặc mang một nhãn hậu duệ của mã đó. Nếu một yêu cầu chứa nhiều nhãn cùng suy ra một tổ tiên, yêu cầu ấy chỉ đóng góp một lần cho tổ tiên. Ngược lại, nhãn cha không được dùng để suy thêm nhãn con. Chẳng hạn, một yêu cầu chỉ mang nhãn `2.6` được tính cho `2.6` và `2`, nhưng không được tự động tính cho các mã L3 bên dưới `2.6`. Quy tắc này giữ nguyên mức chi tiết thực sự có trong chú giải, thay vì bổ sung các nhãn chưa được xác nhận.

Gọi \(Y_r\) là tập nhãn được ghi cho yêu cầu \(r\), và \(A(Y_r)\) là hợp của các nhãn đó với toàn bộ tổ tiên của chúng. Với tập dự án \(P\), hỗ trợ của mã \(\ell\) được tính bằng:

$$
s_{P,\ell}=\sum_{r:\,\operatorname{project}(r)\in P}
\mathbf{1}\{\ell\in A(Y_r)\}.
$$

Từ phép đếm này, dữ liệu được tổng hợp thành số yêu cầu của từng dự án và ma trận hỗ trợ dự án–nhãn. Ma trận cho biết mỗi dự án đóng góp bao nhiêu yêu cầu cho từng mã; đây là đầu vào để kiểm tra việc phân bổ nguyên dự án vào các tập dữ liệu.

## 2. Duyệt các tổ hợp dự án test

Ba tập train, validation và test được thiết kế sao cho mỗi dự án chỉ xuất hiện trong một tập. Nếu \(P_{tr}\), \(P_{va}\) và \(P_{te}\) lần lượt là tập dự án của ba phần, các điều kiện được áp dụng là:

$$
P_{tr}\cap P_{va}=P_{tr}\cap P_{te}=P_{va}\cap P_{te}=\varnothing,
\qquad
P_{tr}\cup P_{va}\cup P_{te}=P_{all}.
$$

Trong thiết kế này, test gồm 3 hoặc 4 dự án và chiếm từ 15% đến 20% tổng số yêu cầu. Với 8.752 yêu cầu, khoảng số lượng hợp lệ là:

$$
\left\lceil0{,}15\times8\,752\right\rceil
\leq N_{te}\leq
\left\lfloor0{,}20\times8\,752\right\rfloor,
\quad\text{tức là}\quad 1\,313\leq N_{te}\leq1\,750.
$$

Toàn bộ tổ hợp 3 dự án và 4 dự án được duyệt, sau đó lọc theo số yêu cầu thực tế của nhóm. Không lấy mẫu ngẫu nhiên các tổ hợp. Kết quả duyệt được trình bày trong Bảng 1.

**Bảng 1. Số tổ hợp dự án test trước và sau khi lọc theo quy mô.**

| Số dự án test | Số tổ hợp được duyệt | Số tổ hợp đạt quy mô |
|---|---:|---:|
| 3 | 1.140 | 403 |
| 4 | 4.845 | 1.906 |
| Tổng | 5.985 | 2.309 |

*Nguồn: kết quả khảo sát tổ hợp dự án, E1.*

Mỗi tổ hợp đạt quy mô được gán một mã nhận diện theo thứ tự duyệt. Mã nhận diện được giữ qua các bước sau để đối chiếu cùng một tổ hợp; giá trị số trong mã không biểu thị thứ hạng hoặc chất lượng bộ chia.

Với mỗi mã còn được giữ trong taxonomy thực nghiệm, mức hỗ trợ tối thiểu được đặt là 3 yêu cầu trong train, 1 yêu cầu trong validation và 1 yêu cầu trong test:

$$
s_{P_{tr},\ell}\geq3,\qquad
s_{P_{va},\ell}\geq1,\qquad
s_{P_{te},\ell}\geq1.
$$

Quy mô test và ngưỡng hỗ trợ 3–1–1 là các quy tắc vận hành của nghiên cứu. Ngưỡng này kiểm tra sự hiện diện tối thiểu của nhãn trong ba tập, chưa chứng minh rằng số mẫu đủ để ước lượng hiệu năng ổn định cho từng nhãn.

Việc kiểm tra từng tổ hợp được tách thành ba loại trở ngại. Thứ nhất, test có thể không chứa đủ mẫu của một mã. Thứ hai, phần còn lại có thể không đủ tổng cộng 4 mẫu để đáp ứng đồng thời train và validation. Thứ ba, tổng mẫu còn lại có thể đủ nhưng bị tập trung theo dự án, khiến việc chia nguyên dự án không đạt mức 3–1. Kiểm tra trường hợp thứ ba được thực hiện bằng tổng tập con trên số mẫu của từng dự án. Nếu tổng hỗ trợ còn lại của mã là \(S_\ell\), cần tồn tại một tập dự án validation có hỗ trợ nằm trong khoảng \([1,S_\ell-3]\).

Ví dụ, nếu phần còn lại có hai dự án, mỗi dự án chứa 2 mẫu của một mã, thì tổng hỗ trợ bằng 4 nhưng không thể chia nguyên dự án để train có ít nhất 3 mẫu và validation có ít nhất 1 mẫu. Ngoài ra, việc từng mã riêng lẻ có một cách phân bổ hợp lệ vẫn chưa bảo đảm tồn tại cùng một cách phân bổ thỏa mãn tất cả các mã. Vì vậy, kết quả kiểm tra riêng từng mã được dùng để sàng lọc trước khi kiểm tra đồng thời.

## 3. Điều chỉnh độ chi tiết của taxonomy và kiểm tra khả thi đồng thời

### 3.1. Xử lý các mã không có mẫu và các nhánh thiếu hỗ trợ

Bảy mã không có mẫu trong dữ liệu được loại khỏi phạm vi taxonomy thực nghiệm: `1.5.2`, `1.6.4`, `2.2.1`, `2.5.3`, `2.6.2`, `2.7.2` và `2.7.3`. Phép loại này thu hẹp tập mã được huấn luyện và đánh giá trong thí nghiệm; nó không loại bỏ yêu cầu nào khỏi dữ liệu và không phủ nhận sự tồn tại của các loại yêu cầu đó trong taxonomy đầy đủ.

Các mã có mẫu nhưng không đủ hỗ trợ để xuất hiện ở ba tập được nâng lên tổ tiên. Bảng 2 ghi nhận số yêu cầu và phân bố theo dự án của các trường hợp này.

**Bảng 2. Các phép nâng nhãn do thiếu hỗ trợ ở mức toàn bộ dữ liệu.**

| Mã nguồn | Loại yêu cầu | Số yêu cầu hỗ trợ | Phân bố theo dự án | Mã sau điều chỉnh |
|---|---|---:|---|---|
| `1.6.3` | Packaging & transportation | 3 | Dự án 9: 1; dự án 11: 2 | `1.6` |
| `2.2`, `2.2.2` | Compatibility / Interoperability | 2 | Dự án 14: 1; dự án 15: 1 | `2` |
| `2.3.6` | Accessibility | 2 | Dự án 10: 1; dự án 11: 1 | `2.3` |
| `2.6.5` | Testability | 2 | Dự án 2: 1; dự án 9: 1 | `2.6` |

*Nguồn: thống kê hỗ trợ nhãn và đối chiếu taxonomy, E1–E2.*

Hai mã `2.2` và `2.2.2` trong Bảng 2 cùng được hỗ trợ bởi hai yêu cầu, nên không cộng thành bốn yêu cầu. Chỉ nâng `2.2.2` lên `2.2` vẫn giữ nguyên trở ngại thiếu mẫu; vì vậy, cả nhánh có mẫu được biểu diễn ở cấp NFR, mã `2`. Sau các phép nâng chung này, 9 yêu cầu thay đổi tập nhãn so với dữ liệu nguồn.

### 3.2. Kiểm tra xung đột giữa các nhãn hiếm

Sau khi xử lý các nhánh trong Bảng 2, hai nhãn còn tạo ra yêu cầu phân bổ dự án không tương thích là Resource utilization (`2.1.2`) và Modifiability (`2.6.4`). Phân bố của chúng được trình bày trong Bảng 3.

**Bảng 3. Phân bố của hai nhãn tạo ra xung đột khi chia nguyên dự án.**

| Nhãn | Tổng yêu cầu | Phân bố theo dự án | Điều kiện phân bổ phát sinh từ ngưỡng 3–1–1 |
|---|---:|---|---|
| Resource utilization (`2.1.2`) | 6 | Dự án 5: 1; dự án 15: 3; dự án 16: 2 | Dự án 15 phải ở train; dự án 16 phải ở validation hoặc test |
| Modifiability (`2.6.4`) | 7 | Dự án 4: 1; dự án 6: 1; dự án 9: 1; dự án 16: 4 | Dự án 16 phải ở train |

*Nguồn: phân bố hỗ trợ nhãn theo dự án, E2.*

Với Resource utilization, ba dự án có mẫu phải được phân cho ba tập để tập nào cũng có hỗ trợ; chỉ dự án 15 cung cấp đủ 3 mẫu cho train. Với Modifiability, nếu dự án 16 nằm ngoài train thì để đạt 3 mẫu trong train phải đưa cả ba dự án 4, 6 và 9 vào train, khiến một trong hai tập còn lại không có mẫu. Do đó, không thể đồng thời giữ nguyên hai mã L3 này với bộ ràng buộc đã đặt ra.

Ba phương án được khảo sát: chỉ áp dụng các phép nâng chung; bổ sung phép nâng Resource utilization lên Performance efficiency (`2.1`); hoặc bổ sung phép nâng Modifiability lên Maintainability (`2.6`). Mỗi phương án được áp dụng cho toàn bộ dữ liệu trước khi kiểm tra lại 2.309 tổ hợp test.

### 3.3. Tìm một phân hoạch đáp ứng toàn bộ nhãn

Với một tổ hợp test cố định, mỗi dự án còn lại được gán nguyên vẹn vào train hoặc validation. Việc tìm kiếm sử dụng duyệt nhị phân có cắt nhánh: tại mỗi trạng thái, số mẫu đã phân bổ và số mẫu tối đa còn có thể phân bổ được dùng để loại các nhánh chắc chắn vi phạm hỗ trợ. Những ràng buộc tổ tiên đã được bảo đảm bởi ràng buộc hậu duệ có thể được lược khỏi phần tìm kiếm, nhưng nghiệm thu được vẫn được kiểm tra lại trên toàn bộ mã giữ lại.

Ở bước khảo sát khả thi, quá trình dừng khi tìm được một phân hoạch thỏa mãn tất cả các mã. Phân hoạch này là bằng chứng tồn tại nghiệm, chưa phải kết quả tối ưu tỷ lệ train–validation. Nếu duyệt hết không gian còn lại mà không tìm được nghiệm, tổ hợp được ghi nhận vô nghiệm. Giới hạn tìm kiếm được đặt là 200.000 trạng thái; nếu chạm giới hạn trước khi có kết luận, trạng thái phải được ghi là chưa xác định. Kết quả khảo sát không có trường hợp chưa xác định.

**Bảng 4. Kết quả khảo sát ba phương án trước khi gộp các nhánh một cha–một con.**

| Phương án | L1/L2/L3 | Yêu cầu đổi nhãn | Qua kiểm tra riêng từng mã | Khả thi đồng thời | Vô nghiệm sau kiểm tra riêng | Test khả thi gồm 3/4 dự án |
|---|---|---:|---:|---:|---:|---|
| Chỉ nâng các nhãn thiếu hỗ trợ | 2/12/37 | 9 | 3 | 0 | 3 | 0/0 |
| Nâng thêm Resource utilization | 2/12/36 | 15 | 23 | 18 | 5 | 1/17 |
| Nâng thêm Modifiability | 2/12/36 | 16 | 13 | 7 | 6 | 5/2 |

*Nguồn: kết quả khảo sát và kiểm tra khả thi đồng thời, E2. Mỗi phương án đều xét cùng 2.309 tổ hợp đạt quy mô. Số nhóm khả thi là số tập dự án test khác nhau, không phải số cách chia train–validation.*

Kết quả 3 tổ hợp vượt kiểm tra riêng nhưng không có tổ hợp nào khả thi đồng thời trong phương án thứ nhất cho thấy cần kiểm tra các ràng buộc nhãn trên cùng một phân hoạch. Việc kiểm tra riêng từng mã chưa đủ để xác nhận tính hợp lệ của bộ chia.

Phương án được áp dụng là nâng Resource utilization lên Performance efficiency và giữ Modifiability ở L3. Khi nâng Resource utilization, nhánh Performance efficiency vẫn còn Time behavior với 79 yêu cầu và Capacity với 31 yêu cầu; số dự án có chú giải L3 trong nhánh vẫn là 18. Trong khi đó, nếu nâng Modifiability, số yêu cầu còn ít nhất một nhãn L3 thuộc Maintainability giảm từ 23 xuống 17, và số dự án có chú giải L3 trong nhánh giảm từ 8 xuống 7. Đây là so sánh độ chi tiết còn giữ được trong dữ liệu hiện có; nó không gán mức quan trọng phổ quát cho hai loại yêu cầu. Phương án đã áp dụng tạo ra 18 nhóm test khả thi đồng thời.

### 3.4. Gộp các nhánh có một nhãn con được quan sát

Sau khi loại các mã không có mẫu, hai nhánh `1.5` và `2.7` chỉ còn một mã con được quan sát. Dữ liệu nguồn cho thấy cha và con có cùng tập yêu cầu hỗ trợ: 12 yêu cầu đối với `1.5`/`1.5.1`, và 31 yêu cầu đối với `2.7`/`2.7.1`; không có yêu cầu chỉ dừng ở cha trong hai nhánh này. Hai phép nâng `1.5.1 → 1.5` và `2.7.1 → 2.7` được áp dụng để kết thúc các nhánh ở L2.

Sự trùng nhau về tập mẫu làm cho ràng buộc hỗ trợ trước và sau phép gộp tương đương trên dữ liệu này. Kiểm tra sau gộp xác nhận số nhóm test khả thi không thay đổi. Kết quả đó không đồng nghĩa với việc cha và con có cùng ngữ nghĩa trong taxonomy đầy đủ.

**Bảng 5. Đối chiếu trước và sau điều chỉnh taxonomy.**

| Thuộc tính | Trước điều chỉnh | Sau điều chỉnh |
|---|---:|---:|
| Số yêu cầu | 8.752 | 8.752 |
| Số dự án | 20 | 20 |
| Tổng mã taxonomy | 63 | 48 |
| Mã L1 | 2 | 2 |
| Mã L2 | 13 | 12 |
| Mã L3 | 48 | 34 |
| Yêu cầu thay đổi tập nhãn so với nguồn | — | 58 |

*Nguồn: dữ liệu trước và sau ánh xạ nhãn, E1–E2.*

Trong quá trình áp dụng ánh xạ, mã dự án, nội dung yêu cầu và thứ tự bản ghi được giữ nguyên. Nếu một tập nhãn sau ánh xạ chứa đồng thời cha và con trên cùng nhánh, chỉ nhãn sâu hơn được giữ ở dạng nhãn đầu mút; nhãn cha vẫn được khôi phục khi mở rộng tổ tiên để tính hỗ trợ. Ví dụ, tập `2.3.5, 2.3.6` sau khi nâng `2.3.6 → 2.3` được chuẩn hóa thành `2.3.5`. Nhãn thuộc nhánh khác vẫn được giữ. Các mã còn lại không được đánh số lại, nên số hiệu có thể có khoảng trống.

Kết quả của bước này là bộ dữ liệu giữ đủ 8.752 yêu cầu, taxonomy thực nghiệm gồm 48 mã, và 18 nhóm test có ít nhất một cách chia train–validation thỏa mãn toàn bộ ràng buộc. Trong 18 nhóm, có 1 nhóm test gồm 3 dự án và 17 nhóm gồm 4 dự án.

## 4. Xác định train và validation cho từng nhóm test

Với mỗi nhóm test khả thi, các dự án còn lại được chia thành train và validation. Số yêu cầu validation được đặt gần nhất với 25% số yêu cầu còn lại sau khi tách test. Gọi \(D=P_{all}\setminus P_{te}\) là tập dự án phát triển, bài toán được giải là:

$$
\min_{P_{va}\subset D}
\left|N_{va}-0{,}25\left(N-N_{te}\right)\right|,
\qquad P_{tr}=D\setminus P_{va},
$$

với điều kiện cả hai tập không rỗng và hỗ trợ của toàn bộ mã đạt ngưỡng 3–1 tương ứng. Tỷ lệ 25% được tính theo số yêu cầu trong phần phát triển, không theo số dự án và không theo toàn bộ 8.752 yêu cầu.

Toàn bộ phân hoạch nguyên dự án thỏa mãn ràng buộc được xét để xác định độ lệch nhỏ nhất. Giá trị mục tiêu và độ lệch được tính bằng phân số chính xác để tránh nhận diện sai các nghiệm đồng hạng do sai số số thực. Quy tắc xử lý đồng hạng sử dụng danh sách mã dự án được sắp theo thứ tự số và hạt giống ngẫu nhiên 42. Cả 18 trường hợp đều có đúng một nghiệm tối ưu, nên quy tắc ngẫu nhiên không làm thay đổi kết quả thực tế ở bước này.

**Bảng 6. Phân hoạch train–validation thu được cho 18 nhóm test.**

| Ứng viên | Train | Validation | Test | Test (%) | Validation / phát triển (%) | Độ lệch (yêu cầu) | Phân hoạch khả thi |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T0085 | 5509 | 1822 | 1421 | 16.24 | 24.85 | 10.75 | 896 |
| T0406 | 5310 | 1774 | 1668 | 19.06 | 25.04 | 3.00 | 296 |
| T0844 | 5329 | 1746 | 1677 | 19.16 | 24.68 | 22.75 | 128 |
| T0850 | 5104 | 2109 | 1539 | 17.58 | 29.24 | 305.75 | 416 |
| T0858 | 5505 | 1864 | 1383 | 15.80 | 25.30 | 21.75 | 488 |
| T0862 | 5363 | 1774 | 1615 | 18.45 | 24.86 | 10.25 | 384 |
| T0866 | 5174 | 2109 | 1469 | 16.78 | 28.96 | 288.25 | 424 |
| T0872 | 4942 | 2109 | 1701 | 19.44 | 29.91 | 346.25 | 320 |
| T0882 | 5572 | 1845 | 1335 | 15.25 | 24.88 | 9.25 | 560 |
| T0883 | 5456 | 1746 | 1550 | 17.71 | 24.24 | 54.50 | 192 |
| T0884 | 5262 | 1784 | 1706 | 19.49 | 25.32 | 22.50 | 400 |
| T0885 | 4979 | 2109 | 1664 | 19.01 | 29.75 | 337.00 | 320 |
| T0886 | 5365 | 1785 | 1602 | 18.30 | 24.97 | 2.50 | 408 |
| T0887 | 5309 | 1774 | 1669 | 19.07 | 25.05 | 3.25 | 560 |
| T0894 | 5400 | 1785 | 1567 | 17.90 | 24.84 | 11.25 | 448 |
| T1355 | 5337 | 1774 | 1641 | 18.75 | 24.95 | 3.75 | 252 |
| T1447 | 5376 | 1797 | 1579 | 18.04 | 25.05 | 3.75 | 408 |
| T1555 | 5251 | 1755 | 1746 | 19.95 | 25.05 | 3.50 | 176 |

*Nguồn: kết quả duyệt và tối ưu phân hoạch, E3. Tỷ lệ test tính trên toàn bộ dữ liệu; tỷ lệ validation tính trên phần train + validation. Độ lệch là số yêu cầu so với mục tiêu validation, có thể là số lẻ vì mục tiêu bằng 25% phần phát triển.*

Một số trường hợp có validation cao hơn mục tiêu 25% dù đã đạt độ lệch nhỏ nhất, chẳng hạn các dòng có 2.109 yêu cầu validation. Đây là kết quả của yêu cầu giữ nguyên dự án và đáp ứng hỗ trợ nhãn đồng thời. Quy trình giữ nghiệm tối ưu khả thi, không tách lẻ yêu cầu để ép tỷ lệ về đúng mục tiêu.

Mỗi bộ chia được kiểm tra lại về tính rời nhau của ba tập dự án, độ bao phủ đủ 20 dự án, tổng số yêu cầu, quy mô test và hỗ trợ của toàn bộ 48 mã. Bảng hỗ trợ nhãn có 864 dòng, tương ứng 18 bộ chia × 48 mã; tất cả các dòng đáp ứng ngưỡng train ≥ 3, validation ≥ 1 và test ≥ 1. Các bộ chia sau bước này mới được chuyển sang đo mức khác biệt văn bản.

## 5. Đo mức khác biệt giữa train và test

### 5.1. Chuẩn bị hai cách biểu diễn văn bản

Ba chỉ số văn bản được tính riêng cho từng bộ chia: tỷ lệ từ ngoài từ vựng huấn luyện (OOV), cosine giữa các tâm TF-IDF, và cosine giữa các tâm biểu diễn câu SBERT. Train luôn là tập tham chiếu; validation không được gộp vào tập xây dựng từ vựng, ước lượng IDF hoặc tính tâm tham chiếu.

OOV và TF-IDF dùng cùng một cách tách từ cố định. Văn bản được chuẩn hóa Unicode NFKC, chuẩn hóa khoảng trắng, chuyển sang chữ thường, rồi tách theo mẫu `(?u)\b\w\w+\b`, giữ các token có ít nhất hai ký tự dạng từ. Tập token bị lọc gồm `the`, `a`, `an`, `when`, `if`, `then`, `while` và `shall`. Danh sách lọc này không được mở rộng thành một bộ stopword tổng quát. Token một ký tự như `a` vốn đã bị loại bởi mẫu tách từ. Không áp dụng stemming hoặc lemmatization.

SBERT nhận một cách biểu diễn khác: chỉ chuẩn hóa NFKC và khoảng trắng, giữ chữ hoa–thường, dấu câu và các từ điều kiện trong câu. Vì vậy, phép lọc token phục vụ OOV và TF-IDF không làm mất cấu trúc câu ở đầu vào bộ mã hóa ngữ nghĩa.

### 5.2. Tỷ lệ OOV

Gọi \(V_{tr}\) là hợp của các token xuất hiện trong train, và \(T_{te}\) là dãy mọi lần xuất hiện token trong test sau tiền xử lý. OOV được tính bằng:

$$
\operatorname{OOV}(tr,te)=
\frac{\sum_{t\in T_{te}}\mathbf{1}\{t\notin V_{tr}\}}
{|T_{te}|}.
$$

Đơn vị đếm là lần xuất hiện token, không phải số loại từ khác nhau. Nếu một từ chưa xuất hiện trong train lặp lại nhiều lần trong test, mỗi lần đều được tính vào tử số. OOV cao hơn biểu thị tỷ lệ token test chưa được bao phủ bởi từ vựng train lớn hơn theo quy tắc tách từ đã dùng. Công thức và cách đếm cụ thể của nghiên cứu được đối chiếu từ phép tính đã thực hiện, E4.

### 5.3. Cosine giữa các tâm TF-IDF

Từ vựng và IDF được xác định chỉ từ các yêu cầu trong train. Với token \(t\), yêu cầu \(d\), số lần xuất hiện \(c_{t,d}\), số yêu cầu train \(N_{tr}\), và số yêu cầu train chứa token \(df_{tr}(t)\), trọng số được tính bằng TF dưới tuyến tính và IDF có làm trơn:

$$
\operatorname{tf}(t,d)=
\begin{cases}
1+\ln c_{t,d},&c_{t,d}>0,\\
0,&c_{t,d}=0,
\end{cases}
\qquad
\operatorname{idf}(t)=\ln\frac{1+N_{tr}}{1+df_{tr}(t)}+1.
$$

Mỗi vector TF-IDF được chuẩn hóa L2 trước khi lấy trung bình. Các quy ước TF dưới tuyến tính, IDF làm trơn và chuẩn hóa L2 được mô tả trong tài liệu chính thức của scikit-learn [1]. Nghiên cứu triển khai phép tính bằng biểu diễn thưa theo các công thức trên; trích dẫn này xác định quy ước trọng số, không hàm ý toàn bộ phép đo đã được thực hiện bằng một lời gọi thư viện.

Gọi \(\hat v_d\) là vector đã chuẩn hóa, với vector rỗng được giữ bằng không. Tâm của tập yêu cầu \(S\) là \(\mu_S=|S|^{-1}\sum_{d\in S}\hat v_d\). Chỉ số TF-IDF được tính như sau:

$$
\operatorname{TFIDFcos}(tr,te)=
\frac{\mu_{tr}^{\mathsf T}\mu_{te}}
{\|\mu_{tr}\|_2\|\mu_{te}\|_2}.
$$

Mỗi yêu cầu có cùng trọng số trong phép lấy tâm. Token chỉ có trong test không tạo chiều mới trong không gian TF-IDF đã xác định từ train; phần khác biệt đó được ghi nhận riêng qua OOV. Cosine thấp hơn biểu thị mức tương đồng từ vựng có trọng số thấp hơn giữa hai tâm.

### 5.4. Cosine giữa các tâm biểu diễn SBERT

Các yêu cầu được mã hóa bằng mô hình cố định `sentence-transformers/all-mpnet-base-v2`. Sentence-BERT cung cấp cách tạo biểu diễn câu để so sánh bằng cosine [2]; model card của `all-mpnet-base-v2` mô tả mô hình cụ thể được dùng [3]. Mô hình không được tinh chỉnh trên dữ liệu yêu cầu ở bước đo này. Cấu hình thực hiện dùng CPU, kích thước lô 32 và giới hạn chuỗi 384 token, có tính token đặc biệt; chuỗi vượt giới hạn được cắt ở phía phải.

Mỗi embedding được chuẩn hóa L2, sau đó lấy trung bình trên các yêu cầu của từng tập. Gọi \(\hat e_d\) là embedding đã chuẩn hóa, chỉ số được tính bằng:

$$
\nu_S=\frac{1}{|S|}\sum_{d\in S}\hat e_d,
\qquad
\operatorname{SBERTcos}(tr,te)=
\frac{\nu_{tr}^{\mathsf T}\nu_{te}}
{\|\nu_{tr}\|_2\|\nu_{te}\|_2}.
$$

Cách lấy tâm là quy tắc tổng hợp được áp dụng trong nghiên cứu, phân biệt với cơ chế tạo embedding của mô hình. SBERT cosine thấp hơn biểu thị mức tương đồng thấp hơn giữa hai tâm theo bộ mã hóa đã dùng. Kết quả lưu cho cả 18 bộ chia ghi nhận 0 yêu cầu train và 0 yêu cầu test bị cắt do vượt giới hạn chuỗi.

### 5.5. Jensen–Shannon divergence của tần suất chú giải nhãn

Ngoài văn bản, chênh lệch tần suất chú giải nhãn được tính riêng ở ba cấp taxonomy. Với mỗi mã \(\ell\), đặt \(p_\ell=s_{P_{tr},\ell}/N_{tr}\) và \(q_\ell=s_{P_{te},\ell}/N_{te}\). Hai vector hai phần tử được lập là \(P_\ell=(p_\ell,1-p_\ell)\) và \(Q_\ell=(q_\ell,1-q_\ell)\). Jensen–Shannon divergence được tính theo định nghĩa của Lin [4]:

$$
M_\ell=\frac{P_\ell+Q_\ell}{2},\qquad
\operatorname{JSD}_\ell=
\frac12\operatorname{KL}_2(P_\ell\|M_\ell)+
\frac12\operatorname{KL}_2(Q_\ell\|M_\ell).
$$

Logarithm sử dụng cơ số 2, với hạng có xác suất bằng 0 đóng góp bằng 0; không cộng hằng số làm trơn. Giá trị theo cấp \(h\) là trung bình đều trên các mã của cấp đó:

$$
\operatorname{JSD}_{L_h}=
\frac{1}{|\mathcal L_h|}\sum_{\ell\in\mathcal L_h}\operatorname{JSD}_\ell.
$$

Mỗi mã được so sánh bằng một cặp tần suất riêng, không chuẩn hóa tần suất của tất cả nhãn thành một phân bố tổng bằng 1, vì một yêu cầu có thể đóng góp cho nhiều mã. Thành phần \(1-p_\ell\) chỉ biểu diễn phần yêu cầu không có chú giải ghi nhận mã đó sau mở rộng tổ tiên. Khi dữ liệu còn nhãn dừng ở cấp cha, nó không xác nhận rằng toàn bộ phần này đã được chú giải âm ở cấp con. Vì vậy, chỉ số phản ánh khác biệt của tần suất chú giải quan sát được.

Giá trị báo cáo là divergence, chưa lấy căn bậc hai. Cần phân biệt với hàm `jensenshannon` của SciPy, vốn trả về Jensen–Shannon distance bằng căn bậc hai của divergence [5].

### 5.6. Kết quả đo trên các bộ chia

Các phép đo tạo ra 18 dòng kết quả ở mức toàn nhóm test và 71 dòng ở mức từng dự án test trong các bộ chia. Một dự án có thể xuất hiện trong nhiều ứng viên, nên 71 dòng không tương ứng với 71 dự án độc lập. Ở mức từng dự án, tập train và các tham số tham chiếu vẫn giữ nguyên theo bộ chia tương ứng.

**Bảng 7. Các chỉ số giữa train và toàn nhóm test của 18 bộ chia.**

| Ứng viên | OOV (%) | TF-IDF cosine | SBERT cosine | JSD L1 | JSD L2 | JSD L3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| T0085 | 5.6966 | 0.841063 | 0.958622 | 0.001102 | 0.001046 | 0.000508 |
| T0406 | 7.7753 | 0.865627 | 0.958807 | 0.002651 | 0.001687 | 0.000920 |
| T0844 | 5.4345 | 0.853510 | 0.967994 | 0.000536 | 0.000536 | 0.000503 |
| T0850 | 5.8177 | 0.856570 | 0.964243 | 0.004312 | 0.002359 | 0.001243 |
| T0858 | 6.4934 | 0.844755 | 0.963647 | 0.002787 | 0.001253 | 0.000795 |
| T0862 | 5.6626 | 0.841806 | 0.962790 | 0.000566 | 0.000988 | 0.000527 |
| T0866 | 6.4455 | 0.869331 | 0.963167 | 0.002129 | 0.000991 | 0.000674 |
| T0872 | 7.0478 | 0.858110 | 0.948395 | 0.000535 | 0.000961 | 0.000566 |
| T0882 | 6.3412 | 0.856809 | 0.965161 | 0.001834 | 0.001064 | 0.000677 |
| T0883 | 6.3847 | 0.847927 | 0.959500 | 0.001193 | 0.000856 | 0.000542 |
| T0884 | 5.2301 | 0.856529 | 0.965847 | 0.001355 | 0.000841 | 0.000539 |
| T0885 | 7.6833 | 0.845390 | 0.959822 | 0.000573 | 0.001365 | 0.000754 |
| T0886 | 6.1032 | 0.838134 | 0.962090 | 0.002190 | 0.001500 | 0.000889 |
| T0887 | 5.8941 | 0.870507 | 0.974553 | 0.001032 | 0.000599 | 0.000432 |
| T0894 | 5.8519 | 0.855891 | 0.962465 | 0.001101 | 0.000849 | 0.000464 |
| T1355 | 6.1236 | 0.804543 | 0.963898 | 0.000199 | 0.001071 | 0.000798 |
| T1447 | 6.3977 | 0.815154 | 0.950237 | 0.000474 | 0.000938 | 0.000807 |
| T1555 | 6.1425 | 0.842706 | 0.964243 | 0.001910 | 0.000839 | 0.000567 |

*Nguồn: kết quả đo khoảng cách, E4. OOV trình bày theo phần trăm số lần xuất hiện token; hai cosine và ba JSD giữ ở thang gốc.*

Ở mức toàn nhóm, tâm test được tính từ tất cả yêu cầu test. Do mỗi yêu cầu có trọng số như nhau, đây tương đương với trung bình các tâm dự án có trọng số theo số yêu cầu. Cosine của tâm toàn nhóm không được thay bằng trung bình cosine của từng dự án. Với OOV toàn nhóm, tử số và mẫu số được cộng theo số lần xuất hiện token trước khi lấy tỷ lệ.

Ba chỉ số văn bản được giữ tách biệt ở bước đo. JSD và kết quả từng dự án được dùng để đọc bổ sung đặc điểm bộ chia; chúng không tham gia phép tổng hợp điểm ở các bước sau. Các giá trị trong Bảng 7 mô tả khác biệt của dữ liệu, chưa phải kết quả dự đoán của mô hình phân loại.

## 6. Trực quan hóa các chỉ số trước khi tổng hợp

Hai cách biểu diễn được tạo từ bảng kết quả toàn nhóm. Biểu diễn thứ nhất đặt OOV, TF-IDF cosine và SBERT cosine vào ba ô có cùng thứ tự mã ứng viên; tỷ lệ yêu cầu test trên toàn bộ dữ liệu được ghi cạnh mã. Cách sắp xếp này hỗ trợ đối chiếu cùng một ứng viên trên ba chỉ số mà không đổi thứ tự giữa các ô.

Biểu diễn thứ hai dùng đồ thị phân tán với OOV trên trục ngang, SBERT cosine trên trục dọc và TF-IDF cosine qua màu điểm. Mỗi điểm đại diện cho một bộ chia và có cùng kích thước. Phía OOV cao hơn và cosine thấp hơn tương ứng với mức khác biệt lớn hơn theo chỉ số đó. Các trục giữ giá trị gốc và dùng khoảng quan sát có phần đệm; vì thang đo khác nhau, khoảng cách hiển thị giữa các ô không được diễn giải như cùng một đơn vị khác biệt.

Kết quả của bước này là hai hình tổng quan và đánh đổi giữa các chỉ số, được xuất ở độ phân giải 300 DPI. Bước trực quan hóa không chuẩn hóa min–max hoặc tính điểm tổng hợp; các phép tính đó được thực hiện sau trên bảng số liệu đầy đủ độ chính xác. Nguồn dữ liệu và quy tắc thể hiện được ghi nhận tại E5.

## 7. Chuẩn hóa các chỉ số về cùng chiều diễn giải

Ma trận lựa chọn được lập từ toàn bộ 18 ứng viên, gồm ba cột OOV, TF-IDF cosine và SBERT cosine. Mỗi cột được chuẩn hóa min–max riêng. Công thức tuyến tính min–max được trình bày trong tài liệu MinMaxScaler [6]; nghiên cứu áp dụng thêm phép đảo chiều hai cosine để mọi điểm chuẩn hóa đều tăng khi mức khác biệt tăng.

Với \(x_{ij}\) là giá trị gốc của ứng viên \(i\) ở chỉ số \(j\), điểm chuẩn hóa được tính bằng:

$$
z_{i,OOV}=\frac{x_{i,OOV}-\min_i x_{i,OOV}}
{\max_i x_{i,OOV}-\min_i x_{i,OOV}},
$$

$$
z_{i,j}=\frac{\max_i x_{i,j}-x_{i,j}}
{\max_i x_{i,j}-\min_i x_{i,j}},
\qquad j\in\{TFIDF,SBERT\}.
$$

**Bảng 8. Khoảng giá trị gốc dùng để chuẩn hóa trên 18 ứng viên.**

| Chỉ số | Nhỏ nhất | Lớn nhất | Chiều điểm khác biệt cao hơn |
| --- | ---: | ---: | ---: |
| OOV (tỷ lệ) | 0.052301168 | 0.077752848 | OOV lớn hơn |
| TF-IDF cosine | 0.804543364 | 0.870506908 | Cosine nhỏ hơn |
| SBERT cosine | 0.948395339 | 0.974552513 | Cosine nhỏ hơn |

*Nguồn: bảng chỉ số gốc và kết quả chuẩn hóa, E4–E6.*

Các giá trị gốc được giữ cùng điểm chuẩn hóa để việc kéo giãn khoảng quan sát về 0–1 không che mất độ lớn ban đầu của chênh lệch. Điểm 1 chỉ là mức khác biệt cao nhất theo một chỉ số trong 18 ứng viên đang xét; nó không biểu thị độ khó tuyệt đối hoặc xác suất mô hình dự đoán sai. Nếu một cột có giá trị lớn nhất bằng nhỏ nhất, phép tính phải dừng do không có biến thiên để chuẩn hóa. Trong kết quả hiện có, cả ba cột đều có biến thiên.

Tập tham chiếu 18 ứng viên được cố định cho cả quá trình chuẩn hóa, tính tương quan và tính trọng số. Sau khi lọc ứng viên ở bước Pareto, các mốc nhỏ nhất–lớn nhất không được tính lại trên tập rút gọn.

## 8. Tính tương quan, độ phân tán và trọng số CRITIC

### 8.1. Thống kê trên các điểm đã chuẩn hóa

Ma trận tương quan Pearson được tính trên ba cột điểm cùng chiều của toàn bộ 18 ứng viên. Với trung bình \(\bar z_j\) của cột \(j\), hệ số tương quan được tính bằng:

$$
r_{jk}=\frac{\sum_i(z_{ij}-\bar z_j)(z_{ik}-\bar z_k)}
{\sqrt{\sum_i(z_{ij}-\bar z_j)^2\sum_i(z_{ik}-\bar z_k)^2}}.
$$

Độ lệch chuẩn dùng mẫu số bằng số ứng viên, tức \(ddof=0\):

$$
\sigma_j=\sqrt{\frac1{18}\sum_{i=1}^{18}(z_{ij}-\bar z_j)^2}.
$$

Các công thức tương quan và độ phân tán này được dùng để mô tả toàn bộ tập phương án phục vụ CRITIC; tài liệu phương pháp được nêu tại [7–8].

**Bảng 9. Tương quan Pearson giữa ba điểm chuẩn hóa.**

| Điểm | OOV | TF-IDF | SBERT |
| --- | ---: | ---: | ---: |
| Điểm OOV | 1.000000 | -0.088133 | 0.485541 |
| Điểm TF-IDF | -0.088133 | 1.000000 | 0.317422 |
| Điểm SBERT | 0.485541 | 0.317422 | 1.000000 |

*Nguồn: kết quả tính tương quan trên 18 ứng viên, E6.*

OOV và điểm TF-IDF có tương quan −0,088133; OOV và điểm SBERT có tương quan 0,485541; điểm TF-IDF và điểm SBERT có tương quan 0,317422. Các hệ số này được đọc trên hai cosine đã đảo chiều. Chúng mô tả cách biến thiên của chỉ số trong tập ứng viên, không được diễn giải như bằng chứng độc lập thống kê hoặc khả năng dự báo hiệu năng. Nhiều bộ chia dùng chung dự án, nên không xem 18 dòng là 18 quan sát độc lập để thực hiện kiểm định suy luận.

### 8.2. Xác định trọng số

CRITIC kết hợp độ phân tán của tiêu chí với mức xung đột giữa các tiêu chí để xác định trọng số [7]. Công thức sử dụng được trình bày trong tài liệu phương pháp [8]. Với ba tiêu chí, tổng xung đột \(S_j\), lượng thông tin \(C_j\) và trọng số \(w_j\) được tính như sau:

$$
S_j=\sum_{k=1}^{3}(1-r_{jk}),\qquad
C_j=\sigma_jS_j,\qquad
w_j=\frac{C_j}{\sum_{k=1}^{3}C_k}.
$$

Hạng tự tương quan có \(r_{jj}=1\), nên không đóng góp vào tổng xung đột. Một tương quan âm làm tăng thành phần \(1-r_{jk}\), còn biến thiên lớn làm tăng \(\sigma_j\). Vì vậy, trọng số phản ánh đặc điểm thông tin của tiêu chí trong ma trận lựa chọn hiện có; nó chưa xác nhận mức quan trọng của tiêu chí đối với hiệu năng phân loại.

**Bảng 10. Các thành phần và trọng số CRITIC.**

| Điểm | Độ lệch chuẩn | Tổng xung đột | Lượng thông tin | Trọng số |
| --- | ---: | ---: | ---: | ---: |
| Điểm OOV | 0.262599 | 1.602592 | 0.420839 | 0.373806 |
| Điểm TF-IDF | 0.249804 | 1.770711 | 0.442331 | 0.392896 |
| Điểm SBERT | 0.219419 | 1.197037 | 0.262652 | 0.233298 |

*Nguồn: độ lệch chuẩn, ma trận tương quan và kết quả tính trọng số, E6.*

Trọng số thu được xấp xỉ 0,373806 cho OOV, 0,392896 cho điểm TF-IDF và 0,233298 cho điểm SBERT. Các phép nhân và tổng hợp ở bước tiếp theo dùng giá trị đầy đủ, không dùng các số đã làm tròn trong Bảng 10. Tổng ba trọng số bằng 1 trong sai số biểu diễn số thực. Trọng số được tính một lần trên đủ 18 ứng viên và được giữ nguyên sau lọc Pareto.

## 9. Lọc Pareto và tổng hợp điểm xếp hạng

### 9.1. Xác định các ứng viên không bị trội

Trên ba điểm chuẩn hóa cùng chiều, ứng viên \(a\) trội hơn ứng viên \(b\) khi:

$$
z_{aj}\geq z_{bj}\quad\forall j,
\qquad\text{và}\qquad
z_{aj}>z_{bj}\quad\text{với ít nhất một }j.
$$

Mọi cặp ứng viên trong toàn bộ tập 18 bộ chia được so sánh theo quan hệ này. Ứng viên được giữ nếu không bị bất kỳ ứng viên nào khác trội hơn. Hai ứng viên bằng nhau ở cả ba điểm đều được giữ; nếu mỗi ứng viên tốt hơn ở một tiêu chí nhưng kém hơn ở tiêu chí khác thì cặp đó còn sự đánh đổi. Cách tiếp cận tập phương án Pareto và lựa chọn đa tiêu chí được trình bày trong tài liệu pymoo [9].

Phép so sánh dùng số đầy đủ độ chính xác, không làm tròn trước và không thêm ngưỡng epsilon để quy các giá trị gần nhau thành bằng nhau. Đây là điều kiện trội trên các giá trị đã tính, không phải kiểm định chênh lệch có ý nghĩa thống kê.

Kết quả giữ lại 6 ứng viên: `T0406`, `T0858`, `T0872`, `T0885`, `T1355` và `T1447`; 12 ứng viên còn lại bị trội. Bảng sàng lọc vẫn ghi đủ 18 ứng viên và các ứng viên trực tiếp trội hơn từng dòng để kiểm tra lại kết quả. JSD, số yêu cầu, chỉ số riêng từng dự án và hiệu năng mô hình không được đưa vào quan hệ trội này.

Tính trọng số và lọc Pareto là hai phép xử lý cùng xuất phát từ ma trận chuẩn hóa 18 ứng viên. Trọng số CRITIC không quyết định việc một ứng viên có bị trội hay không. Hai kết quả được kết hợp ở bước tổng hợp điểm.

### 9.2. Xếp hạng bằng tổng có trọng số và đối chiếu trọng số đều

Sáu ứng viên được giữ được tính điểm bằng tổng có trọng số:

$$
Q_i=\sum_{j=1}^{3}w_jz_{ij}.
$$

Phép tổng có trọng số là một cách đưa các tiêu chí về một điểm tổng hợp [10]. Trong nghiên cứu, CRITIC là cấu hình chính; cấu hình đối chiếu dùng trọng số bằng nhau:

$$
Q_i^{equal}=\frac{z_{i,OOV}+z_{i,TFIDF}+z_{i,SBERT}}{3}.
$$

Điểm được xếp giảm dần bằng giá trị đầy đủ. Nếu bằng điểm, các ứng viên cùng hạng theo quy tắc 1, 1, 3; mã ứng viên chỉ sắp thứ tự hiển thị các dòng đồng hạng. Cả điểm chuẩn hóa và trọng số vẫn lấy từ toàn bộ 18 ứng viên ban đầu, không được ước lượng lại riêng trên sáu ứng viên còn lại.

**Bảng 11. Điểm thành phần và thứ hạng của sáu ứng viên Pareto.**

| Ứng viên | Điểm OOV | Điểm TF-IDF | Điểm SBERT | Tổng CRITIC | Hạng CRITIC | Tổng trọng số đều | Hạng trọng số đều |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| T1447 | 0.458755 | 0.839136 | 0.929603 | 0.718053 | 1 | 0.742498 | 1 |
| T0885 | 0.963857 | 0.380769 | 0.563141 | 0.641278 | 2 | 0.635922 | 2 |
| T1355 | 0.351054 | 1.000000 | 0.407308 | 0.619146 | 3 | 0.586121 | 4 |
| T0872 | 0.714170 | 0.187935 | 1.000000 | 0.574098 | 4 | 0.634035 | 3 |
| T0406 | 1.000000 | 0.073972 | 0.601973 | 0.543308 | 5 | 0.558649 | 5 |
| T0858 | 0.496333 | 0.390398 | 0.416939 | 0.436189 | 6 | 0.434557 | 6 |

*Nguồn: kết quả lọc Pareto và tổng hợp điểm, E7.*

Hai cấu hình cho cùng ứng viên đứng đầu và cùng thứ tự ở các vị trí 1, 2, 5 và 6; `T1355` và `T0872` đổi vị trí thứ ba–thứ tư. Kết quả này mô tả mức nhất quán trong hai cấu hình đã xét, chưa phải khảo sát độ nhạy trên mọi trọng số có thể có. Tổng có trọng số cũng cho phép bù trừ: điểm cao ở một tiêu chí có thể bù cho điểm thấp ở tiêu chí khác. Vì vậy, thứ hạng tổng hợp không có nghĩa ứng viên đứng đầu phải đứng đầu ở cả ba chỉ số.

## 10. Kết quả phân hoạch và các sản phẩm tính toán

Phân hoạch tương ứng với dòng đứng đầu trong Bảng 11 được trình bày tại Bảng 12, gồm thành phần dự án và số yêu cầu của từng tập.

**Bảng 12. Thành phần phân hoạch tương ứng với kết quả đứng đầu bảng xếp hạng.**

| Tập | Mã dự án | Số dự án | Số yêu cầu | Tỷ lệ (%) |
| --- | ---: | ---: | ---: | ---: |
| Train | 1, 2, 3, 9, 10, 13, 14, 16, 17, 20 | 10 | 5376 | 61.43 |
| Validation | 5, 6, 8, 12, 15, 19 | 6 | 1797 | 20.53 |
| Test | 4, 7, 11, 18 | 4 | 1579 | 18.04 |

*Nguồn: thành phần bộ chia và bảng xếp hạng, E3 và E7. Phần trăm tính trên 8.752 yêu cầu; sai lệch tổng do làm tròn có thể xuất hiện.*

Quá trình tính toán tạo ra dữ liệu đã ánh xạ nhãn với 48 mã còn lại, 18 nhóm test khả thi, 18 phân hoạch train–validation–test đã tối ưu tỷ lệ validation trong phạm vi ràng buộc, bảng hỗ trợ cho toàn bộ mã của từng bộ chia, các chỉ số văn bản và chú giải nhãn, hai hình trực quan, ma trận điểm chuẩn hóa, ma trận tương quan, trọng số CRITIC, kết quả sàng lọc Pareto và bảng xếp hạng dưới hai cấu hình trọng số. Các bước được nối với nhau bằng mã ứng viên và giữ các giá trị gốc để có thể đối chiếu ngược kết quả tổng hợp.

Các thống kê văn bản và tần suất nhãn của tập test đã được sử dụng để thiết kế và so sánh các bộ chia. Do đó, quy trình này là lựa chọn bộ chia có sử dụng đặc điểm của dữ liệu giữ lại. Trong phạm vi tính toán được mô tả, không dùng điểm dự đoán của mô hình phân loại hoặc dữ liệu PROMISE để xác định taxonomy, chuẩn hóa, trọng số hay thứ hạng ứng viên. Khả năng phân loại trên bộ chia là kết quả cần đo ở giai đoạn thực nghiệm tiếp theo; các chỉ số khác biệt ở đây không thay thế kết quả đó.

## Nguồn số liệu thực nghiệm

Các ký hiệu E1–E7 chỉ các bằng chứng nội bộ đã dùng để đối chiếu bản thảo. Chúng tách nguồn của số liệu nghiên cứu khỏi các tài liệu công bố giải thích phương pháp.

| Ký hiệu | Nội dung bằng chứng |
|---|---|
| E1 | Dữ liệu đầu vào, taxonomy ban đầu, cấu hình và kết quả duyệt tổ hợp test; thống kê hỗ trợ từng mã |
| E2 | Phân bố nhãn theo dự án, các phương án ánh xạ, kết quả kiểm tra khả thi, dữ liệu và taxonomy sau điều chỉnh |
| E3 | Cấu hình và thuật toán chia train–validation, bảng 18 phân hoạch, số phân hoạch khả thi/tối ưu và bảng hỗ trợ 864 dòng |
| E4 | Quy tắc xử lý văn bản, công thức đã triển khai, cấu hình bộ mã hóa, bảng chỉ số toàn nhóm và từng dự án |
| E5 | Bảng dữ liệu và quy tắc tạo hai hình trực quan |
| E6 | Bảng chuẩn hóa 18 ứng viên, ma trận tương quan, độ lệch chuẩn và các thành phần trọng số CRITIC |
| E7 | Quy tắc so sánh Pareto, bảng sàng lọc 18 ứng viên, sáu ứng viên còn lại và bảng điểm/xếp hạng dưới hai cấu hình |

## Tài liệu tham khảo

[1] scikit-learn developers. *TfidfTransformer; TF–IDF term weighting*. Tài liệu chính thức. [Quy ước TF, IDF và chuẩn hóa](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfTransformer.html); [diễn giải TF–IDF](https://scikit-learn.org/stable/modules/feature_extraction.html#tfidf-term-weighting).

[2] Reimers, N., & Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*. Proceedings of EMNLP-IJCNLP, 3982–3992. [Bài báo](https://aclanthology.org/D19-1410/).

[3] Sentence Transformers. *sentence-transformers/all-mpnet-base-v2*. Model card của mô hình. [Tài liệu mô hình](https://huggingface.co/sentence-transformers/all-mpnet-base-v2).

[4] Lin, J. (1991). *Divergence measures based on the Shannon entropy*. IEEE Transactions on Information Theory, 37(1), 145–151. [Bản toàn văn](https://www.cise.ufl.edu/~anand/sp06/jensen-shannon.pdf).

[5] SciPy developers. *scipy.spatial.distance.jensenshannon*. Tài liệu chính thức. [Định nghĩa distance và quan hệ với divergence](https://docs.scipy.org/doc/scipy/reference/generated/scipy.spatial.distance.jensenshannon.html).

[6] scikit-learn developers. *MinMaxScaler*. Tài liệu chính thức. [Công thức chuẩn hóa min–max](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.MinMaxScaler.html).

[7] Diakoulaki, D., Mavrotas, G., & Papayannakis, L. (1995). *Determining objective weights in multiple criteria problems: The CRITIC method*. Computers & Operations Research, 22(7), 763–770. [DOI: 10.1016/0305-0548(94)00059-H](https://doi.org/10.1016/0305-0548(94)00059-H). Thông tin thư mục được đối chiếu với [bản ghi của National Technical University of Athens](https://dspace.lib.ntua.gr/xmlui/handle/123456789/11492?show=full).

[8] pymcdm developers. *Objective weights*, tài liệu phiên bản 1.3.0. [Công thức CRITIC](https://pymcdm.readthedocs.io/en/v1.3.0/modules/objective_weights.html#critic-method); [độ lệch chuẩn](https://pymcdm.readthedocs.io/en/v1.3.0/modules/objective_weights.html#standard-deviation-method).

[9] Blank, J. *Multi-Criteria Decision Making*. Tài liệu pymoo. [Tập phương án Pareto và lựa chọn đa tiêu chí](https://pymoo.org/mcdm/index.html).

[10] pymoo developers. *Decomposition: Weighted Sum*. Tài liệu chính thức. [Tổng có trọng số](https://pymoo.org/misc/decomposition.html#weighted-sum).

*Các tài liệu trực tuyến được đối chiếu ngày 02/11/2026.*
