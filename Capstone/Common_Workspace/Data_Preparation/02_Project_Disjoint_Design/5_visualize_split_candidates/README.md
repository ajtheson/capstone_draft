# Trực quan hóa các ứng viên chia dữ liệu

## Chạy

Python 3.11 trở lên. Mở terminal tại folder này:

```powershell
python -m pip install -r requirements.txt
python -B -X utf8 .\plot_split_metrics.py
```

## Input và output

- `input/split_metrics.csv`: bảng chỉ số toàn nhóm test.
- `output/text_distance_overview.png`: ba ô biểu đồ OOV, TF-IDF cosine và SBERT cosine, cùng thứ tự ID ứng viên. Phần trăm cạnh ID là tỷ lệ requirement test trên toàn dataset.
- `output/text_distance_tradeoff.png`: mỗi điểm là một ứng viên; trục ngang OOV, trục dọc SBERT cosine, màu biểu thị TF-IDF cosine. Các điểm có cùng kích thước.

OOV cao hơn và cosine thấp hơn thể hiện khác biệt lớn hơn theo phép đo tương ứng. Trong hình scatter, phía phải có OOV cao hơn, phía dưới có SBERT cosine thấp hơn và màu tối hơn có TF-IDF cosine thấp hơn.

Các trục hiển thị phạm vi quan sát với khoảng đệm để đọc được các giá trị gần nhau. Đọc chênh lệch bằng số trên trục và cạnh điểm; không xem khoảng cách hiển thị giữa các ô biểu đồ là cùng một thang đo. Hai hình không chuẩn hóa min–max, không gộp điểm hoặc xếp hạng ứng viên. Chỉ số khác biệt văn bản chưa phải hiệu năng mô hình.

Hai hình dùng bảng toàn nhóm. Bảng theo dự án và JSD được giữ ở phần đo chỉ số để đọc bổ sung khi cân nhắc ứng viên.

Ảnh mặc định 300 DPI. Có thể đổi bằng `--dpi 220` hoặc chọn folder đầu ra bằng `--output .\figures`. Chạy lại ghi đè hai ảnh đầu ra.