				ĐỒ ÁN MÔN HỌC TRÍ TUỆ NHÂN TẠO (COMP1314) – NHÓM 35 ĐỀ 04: SÀI GÒN - DI CHUYỂN XANH

1. Danh sách thành viên

Nguyễn Thành Công - 50.01.104.019 - Nhóm trưởng
Nguyễn Lê Thúy Oanh	- 50.01.104.114 - Thư ký
Lê Tấn Tài - 50.01.104.139
Nguyễn Huỳnh Bảo Châu - 50.01.104.018


2. Môi trường đã chạy thử
Ngôn ngữ lập trình: 3.14.7
Framework web: Flask 3.1.3
Hệ điều hành: Windows 10/11 64-bit
Giao diện: HTML, CSS, JavaScript
Trình duyệt kiểm thử: Google Chrome (Trên laptop), Microsoft Edge (Trên laptop)
Lưu ý: Đây là thông tin môi trường được ghi nhận khi chạy thử dự án. Nếu máy sử dụng phiên bản Python hoặc Flask khác, cần kiểm tra khả năng tương thích trước khi thực hiện kiểm thử.

3. Cài đặt môi trường
Mở Terminal tại thư mục gốc của dự án (Nhom35_De04).
Cài đặt các thư viện được khai báo trong requirements.txt:
	python -m pip install -r requirements.txt

Kiểm tra phiên bản Python và Flask:
	python --version
	python -m pip show Flask

Nếu chưa cài đặt Flask hoặc lệnh cài đặt ở trên báo thiếu thư viện, kiểm tra nội dung requirements.txt và thực hiện lại lệnh cài đặt.

4. Cách chạy chương trình
4.1. Chạy kiểm thử tổng hợp hai chức năng
Tại thư mục gốc dự án, chạy:
	python demo.py
Chương trình thực hiện các nội dung kiểm tra tổng hợp:
- Thống kê dữ liệu đồ thị phục vụ tìm lộ trình.
- Kiểm tra việc ước lượng xác suất trễ bằng Naive Bayes.
- Đối chiếu thực nghiệm thuật toán UCS và A* theo ba tiêu chí được cài đặt trong chương trình đối với Chức năng 1.
- Chạy các nội dung suy diễn tiến và suy diễn lùi của Chức năng 2.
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

5. Nguồn và mô tả dữ liệu
5.1. Chức năng 1 – Dữ liệu mạng lưới giao thông
Các tệp dữ liệu được sử dụng:
- data/sample/tram.csv: thông tin các ga/trạm trong mạng lưới giao thông.
- data/sample/tuyen.csv: thông tin tuyến và kết nối giữa các điểm.
- Mạng lưới được mô tả trong đồ án gồm 14 ga Metro số 1 (Bến Thành – Suối Tiên), 21 trạm xe buýt thuộc 4 tuyến xe buýt TP.HCM (tuyến 01, 03, 04, 06) và các tuyến đi bộ kết nối.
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
- Khung giờ: Thấp điểm, Bình thường, Cao điểm.
- Thời tiết: Nắng, Mưa.
- Tình trạng chuyến: dùng làm dữ liệu để ước lượng xác suất trễ.
Dữ liệu khung giờ Thấp điểm được mô phỏng bổ sung nhằm có thêm trường hợp phục vụ kiểm thử. Vì vậy, không nên xem toàn bộ dữ liệu trong tệp là dữ liệu lịch sử thực tế được thu thập từ đơn vị vận tải.

Giả định mô phỏng thời gian chờ thêm:

Thời gian chờ xe buýt cộng thêm được ước lượng theo công thức:
	Thời gian chờ thêm = P(Trễ | Khung giờ, Thời tiết) × 40 phút
Trong đó, xác suất trễ được ước lượng từ dữ liệu bằng phương pháp Naive Bayes; 40 phút là hệ số giả định dùng trong mô hình của đồ án, không phải thời gian trễ tối đa hay cam kết thời gian của đơn vị vận tải.
5.3. Chức năng 2 – Nguồn tra cứu văn bản pháp luật
Đồ án tham khảo văn bản pháp luật về xử phạt vi phạm hành chính trong lĩnh vực giao thông, trong đó có Nghị định 168/2024/NĐ-CP.

Nguồn tra cứu:
- Cơ sở dữ liệu quốc gia về văn bản pháp luật: https://vbpl.vn/
- Cổng thông tin điện tử Chính phủ: https://vanban.chinhphu.vn/
Kết quả xử phạt do hệ chuyên gia đưa ra là kết quả tham khảo theo các luật và dữ liệu được xây dựng trong phạm vi đồ án. Khi sử dụng cho tình huống thực tế, cần kiểm tra văn bản, điều khoản và hiệu lực áp dụng tại thời điểm tra cứu.
6. Ghi chú kiểm thử
- Chạy lệnh từ thư mục gốc dự án để các đường dẫn tương đối đến mã nguồn và dữ liệu được phân giải đúng.
- Khi kiểm thử website, cần bảo đảm Terminal vẫn đang chạy ứng dụng Flask tương ứng.
- Nên kiểm thử nhiều tổ hợp điểm đi/đến, phương tiện, khung giờ và thời tiết đối với Chức năng 1.
- Đối với Chức năng 2, nên kiểm thử các tình huống đầu vào khác nhau và đối chiếu kết quả suy diễn tiến, suy diễn lùi.
- Ảnh minh chứng giao diện cần được đối chiếu với phiên bản mã nguồn và dữ liệu tại thời điểm chụp. Nếu ảnh cũ thể hiện trường hợp “Không có thấp điểm” nhưng dữ liệu đã được bổ sung sau đó, cần ghi rõ đây là ảnh chụp ở phiên bản trước khi cập nhật dữ liệu.




