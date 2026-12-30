# HƯỚNG DẪN GÁN NHÃN FR / NFR

---

## 1. BA QUY TẮC VÀNG BẮT BUỘC

1. **GÁN NHÃN ĐẾN TẦNG SÂU NHẤT MÀ BẠN CHẮC CHẮN:** Chọn mã lá cấp 3 nếu đủ chắc chắn (ví dụ: `1.1.1` hoặc `2.1.1`). Nếu chưa chắc chắn ở tầng sâu hơn, được phép dừng ở mã cha cấp 1 hoặc cấp 2 (ví dụ: `1`, `1.1`); không bắt buộc chọn mã lá.
2. **CÓ NHÃN LÀ PHẢI CÓ BẰNG CHỨNG:** Ghi các từ hoặc cụm từ rút gọn đủ thể hiện căn cứ gán nhãn từ nội dung câu; không bắt buộc trích nguyên văn liên tục. Không suy diễn "chắc hệ thống phải có tính năng này".
3. **ĐA NHÃN KHI CÓ NHIỀU NGHĨA VỤ:** Một câu có thể mang nhiều nhãn (cả FR và NFR), phân cách bằng dấu phẩy (ví dụ: `1.2.2,2.1.1`).

* **Phân biệt nhanh FR vs NFR:**
  - **FR (Hệ thống làm gì?):** Hành vi, tính năng, xử lý dữ liệu, giao diện, lưu trữ, gửi nhận.
  - **NFR (Chất lượng/Ràng buộc thế nào?):** Nhanh/chậm (thời gian), bảo mật, chịu lỗi, dễ học, dung lượng RAM, tương thích.

* **Trường hợp đặc biệt:**
  - **Không phải yêu cầu** (câu giới thiệu, bình luận, tiêu đề): ghi `0`.
  - **Quá mơ hồ / Không hiểu được:** ghi `0`.

---

## 2. QUY TRÌNH 3 BƯỚC GÁN NHÃN 1 CÂU

```
[Bước 1: Đọc câu gốc] ──> [Bước 2: Tra cứu Cây 48 nhãn] ──> [Bước 3: Ghi kết quả vào file Excel]
 (Gạch chân từ khóa)      (Áp dụng bảng phân biệt)           (id, text, label, evidence)
```

1. **Bước 1 (Đọc & Gạch chân):** Đọc nguyên văn câu, xác định các vế hành động hoặc tiêu chí chất lượng.
2. **Bước 2 (Tra cứu & Chọn mã lá):** Tra bảng Mục 3 và Mục 4 dưới đây để chọn mã lá phù hợp nhất.
3. **Bước 3 (Ghi kết quả):** Giữ nguyên `id` và `text`. Người gán nhãn điền mã nhãn vào `label` và các từ/cụm từ rút gọn làm bằng chứng vào `evidence`.

---

## 3. BẢNG TRA CỨU NHANH 48 NHÃN LÁ (CHEATSHEET)

### A. Nhánh FR: Functional Requirements (20 nhãn lá)

| Mã lá | Tên tiếng Anh | Ý nghĩa vắn tắt | Dấu hiệu / Từ khóa nhận biết |
| :---: | :--- | :--- | :--- |
| **1.1.1** | Input validation | Kiểm tra hợp lệ dữ liệu vào | Định dạng, số dương, bắt buộc nhập, regex, độ dài chuỗi |
| **1.1.2** | Operational sequencing | Trình tự thao tác nghiệp vụ | Phải làm bước A *trước khi* bước B; điều kiện tiên quyết |
| **1.1.3** | Error handling | Xử lý khi có lỗi xảy ra | Khi lỗi thì: dừng xử lý, hiển thị mã lỗi, thử lại |
| **1.1.4** | Parameter effects | Hành vi đổi theo cấu hình | Bật/tắt cờ cấu hình (flag, parameter) làm đổi kết quả |
| **1.1.5** | Input–output computation | Tính toán / biến đổi đầu ra | Tính tổng tiền, công thức thuế, quy đổi tiền tệ, lọc kết quả |
| **1.2.1** | System interfaces | Giao diện hệ thống lớn | Giao tiếp với hệ thống ERP, Core Banking, cổng thanh toán |
| **1.2.2** | User interfaces | Tương tác giao diện người dùng | Màn hình hiển thị, nút bấm, bảng danh sách, thanh menu, form |
| **1.2.3** | Hardware interfaces | Giao tiếp thiết bị phần cứng | Máy quét mã vạch, máy in hóa đơn, cảm biến sensor, GPS |
| **1.2.4** | Software interfaces | Giao diện phần mềm / Thư viện | Gọi REST API, thư viện SDK bên thứ ba, web service |
| **1.2.5** | Communication interfaces | Giao thức truyền thông mạng | Gửi nhận qua HTTP/HTTPS, MQTT, TCP/IP, WebSocket |
| **1.3.1** | System operations | Vận hành hệ thống chung | Khởi động, tắt hệ thống, chạy tác vụ định kỳ tự động (cronjob) |
| **1.3.2** | Modes and states | Chế độ và trạng thái hệ thống | Chế độ bảo trì, chế độ ngoại tuyến (offline), trạng thái chờ |
| **1.4.1** | Information management | Quản lý thông tin chung | Lưu trữ hồ sơ, ghi log lịch sử, sao lưu (backup), xuất báo cáo |
| **1.4.2** | Database management | Quản lý CSDL chuyên sâu | Ràng buộc khóa ngoại, câu lệnh SQL, index, transaction ACID |
| **1.5.1** | Verification methods | Phương pháp kiểm thử/nghiệm thu | Yêu cầu phải được kiểm chứng bằng test tải, kiểm tra thực địa |
| **1.5.2** | Verification traceability | Truy vết yêu cầu | Yêu cầu phải liên kết với test case và kết quả nghiệm thu |
| **1.6.1** | Deployment | Triển khai đưa vào vận hành | Quy trình phát hành, đưa lên server staging/production |
| **1.6.2** | Sustainment support | Tài liệu & hỗ trợ vòng đời | Cung cấp tài liệu HDSD, tài liệu bảo trì cho quản trị viên |
| **1.6.3** | Packaging & transportation | Đóng gói và vận chuyển | Đóng gói đĩa cài đặt, đóng thùng thiết bị bàn giao |
| **1.6.4** | Retirement | Ngừng sử dụng / Huỷ bỏ | Quy trình tắt hẳn hệ thống cũ, hủy hoặc di chuyển dữ liệu |

---

### B. Nhánh NFR: Non-Functional Requirements (28 nhãn lá)

| Mã lá | Tên tiếng Anh | Ý nghĩa vắn tắt | Dấu hiệu / Từ khóa nhận biết |
| :---: | :--- | :--- | :--- |
| **2.1.1** | Time behavior | Thời gian xử lý / Chu kỳ | Phản hồi trong vòng X giây/mili-giây, chu kỳ mỗi 60 giây |
| **2.1.2** | Resource utilization | Mức tiêu thụ tài nguyên | Dùng tối đa 500 MB RAM, chiếm dưới 10% CPU, dung lượng đĩa |
| **2.1.3** | Capacity | Năng lực tải tối đa | Chịu tải 10,000 người dùng đồng thời, lưu 1 triệu bản ghi |
| **2.2.1** | Co-existence | Cùng tồn tại trên môi trường | Chạy chung máy chủ với ứng dụng khác mà không gây xung đột |
| **2.2.2** | Interoperability | Khả năng liên thông dữ liệu | Bên đối tác đọc và hiểu trực tiếp dữ liệu mà không cần sửa đổi |
| **2.3.1** | Appropriateness recognizability | Nhận biết sự phù hợp | Người dùng mở ra là nhận biết ngay phần mềm dùng để làm gì |
| **2.3.2** | Learnability | Dễ học sử dụng | Người dùng mới tự dùng được sau 15 phút đọc tài liệu |
| **2.3.3** | Operability | Dễ thao tác / Kiểm soát | Thao tác thuận tiện, có thể hủy lệnh, tùy biến phím tắt |
| **2.3.4** | User error protection | Ngăn ngừa người dùng bấm nhầm | Hỏi xác nhận trước khi xóa, vô hiệu nút Gửi khi dữ liệu rỗng |
| **2.3.5** | UI aesthetics | Thẩm mỹ giao diện | Màu sắc xanh–trắng hài hòa, font chữ đẹp, bố cục chuẩn |
| **2.3.6** | Accessibility | Khả năng tiếp cận người khuyết tật | Hỗ trợ đọc màn hình cho người khiếm thị, phông chữ to |
| **2.4.1** | Maturity | Mức độ ổn định vận hành | Tỷ lệ lỗi dưới 1 lần/tháng trong điều kiện bình thường |
| **2.4.2** | Availability | Tính sẵn sàng hoạt động | Uptime 99.9%, hệ thống hoạt động 24/7 |
| **2.4.3** | Fault tolerance | Khả năng chịu lỗi sự cố | Một server chết thì hệ thống vẫn tiếp tục chạy bình thường |
| **2.4.4** | Recoverability | Khả năng phục hồi sau sự cố | Khôi phục lại trạng thái dữ liệu trong vòng 30 phút sau khi sập |
| **2.5.1** | Confidentiality | Tính bí mật / Phân quyền đọc | Chỉ người có quyền mới được xem, mã hóa dữ liệu nhạy cảm |
| **2.5.2** | Integrity | Toàn vẹn bảo mật | Ngăn chặn và phát hiện chỉnh sửa dữ liệu trái phép (tamper) |
| **2.5.3** | Non-repudiation | Chống chối bỏ | Chữ ký số, chứng cứ pháp lý xác nhận người gửi không thể phủ nhận |
| **2.5.4** | Accountability | Quy trách nhiệm hành động | Gắn từng hành động với tài khoản cụ thể (ai đã làm gì vào lúc nào) |
| **2.5.5** | Authenticity | Tính xác thực danh tính | Đăng nhập tài khoản/mật khẩu, xác thực 2 yếu tố (2FA), OTP |
| **2.6.1** | Modularity | Tính mô-đun | Thiết kế các khối độc lập, sửa khối A không ảnh hưởng khối B |
| **2.6.2** | Reusability | Tái sử dụng mã nguồn | Module có thể dùng lại cho các dự án phần mềm khác |
| **2.6.3** | Analysability | Dễ phân tích chẩn đoán | Hệ thống xuất log chi tiết giúp lập trình viên tìm nguyên nhân lỗi |
| **2.6.4** | Modifiability | Dễ sửa đổi / Nâng cấp | Thêm chức năng mới mà không làm suy giảm chất lượng hiện tại |
| **2.6.5** | Testability | Dễ kiểm thử tự động | Cung cấp mock API, mock data để chạy unit test tự động |
| **2.7.1** | Adaptability | Khả năng thích nghi môi trường | Chạy tốt trên cả Windows, Linux và macOS |
| **2.7.2** | Installability | Dễ cài đặt / Gỡ bỏ | Cài đặt phần mềm xong trong 3 bước, thời gian dưới 5 phút |
| **2.7.3** | Replaceability | Khả năng thay thế | Có thể thay thế trọn gói cho phần mềm cũ cùng loại |

---
