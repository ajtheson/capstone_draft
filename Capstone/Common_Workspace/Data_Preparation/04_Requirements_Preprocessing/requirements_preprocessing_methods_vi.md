# Tiền xử lý văn bản yêu cầu

> Bản thảo tiếng Việt.

Một quy trình tiền xử lý thống nhất được áp dụng cho dataset chính và PROMISE trước khi đưa văn bản vào mô hình. Các bước chuẩn hóa và lemmatization được kế thừa từ nghiên cứu của Nguyen Van và Ahmed [1], sau đó điều chỉnh dựa trên việc kiểm tra nội dung yêu cầu. Văn bản được chuyển sang chữ thường, lọc ký tự và chuẩn hóa khoảng trắng; các thuật ngữ, cụm từ, biến thể chính tả, từ viết tắt và biểu thức đơn vị được đưa về dạng thống nhất. Những mẫu câu khuôn đã xác định được loại bỏ trước khi áp dụng lemmatization nhằm giảm khác biệt hình thái giữa các từ. Các quy tắc được áp dụng như nhau cho cả hai bộ dữ liệu, không ước lượng từ vựng hoặc tham số từ tập đánh giá ngoài.

Các điều chỉnh tập trung vào việc hạn chế mất thông tin có ý nghĩa đối với yêu cầu phần mềm. Quy trình không áp dụng bước loại stopwords, vì những từ biểu thị phủ định, điều kiện, giới hạn hoặc quan hệ sở hữu có thể ảnh hưởng đến cách hiểu yêu cầu. Quyết định này dựa trên kiểm tra dữ liệu, trong đó việc bỏ từ đã làm mất sự phân biệt giữa một số thao tác và giới hạn truy cập. Các tag gợi ý nhóm phân loại cũng không được bổ sung vào đầu vào, nhằm tránh đưa thêm tín hiệu thủ công gần với nhãn đích. Lemmatization được giữ lại cùng một danh sách ngoại lệ cố định cho các từ có thể bị biến đổi không phù hợp. Những điều chỉnh này được áp dụng thống nhất, không dựa trên nhãn của từng yêu cầu hoặc kết quả dự đoán để thay đổi cách xử lý.

Sau tiền xử lý, dữ liệu được kiểm tra về tính hợp lệ của nhãn và tình trạng văn bản rỗng. Văn bản gốc, mã yêu cầu, mã dự án và tập nhãn được lưu cùng văn bản đã xử lý để duy trì khả năng truy vết; số từ trước và sau xử lý được ghi nhận cho việc khảo sát độ dài yêu cầu. Đối với PROMISE, các cặp trùng đã được xác nhận về nội dung và nhãn được giữ một bản theo các quyết định đã ghi nhận, nhằm tránh tính lặp cùng một yêu cầu trong đánh giá ngoài. Dataset chính tiếp tục được sử dụng để chuẩn bị các điều kiện phân chia thực nghiệm, còn PROMISE được giữ riêng làm tập đánh giá ngoài dùng chung.

## Tài liệu tham khảo

[1] Nguyen Van, N., & Ahmed, M. (2026). *Evaluating robustness of hierarchical and multi-label requirements classification: Effects of data partitioning and supervision design*. Information and Software Technology, 198, 108212. [DOI: 10.1016/j.infsof.2026.108212](https://doi.org/10.1016/j.infsof.2026.108212).
