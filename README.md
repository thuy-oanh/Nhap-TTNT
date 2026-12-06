				ĐỒ ÁN MÔN HỌC TRÍ TUỆ NHÂN TẠO (COMP1314) – NHÓM 35 ĐỀ 04: SÀI GÒN - DI CHUYỂN XANH

1. Danh sách thành viên

Nguyễn Thành Công - 50.01.104.019 - Nhóm trưởng
Nguyễn Lê Thúy Oanh	- 50.01.104.114 - Thư ký
Lê Tấn Tài - 50.01.104.139
Nguyễn Huỳnh Bảo Châu - 50.01.104.018


2. Môi trường đã chạy thử
Ngôn ngữ lập trình: Python 3.11 (khuyến nghị để tương thích TensorFlow trong requirements.txt)
Framework web: Flask 3.1.3
Hệ điều hành: Windows 10/11 64-bit
Giao diện: HTML, CSS, JavaScript
Trình duyệt kiểm thử: Google Chrome (Trên laptop), Microsoft Edge (Trên laptop)
Lưu ý: Nên dùng Python 3.11 64-bit để các thư viện CNN cài đặt đúng phiên bản.

3. Cài đặt lần đầu (Windows)
Các bước sau dành cho lần đầu tải/giải nén dự án trên máy tính:
1. Cài Python 3.11 64-bit và chọn tùy chọn thêm Python vào PATH khi cài đặt.
2. Mở PowerShell tại thư mục gốc dự án (thư mục có README.md và requirements.txt). Nếu vừa tải file ZIP, hãy giải nén trước rồi mới mở PowerShell tại thư mục đó.
3. Kiểm tra Python Launcher:
	py -3.11 --version
4. Tạo và kích hoạt môi trường ảo:
	py -3.11 -m venv .venv
	.\.venv\Scripts\Activate.ps1
5. Cài các thư viện cần thiết:
	python -m pip install --upgrade pip
	python -m pip install -r requirements.txt
6. Chờ quá trình cài đặt hoàn tất; TensorFlow có thể tải khá nhiều dữ liệu. Kiểm tra nhanh:
	python -c "import flask, tensorflow, keras; print('Cài thư viện thành công')"

Nếu lệnh py không được nhận diện, cài lại Python 3.11 và bật Python Launcher/PATH. Nếu PowerShell báo không cho chạy Activate.ps1, có thể bỏ qua kích hoạt môi trường ảo và chạy các lệnh cài đặt/khởi động bằng .venv\Scripts\python.exe.

4. Cách chạy chương trình
4.0. Chạy website tích hợp “Di Chuyển Xanh”
Tại thư mục gốc dự án, bật môi trường ảo nếu chưa bật:
	.\.venv\Scripts\Activate.ps1
Sau đó khởi động Flask:
	python src\app\trangchu.py
Giữ cửa sổ PowerShell đang chạy và mở trình duyệt tại http://127.0.0.1:5000 (dùng http, không dùng https). Trang chủ có hai tab:
- Lộ trình: chọn điểm đi, điểm đến, giờ khởi hành và tiêu chí để xem tối đa 3 lộ trình trên bản đồ, cùng thời gian, số lần chuyển tuyến và chi phí. Giờ cao điểm được suy ra từ giờ khởi hành; ước lượng trễ xe buýt dùng dữ liệu Bayes với thời tiết giả định nắng.
- Biển báo: tải ảnh lên để xem và so sánh dự đoán của CNN tự thiết kế với MobileNetV2, gồm tên biển và độ tin cậy. Mô hình có macro-F1 cao hơn trong tập đánh giá được chọn làm kết quả đưa sang hệ chuyên gia; người dùng có thể xem lỗi/căn cứ xử phạt liên quan trong tình huống giả định. Kết quả chỉ mang tính tham khảo.
Dừng máy chủ bằng Ctrl+C.
4.1. Chạy kiểm thử tổng hợp ba chức năng
Tại thư mục gốc dự án, chạy:
	python demo.py
Chương trình thực hiện các nội dung kiểm tra tổng hợp:
- Thống kê dữ liệu đồ thị phục vụ tìm lộ trình.
- Kiểm tra việc ước lượng xác suất trễ bằng Naive Bayes.
- Đối chiếu thực nghiệm thuật toán UCS và A* theo ba tiêu chí được cài đặt trong chương trình đối với Chức năng 1.
- Chạy các nội dung suy diễn tiến và suy diễn lùi của Chức năng 2.
- Nạp hai mô hình CNN đã huấn luyện (models/), đánh giá trên data/sample/bienbao và in accuracy, precision, recall, F1, các cặp biển hay bị nhầm (Chức năng 3).
Kết quả hiển thị trên Terminal được dùng để theo dõi quá trình thực thi và làm minh chứng kiểm thử.
4.2. Chức năng 1 – Tìm lộ trình đa phương thức
	Bước 1. Tại thư mục gốc dự án, khởi động ứng dụng Flask:
	python src/search/N35.py
	Bước 2. Mở trình duyệt và truy cập:
http://127.0.0.1:5000
	Bước 3. Thực hiện kiểm thử trên giao diện:
- Chọn điểm xuất phát và điểm đến.
- Chọn các thông tin di chuyển theo những trường dữ liệu được cung cấp trên giao diện, chẳng hạn phương tiện, khung giờ và thời tiết.
- Nhấn nút tìm kiếm/tìm lộ trình.
- Quan sát lộ trình được đề xuất, thông tin các chặng và phần thông tin thời gian/chi phí hiển thị.
- Thay đổi đầu vào để kiểm tra các trường hợp khác nhau.
	Lưu ý: Tên trường và lựa chọn cụ thể phụ thuộc vào phiên bản giao diện đang có trong mã nguồn.
4.3. Chức năng 2 – Hệ chuyên gia luật giao thông
Có thể chạy Chức năng 2 bằng Terminal hoặc giao diện website.
	Cách 1. Chạy trên Terminal
Tại thư mục gốc dự án, chạy:
	python RULE.py
Chương trình hiển thị:
- Tổng số luật trong cơ sở tri thức.
- Thông tin tình huống giao thông.
- Kết quả suy diễn tiến.
- Kết quả suy diễn lùi.
- Kết luận và mức xử phạt tham khảo.
Theo nội dung triển khai hiện tại, cơ sở tri thức có 20 luật. Kết quả xử phạt chỉ mang tính tham khảo theo quy định được sử dụng trong đồ án; khi áp dụng thực tế cần đối chiếu văn bản pháp luật đang có hiệu lực.
	Cách 2. Chạy giao diện website
	Bước 1. Khởi động Flask:
		python src/rules/app.py
	Bước 2. Mở trình duyệt và truy cập:
http://127.0.0.1:5000
	Bước 3. Nhập/chọn thông tin tình huống theo các trường trên giao diện, thực hiện tra cứu và kiểm tra kết quả hệ chuyên gia trả về.
Lưu ý khi chạy hai website: Hai ứng dụng Flask có thể cùng sử dụng cổng 5000. Vì vậy, hãy dừng ứng dụng đang chạy trong Terminal (thường dùng Ctrl + C) trước khi khởi động ứng dụng còn lại. Sau đó truy cập lại http://127.0.0.1:5000.

4.4. Chức năng 3 – Nhận diện biển báo giao thông bằng CNN (TensorFlow/Keras)
Yêu cầu môi trường: Python 3.11 và TensorFlow 2.16 trở lên (Keras 3), đã khai báo trong requirements.txt. Các bước dưới đây chạy tại thư mục gốc dự án.
Chạy thử (không cần huấn luyện lại, dùng mô hình đã lưu trong models/):
	python demo.py
Phần "CHƯƠNG TRÌNH 3" in ra: thống kê dữ liệu mẫu, kết quả của hai mô hình trên data/sample/bienbao, kết quả trên toàn bộ tập test đã lưu trong models/metrics/, độ bền khi ảnh bị tối/mưa/nghiêng/che, và vài dự đoán mẫu kèm ý nghĩa biển.
Huấn luyện lại từ đầu (tùy chọn, cần dữ liệu đầy đủ trong data/bienbao/train, val, test):
	Bước 1. Cắt biển từ bộ dữ liệu YOLO: python src/model/chuan_bi_du_lieu.py yolo --nguon <thu_muc_du_lieu_tai_ve> --lop <danh sách lớp>
	Bước 2. Huấn luyện cả hai mô hình: python src/model/huan_luyen.py
	Bước 3. Tạo lại dữ liệu mẫu cho demo: python src/model/chuan_bi_du_lieu.py tao_mau --so_anh 6
Các file chính trong src/model/: mo_hinh.py (CNN tự thiết kế và MobileNetV2), tang_cuong.py (mô phỏng tối, mưa, nghiêng, che), huan_luyen.py, danh_gia.py, nhan_dien.py (dùng cho Chức năng 4).
Dùng trong Chức năng 4: from nhan_dien import NhanDienBienBao; NhanDienBienBao().du_doan(<ảnh>) trả về mã biển, tên biển, ý nghĩa, độ tin cậy và điều kiện đưa sang hệ luật của Chức năng 2.

5. Nguồn và mô tả dữ liệu
5.1. Chức năng 1 – Dữ liệu mạng lưới giao thông
Các tệp dữ liệu được sử dụng:
- data/sample/tram.csv: thông tin các ga/trạm trong mạng lưới giao thông.
- data/sample/tuyen.csv: thông tin tuyến và kết nối giữa các điểm.
- Mạng lưới được mô tả trong đồ án gồm 14 ga Metro số 1 (Bến Thành – Suối Tiên), các trạm xe buýt thuộc 8 tuyến xe buýt TP.HCM (tuyến 01, 03, 04, 06, 155, 156V, 158, 159) và các tuyến đi bộ kết nối.
Nguồn tham khảo thông tin tuyến và trạm xe buýt:
- Trung tâm Quản lý Giao thông công cộng TP.HCM: http://buyttphcm.com.vn/
Thông tin giá vé được sử dụng trong dữ liệu/mô hình:
- Xe buýt: khoảng 5.000–7.000 đồng/lượt tùy tuyến.
- Metro số 1: giá vé được tính theo chặng di chuyển trong mô hình.
Giá vé trong chương trình là dữ liệu phục vụ đồ án. Người dùng cần kiểm tra thông báo của đơn vị vận hành để biết giá vé thực tế tại thời điểm di chuyển.

5.2. Chức năng 1 – Dữ liệu ước lượng trễ xe buýt bằng Naive Bayes
Tệp dữ liệu:
- data/sample/dulieubayes.csv
Dữ liệu sử dụng các thuộc tính:
- Khung giờ: Bình thường, Cao điểm.
- Thời tiết: Nắng, Mưa.
- Tình trạng chuyến: dùng làm dữ liệu để ước lượng xác suất trễ.
Dữ liệu khung giờ Thấp điểm được mô phỏng bổ sung nhằm có thêm trường hợp phục vụ kiểm thử. Vì vậy, không nên xem toàn bộ dữ liệu trong tệp là dữ liệu lịch sử thực tế được thu thập từ đơn vị vận tải.

Giả định mô phỏng thời gian chờ thêm:

Thời gian chờ xe buýt cộng thêm được ước lượng theo công thức:
	Thời gian chờ thêm = P(Trễ | Khung giờ, Thời tiết) × 40 phút
Trong đó, xác suất trễ được ước lượng từ dữ liệu bằng phương pháp Naive Bayes; 40 phút là hệ số giả định dùng trong mô hình của đồ án, không phải thời gian trễ tối đa hay cam kết thời gian của đơn vị vận tải.
5.3. Chức năng 2 – Nguồn tra cứu văn bản pháp luật
Đồ án tham khảo văn bản pháp luật về xử phạt vi phạm hành chính trong lĩnh vực giao thông đường bộ, trọng tâm là Nghị định 168/2024/NĐ-CP quy định xử phạt vi phạm hành chính về trật tự, an toàn giao thông trong lĩnh vực giao thông đường bộ; trừ điểm, phục hồi điểm giấy phép lái xe.

Nguồn tra cứu:
- Nghị định 168/2024/NĐ-CP (Thư viện Pháp luật): https://thuvienphapluat.vn/van-ban/Giao-thong-Van-tai/Nghi-dinh-168-2024-ND-CP-xu-phat-vi-pham-hanh-chinh-an-toan-giao-thong-duong-bo-619502.aspx
- Cơ sở dữ liệu quốc gia về văn bản pháp luật: https://vbpl.vn/
- Cổng thông tin điện tử Chính phủ: https://vanban.chinhphu.vn/
Kết quả xử phạt do hệ chuyên gia đưa ra là kết quả tham khảo theo 20 luật và dữ liệu được xây dựng trong phạm vi đồ án. Khi sử dụng cho tình huống thực tế, cần kiểm tra văn bản, điều khoản và hiệu lực áp dụng tại thời điểm tra cứu.

5.4. Chức năng 3 – Dữ liệu ảnh biển báo
- Nguồn dữ liệu: Nhóm tự chụp thực tế tại TP.HCM và khoanh cắt sát vùng biển báo bằng công cụ src/model/cat_bien_thu_cong.py.
- Giấy phép: Dữ liệu nội bộ do nhóm tự thu thập phục vụ đồ án môn học (CC BY 4.0 cho mục đích học thuật).
- Số loại biển: 14 loại biển (I.407a, I.414a, I.414c, I.434a, P.115, P.127, P.130, R.122, R.301d, W.201b, W.210, W.211a, W.224, W.225 – đạt yêu cầu tối thiểu 10 loại). Số ảnh train/val/test: 21 ảnh train / 4 ảnh val / 14 ảnh test (tổng cộng 39 ảnh đã cắt sát biển).
- Dữ liệu gốc là ảnh chụp thực tế ngoài đường phố; nhóm cắt sát từng biển ra thư mục theo lớp bằng src/model/cat_bien_thu_cong.py, sau đó chia thành các tập train/val/test trong data/bienbao/ bằng src/model/chuan_bi_du_lieu.py (không trùng ảnh giữa các tập).
- Thư mục data/ngoai/ lưu toàn bộ 39 ảnh chụp thực tế đã cắt sát biển của nhóm để chạy kiểm thử ngoài qua src/model/danh_gia_anh_ngoai.py; data/sample/bienbao/ chứa 14 ảnh mẫu (mỗi lớp 1 ảnh) đủ để chạy demo.py; data/bienbao/ (tập chia train/val/test khi huấn luyện) không nộp kèm mã nguồn để giữ gọn dung lượng và có thể tái tạo trực tiếp từ data/ngoai/ bằng lệnh: python src/model/chuan_bi_du_lieu.py chia --nguon data/ngoai.
- Ảnh mô phỏng điều kiện thật (tối, mưa, nghiêng, bị che) được sinh tự động khi huấn luyện bởi src/model/tang_cuong.py; đây là ảnh mô phỏng, không phải ảnh chụp thật trong điều kiện đó.
- Tên và ý nghĩa biển trong src/model/thong_tin_bien.py tham khảo QCVN 41:2024/BGTVT và công cụ tra cứu biển báo giao thông đường bộ (https://dulieuphapluat.vn/cong-cu/tra-cuu-bien-bao-giao-thong.html); kết quả nhận diện chỉ mang tính tham khảo.

6. Ghi chú kiểm thử
- Chạy lệnh từ thư mục gốc dự án để các đường dẫn tương đối đến mã nguồn và dữ liệu được phân giải đúng.
- Khi kiểm thử website, cần bảo đảm Terminal vẫn đang chạy ứng dụng Flask tương ứng.
- Nên kiểm thử nhiều tổ hợp điểm đi/đến, phương tiện, khung giờ và thời tiết đối với Chức năng 1.
- Đối với Chức năng 2, nên kiểm thử các tình huống đầu vào khác nhau và đối chiếu kết quả suy diễn tiến, suy diễn lùi.
- Ảnh minh chứng giao diện cần được đối chiếu với phiên bản mã nguồn và dữ liệu tại thời điểm chụp. Nếu ảnh cũ thể hiện trường hợp “Không có thấp điểm” nhưng dữ liệu đã được bổ sung sau đó, cần ghi rõ đây là ảnh chụp ở phiên bản trước khi cập nhật dữ liệu.




