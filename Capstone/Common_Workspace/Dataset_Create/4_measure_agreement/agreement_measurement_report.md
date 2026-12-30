# BÁO CÁO ĐO LƯỜNG ĐỒNG THUẬN TRƯỚC PHÂN XỬ (BƯỚC 4)

**Tập dữ liệu đầu vào:** `2_standardize/standardized_annotation.xlsx` (8,772 dòng)  
**Tài liệu quy tắc áp dụng:** `3_consensus_measurement_protocol/consensus_measurement_protocol.md`  
**File số liệu chi tiết:** `4_measure_agreement/agreement_metrics.xlsx`  

---

## 1. Tỷ lệ đồng thuận đánh 0 hay khác 0 (Quy tắc 2)

Đo lường trên toàn bộ **8,772 record** trong tập dữ liệu:

| Phân loại | Số lượng | Tỷ lệ (%) | Ghi chú |
| :--- | :---: | :---: | :--- |
| **Cả hai cùng đánh 0** | **4** | 0.05% | Đồng thuận ở trạng thái 0 |
| **Cả hai cùng giữ khác 0** | **8,752** | 99.77% | Cùng giữ lại để phân loại yêu cầu |
| **Reviewer 1 đánh 0, Reviewer 2 khác 0** | **10** | 0.11% | Bất đồng cần phân xử |
| **Reviewer 1 khác 0, Reviewer 2 đánh 0** | **6** | 0.07% | Bất đồng cần phân xử |
| **Tổng đồng thuận (0/khác 0)** | **8,756** | **99.82%** | Tỷ lệ đồng thuận quan sát được |
| **Tổng bất đồng (0 vs khác 0)** | **16** | **0.18%** | Chuyển thẳng sang danh sách phân xử |

> **Quy tắc tập đo:** Các record `(0,0)` và **16 record** bất đồng 0/khác 0 không tham gia các phép tính phân tầng. Tập ứng viên mà cả hai người cùng đánh khác 0 gồm **8,752 record**. Mã `0` đang gộp trường hợp không phải yêu cầu và yêu cầu quá mơ hồ, nên tỷ lệ này không được diễn giải thành độ chính xác nhận diện yêu cầu.

---

## 2. Chỉ số Exact-set Match và Mean Jaccard theo từng tầng (Quy tắc 4, 5, 8)

### Bảng A: Theo tập đủ điều kiện riêng của từng tầng (Variable Cohorts)
*Áp dụng quy tắc bảo thủ (Rule 4): chỉ so sánh ở tầng $k$ khi cả hai người cùng gán ít nhất đến tầng $k$ cho mọi khía cạnh.*

| Tầng | Cỡ mẫu đủ ĐK ($N$) | Tỷ lệ độ phủ | Khớp chính xác (Exact Match) | Jaccard trung bình (Mean Jaccard) | Số record bị loại / Chưa đủ TT |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **Tầng 1 (L1)** | **8,752** | 99.77% | **8,078 (92.30%)** | **0.9606 (96.06%)** | 20 (4 cùng 0 + 16 bất đồng 0/khác 0) |
| **Tầng 2 (L2)** | **8,663** | 98.76% | **6,647 (76.73%)** | **0.8776 (87.76%)** | 109 (4 cùng 0 + 16 bất đồng 0/khác 0 + 89 chưa đủ L2) |
| **Tầng 3 (L3)** | **8,581** | 97.82% | **6,223 (72.52%)** | **0.8521 (85.21%)** | 191 (4 cùng 0 + 16 bất đồng 0/khác 0 + 171 chưa đủ L3) |

---

### Bảng B: Theo tập giao thoa đối chứng chung (Intersection Cohort: $N = 8,581$)
*So sánh 3 tầng trên cùng một tập mẫu cố định gồm 8,581 record mà cả hai người đều đã gán trọn vẹn xuống nhãn lá L3:*

| Tầng | Cỡ mẫu cố định ($N$) | Khớp chính xác (Exact Match) | Jaccard trung bình (Mean Jaccard) | Độ sụt giảm Exact Match |
| :--- | :---: | :---: | :---: | :---: |
| **Tầng 1 (L1)** | **8,581** | **7,944 (92.58%)** | **0.9622 (96.22%)** | — |
| **Tầng 2 (L2)** | **8,581** | **6,602 (76.94%)** | **0.8790 (87.90%)** | Giảm 15.64 điểm phần trăm so với L1 |
| **Tầng 3 (L3)** | **8,581** | **6,223 (72.52%)** | **0.8521 (85.21%)** | Giảm 4.42 điểm phần trăm so với L2 |

> **Nhận xét:** Khi kiểm soát cùng một tập mẫu 8,581 dòng, Mean Jaccard quan sát được là **96.22% ở L1**, **87.90% ở L2** và **85.21% ở L3**. Các kết quả này mô tả mức chồng lấn nhãn trên tập giao thoa; chúng không tự xác nhận nhãn nào là đúng.

---

## 3. Chỉ số Cohen's Kappa nhị phân từng nhãn (Quy tắc 6)

### A. Tầng 1 (L1 - 2 nhãn gốc, $N = 8,752$)
| Nhãn | Cohen's Kappa ($\kappa$) | Cả 2 cùng chọn ($a$) | R1 chỉ chọn ($b$) | R2 chỉ chọn ($c$) | Cả 2 không chọn ($d$) | Tổng bất đồng ($b+c$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **2** | 0.8488 | 1,671 | 223 | 226 | 6,632 | 449 (21.18%) |
| **1** | 0.8338 | 7,834 | 117 | 124 | 677 | 241 (2.98%) |

*Nhận xét:*
- Nhãn FR (`1`): $\kappa = 0.8338$ trên 8,752 record đủ điều kiện ở L1.
- Nhãn NFR (`2`): $\kappa = 0.8488$ trên 8,752 record đủ điều kiện ở L1.

---

### B. Tầng 2 (L2 - 13 nhóm nhãn, $N = 8,663$)
| Nhãn | Cohen's Kappa ($\kappa$) | Cả 2 cùng chọn ($a$) | R1 chỉ chọn ($b$) | R2 chỉ chọn ($c$) | Cả 2 không chọn ($d$) | Tổng bất đồng ($b+c$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **1.4** | 0.8228 | 3,265 | 389 | 359 | 4,650 | 748 (18.64%) |
| **1.1** | 0.8346 | 2,144 | 291 | 288 | 5,940 | 579 (21.26%) |
| **1.2** | 0.8877 | 4,786 | 247 | 227 | 3,403 | 474 (9.01%) |
| **2.5** | 0.8505 | 1,292 | 174 | 192 | 7,005 | 366 (22.07%) |
| **1.3** | 0.7200 | 266 | 99 | 96 | 8,202 | 195 (42.30%) |
| **2.3** | 0.8591 | 169 | 30 | 24 | 8,440 | 54 (24.22%) |
| **2.1** | 0.9155 | 110 | 12 | 8 | 8,533 | 20 (15.38%) |
| **2.4** | 0.8150 | 31 | 8 | 6 | 8,618 | 14 (31.11%) |
| **2.6** | 0.8507 | 20 | 3 | 4 | 8,636 | 7 (25.93%) |
| **1.6** | 0.8885 | 24 | 2 | 4 | 8,633 | 6 (20.00%) |
| **2.2** | 0.5711 | 4 | 2 | 4 | 8,653 | 6 (60.00%) |
| **2.7** | 0.9272 | 32 | 3 | 2 | 8,626 | 5 (13.51%) |
| **1.5** | 0.8798 | 11 | 2 | 1 | 8,649 | 3 (21.43%) |


---

### C. Tầng 3 (L3 - 48 nhãn lá, $N = 8,581$)

**Phân bố chất lượng Cohen's Kappa trên 48 nhãn lá L3:**
- **Đồng thuận gần như hoàn hảo ($\kappa \ge 0.80$):** **24 nhãn**
- **Đồng thuận đáng kể ($0.60 \le \kappa < 0.80$):** **14 nhãn**
- **Đồng thuận vừa phải ($0.40 \le \kappa < 0.60$):** **3 nhãn**
- **Đồng thuận công bằng ($0.20 \le \kappa < 0.40$):** **0 nhãn**
- **Đồng thuận thấp ($\kappa < 0.20$):** **0 nhãn**
- **Không xác định được (NA do cohort không có biến thiên phù hợp):** **7 nhãn** *(gồm: 1.5.2, 1.6.4, 2.2.1, 2.5.3, 2.6.2, 2.7.2, 2.7.3)*

---

## 4. Danh sách Top 10 nhãn lá L3 có số lượng bất đồng cao nhất (Quy tắc 7)

Đây là các mã nhãn có số lượng bất đồng biên lớn nhất trong cohort L3; chúng có thể được dùng để ưu tiên rà soát ở Bước 5 và Bước 6. Bảng này không phải là ma trận các cặp nhãn bị nhầm lẫn.

| Thứ hạng | Mã nhãn lá L3 | Cohen's Kappa | Cả 2 cùng chọn ($a$) | R1 chọn, R2 không ($b$) | R2 chọn, R1 không ($c$) | Cả 2 không chọn ($d$) | Tổng bất đồng ($b+c$) | Tỷ lệ / cohort ($N_{L3}$) | Tỷ lệ / lần xuất hiện ($a+b+c$) |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| 1 | **1.4.1** | 0.8142 | 3,139 | 400 | 372 | 4,670 | 772 | 9.00% | 19.74% |
| 2 | **1.2.2** | 0.8963 | 4,568 | 231 | 208 | 3,574 | 439 | 5.12% | 8.77% |
| 3 | **1.1.2** | 0.6264 | 355 | 189 | 193 | 7,844 | 382 | 4.45% | 51.83% |
| 4 | **2.5.1** | 0.8344 | 907 | 142 | 166 | 7,366 | 308 | 3.59% | 25.35% |
| 5 | **1.1.1** | 0.8771 | 824 | 102 | 101 | 7,554 | 203 | 2.37% | 19.77% |
| 6 | **1.3.2** | 0.6758 | 172 | 74 | 84 | 8,251 | 158 | 1.84% | 47.88% |
| 7 | **2.5.5** | 0.7556 | 254 | 74 | 82 | 8,171 | 156 | 1.82% | 38.05% |
| 8 | **1.1.5** | 0.8684 | 465 | 55 | 76 | 7,985 | 131 | 1.53% | 21.98% |
| 9 | **1.1.3** | 0.8853 | 486 | 62 | 55 | 7,978 | 117 | 1.36% | 19.40% |
| 10 | **1.1.4** | 0.6396 | 66 | 43 | 30 | 8,442 | 73 | 0.85% | 52.52% |


---

## 5. Kết luận cho Bước 4 và khuyến nghị sang Bước 5

1. **Các mức đồng thuận quan sát được:**
   - Đồng thuận 0/khác 0 trên toàn bộ record: **99.82%**. Do mã `0` gộp hai trạng thái, đây không phải là accuracy nhận diện yêu cầu.
   - Độ trùng lặp tập hợp (Mean Jaccard): **96.06% (L1)**, **87.76% (L2)**, **85.21% (L3)** trên các cohort đủ điều kiện tương ứng.
   - Exact-set Match ở tầng lá chi tiết L3 đạt **72.52%** trên tập 8,581 record.
2. **Các điểm tập trung bất đồng cần giải quyết ở Bước 5:**
   - **16 record** bất đồng nhãn 0 (cần phân xử trạng thái giữ lại hay loại khỏi tập yêu cầu).
   - **171 record** chưa đủ thông tin ở L3 do có người dừng ở nhãn cha (cần xem xét trong phân xử).
   - Các mã nhãn có nhiều bất đồng biên nhất theo bảng Top 10. Đây là danh sách ưu tiên rà soát, không phải kết luận về cặp nhãn bị nhầm lẫn.
