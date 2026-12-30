# Phương pháp thiết kế bộ chia dữ liệu theo dự án

> Bản thảo tiếng Việt — bản rút gọn.

Nghiên cứu sử dụng phép chia dữ liệu theo dự án, trong đó toàn bộ yêu cầu của một dự án được phân vào cùng một tập huấn luyện, xác thực hoặc kiểm tra. Thiết kế này cho phép đánh giá trên các dự án không xuất hiện trong tập huấn luyện, đồng thời kiểm soát sự trùng lặp dự án giữa các tập. Tính hợp lệ của bộ chia được xác định theo quy mô dữ liệu và mức hỗ trợ tối thiểu của từng nhãn. Hỗ trợ được tính từ các nhãn đã chú giải và tổ tiên của chúng, với mỗi yêu cầu chỉ đóng góp một lần cho mỗi mã. Những yêu cầu chỉ được chú giải đến cấp cha vẫn giữ nguyên mức chi tiết đó để tránh bổ sung thông tin nhãn chưa được xác nhận.

Độ chi tiết của taxonomy được điều chỉnh theo khả năng duy trì hỗ trợ nhãn khi chia nguyên dự án. Các mã không có mẫu được loại khỏi phạm vi thực nghiệm; những nhãn thiếu hỗ trợ hoặc tạo ra các điều kiện phân bổ không tương thích được nâng lên tổ tiên. Các phương án được so sánh dựa trên mức chi tiết còn giữ được ở từng nhánh và khả năng tạo bộ chia hợp lệ. Những nhánh chỉ còn một nhãn con được quan sát cũng được gộp khi cha và con có cùng tập yêu cầu hỗ trợ. Cách điều chỉnh này giữ lại toàn bộ yêu cầu và cấu trúc phân cấp ở mức có thể sử dụng trong thực nghiệm. Nội dung văn bản và quan hệ giữa yêu cầu với dự án được giữ nguyên trong suốt quá trình ánh xạ nhãn.

Các phân hoạch được xây dựng bằng tìm kiếm có ràng buộc trên tập dự án. Toàn bộ tổ hợp nhóm kiểm tra trong phạm vi quy định được duyệt và lọc theo tỷ lệ yêu cầu, sau đó kiểm tra khả năng phân chia các dự án còn lại. Kiểm tra hỗ trợ riêng từng nhãn được kết hợp với tìm kiếm nhị phân có cắt nhánh để xác nhận rằng cùng một phân hoạch thỏa mãn toàn bộ nhãn. Với mỗi nhóm kiểm tra khả thi, tập xác thực được chọn sao cho số yêu cầu gần nhất với tỷ lệ mục tiêu trên phần dữ liệu phát triển, trong khi vẫn đáp ứng hỗ trợ nhãn. Quy tắc này ưu tiên tính rời nhau theo dự án và độ bao phủ nhãn khi tỷ lệ mục tiêu không thể đạt chính xác.

Việc lựa chọn các khía cạnh đo lường xuất phát từ các vấn đề và cách biểu diễn yêu cầu được xác định qua tổng quan tài liệu. AlDhafer và cộng sự (2022) chỉ ra vấn đề từ xuất hiện trong tập kiểm tra nhưng chưa được quan sát khi huấn luyện đối với biểu diễn theo chuỗi từ [1]. Saleem và cộng sự (2024) khảo sát TF-IDF như một cách biểu diễn đặc trưng từ vựng trong phân loại yêu cầu đa nhãn [2]. Về biểu diễn ngữ nghĩa, Nguyen Van và Ahmed (2026) sử dụng SBERT làm bộ mã hóa câu cho phân loại phân cấp [3], còn Aldhafer và cộng sự (2026) dùng cosine giữa các BERT embedding để lọc câu tăng cường theo mức tương đồng với yêu cầu gốc [4]. Các căn cứ này dẫn đến việc xem xét ba khía cạnh: độ bao phủ từ vựng, sự tương đồng từ vựng có trọng số và sự tương đồng ngữ nghĩa. Vai trò của chúng trong các nghiên cứu được tổng quan khác nhau: OOV được nêu như một vấn đề, TF-IDF và SBERT được dùng để biểu diễn, còn cosine được dùng để so sánh câu.

Từ các căn cứ trong tổng quan, tài liệu phương pháp bổ sung được sử dụng để xác định cách đo giữa các tập dữ liệu. McClosky và cộng sự (2010) cung cấp cách sử dụng tỷ lệ từ chưa được quan sát theo lượt token như một đặc trưng khác biệt miền [5]. Wang và cộng sự (2022) sử dụng TF-IDF cosine để so sánh corpus trong lựa chọn miền nguồn [6], trong khi Ding và cộng sự (2025) so sánh các miền bằng cosine giữa các tâm embedding [7]. Những công trình này hỗ trợ chuyển các khía cạnh đã nhận diện thành phép đo giữa tập huấn luyện và tập kiểm tra. Việc áp dụng đồng thời các phép đo cho thiết kế bộ chia yêu cầu là phần điều chỉnh của nghiên cứu hiện tại.

Trong triển khai, OOV đếm các lượt token kiểm tra chưa xuất hiện trong từ vựng huấn luyện. TF-IDF được tính cho từng yêu cầu rồi lấy trung bình các vector đã chuẩn hóa để tạo tâm của tập; cách tổng hợp này khác với việc Wang và cộng sự biểu diễn mỗi corpus như một tài liệu. Quy ước trọng số sử dụng TF dưới tuyến tính, IDF có làm trơn và chuẩn hóa L2 [8]. Phép so sánh tâm embedding được áp dụng với bộ mã hóa câu tiền huấn luyện cố định thuộc hệ Sentence-BERT [9], trong đó các vector yêu cầu được chuẩn hóa trước khi lấy trung bình. Từ vựng, IDF và tâm tham chiếu chỉ được xác định từ tập huấn luyện, còn tập xác thực được giữ riêng.

Phân bố chú giải nhãn được phân tích riêng bằng Jensen–Shannon divergence [10] để bổ sung cho các phép đo văn bản. Với mỗi mã, tỷ lệ yêu cầu có ghi nhận nhãn sau mở rộng tổ tiên được so sánh giữa hai tập, rồi lấy trung bình theo từng cấp của taxonomy. Chỉ số này được diễn giải theo tần suất chú giải quan sát được, vì việc một nhãn con không được ghi nhận chưa xác nhận nhãn đó là âm khi yêu cầu chỉ có chú giải ở cấp cha. Các thống kê theo nhãn và theo từng dự án được dùng để mô tả đặc điểm bộ chia; việc tổng hợp điểm lựa chọn dựa trên ba chỉ số văn bản.

Ba chỉ số văn bản được đưa về cùng chiều diễn giải bằng chuẩn hóa min–max trên toàn bộ tập ứng viên [11], với điểm cao hơn biểu thị khác biệt lớn hơn. Hai cosine được đảo chiều, còn OOV giữ chiều tăng. Trọng số được xác định bằng CRITIC, kết hợp độ phân tán của từng tiêu chí với mức xung đột giữa các tiêu chí thông qua tương quan Pearson [12–13]. Cách xác định này sử dụng đặc điểm của ma trận ứng viên để tính trọng số tổng hợp. Các giá trị gốc được giữ để đối chiếu, và cả mốc chuẩn hóa lẫn trọng số đều được cố định trước khi xếp hạng tập ứng viên rút gọn.

Lựa chọn đa tiêu chí được thực hiện bằng cách kết hợp sàng lọc Pareto và tổng có trọng số. Các ứng viên bị trội bị loại khi tồn tại một phương án khác có điểm không thấp hơn ở mọi tiêu chí và cao hơn ở ít nhất một tiêu chí; những phương án còn sự đánh đổi được giữ để xếp hạng [14]. Điểm tổng hợp được tính bằng trọng số CRITIC, đồng thời đối chiếu với cấu hình trọng số bằng nhau để xem xét sự thay đổi thứ hạng [15]. Thiết kế này xác định các bộ chia có mức khác biệt văn bản tổng hợp cao trong tập ứng viên hợp lệ. Việc xếp hạng sử dụng đặc điểm của dữ liệu kiểm tra và không dựa trên điểm dự đoán của mô hình; quan hệ giữa mức khác biệt này với hiệu năng phân loại được dành cho giai đoạn đánh giá thực nghiệm.

## Tài liệu tham khảo

[1] AlDhafer, O., Ahmad, I., & Mahmood, S. (2022). *An end-to-end deep learning system for requirements classification using recurrent neural networks*. Information and Software Technology, 147, 106877. [DOI: 10.1016/j.infsof.2022.106877](https://doi.org/10.1016/j.infsof.2022.106877).

[2] Saleem, S., Asim, M. N., Van Elst, L., Junker, M., & Dengel, A. (2024). *MLR-predictor: a versatile and efficient computational framework for multi-label requirements classification*. Frontiers in Artificial Intelligence, 7, 1481581. [DOI: 10.3389/frai.2024.1481581](https://doi.org/10.3389/frai.2024.1481581).

[3] Nguyen Van, N., & Ahmed, M. (2026). *Evaluating robustness of hierarchical and multi-label requirements classification: Effects of data partitioning and supervision design*. Information and Software Technology, 198, 108212. [DOI: 10.1016/j.infsof.2026.108212](https://doi.org/10.1016/j.infsof.2026.108212).

[4] Aldhafer, O. Q., Alsadiq, H. A., & Alshaboti, M. (2026). *Adaptive Data Augmentation Techniques for Software Requirements Classification Using Deep Learning*. IEEE Access, 14, 43841–43854. [DOI: 10.1109/ACCESS.2026.3673382](https://doi.org/10.1109/ACCESS.2026.3673382).

[5] McClosky, D., Charniak, E., & Johnson, M. (2010). *Automatic Domain Adaptation for Parsing*. Proceedings of NAACL-HLT, 28–36. [Bài báo; mục 3.1 về đặc trưng UNKWORDS](https://aclanthology.org/N10-1004/).

[6] Wang, Z., Wang, H., Kwan, W.-C., & Wong, K.-F. (2022). *Prior Omission of Dissimilar Source Domain(s) for Cost-Effective Few-Shot Learning*. [Bài báo; phần TF-IDF Similarity](https://aclanthology.org/2022.icnlsp-1.4/).

[7] Ding, Z., Wei, W., & Fan, C. (2025). *Selecting and Merging: Towards Adaptable and Scalable Named Entity Recognition with Large Language Models*. Proceedings of ACL (Volume 1: Long Papers), 9869–9886. [Bài báo; mục 3.2 về lựa chọn theo tương đồng miền](https://aclanthology.org/2025.acl-long.487/).

[8] scikit-learn developers. *TfidfTransformer*. [Tài liệu về TF dưới tuyến tính, IDF làm trơn và chuẩn hóa L2](https://scikit-learn.org/stable/modules/generated/sklearn.feature_extraction.text.TfidfTransformer.html).

[9] Reimers, N., & Gurevych, I. (2019). *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks*. Proceedings of EMNLP-IJCNLP, 3982–3992. [Bài báo](https://aclanthology.org/D19-1410/).

[10] Lin, J. (1991). *Divergence measures based on the Shannon entropy*. IEEE Transactions on Information Theory, 37(1), 145–151. [Bản toàn văn](https://www.cise.ufl.edu/~anand/sp06/jensen-shannon.pdf).

[11] scikit-learn developers. *MinMaxScaler*. [Công thức chuẩn hóa min–max](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.MinMaxScaler.html).

[12] Diakoulaki, D., Mavrotas, G., & Papayannakis, L. (1995). *Determining objective weights in multiple criteria problems: The CRITIC method*. Computers & Operations Research, 22(7), 763–770. [DOI: 10.1016/0305-0548(94)00059-H](https://doi.org/10.1016/0305-0548(94)00059-H).

[13] pymcdm developers. *Objective weights*, tài liệu phiên bản 1.3.0. [Công thức CRITIC](https://pymcdm.readthedocs.io/en/v1.3.0/modules/objective_weights.html#critic-method).

[14] Blank, J. *Multi-Criteria Decision Making*. Tài liệu pymoo. [Lựa chọn đa tiêu chí trên tập phương án Pareto](https://pymoo.org/mcdm/index.html).

[15] pymoo developers. *Decomposition: Weighted Sum*. [Phương pháp tổng có trọng số](https://pymoo.org/misc/decomposition.html#weighted-sum).
