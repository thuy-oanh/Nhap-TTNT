# Chức năng 3 - thông tin từng loại biển báo (tên, ý nghĩa) để Chức năng 4 hiển thị.
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
#
# Nguồn: "nguon" = "excel_nhom" là ý nghĩa lấy từ file Giai_Thich_Bien_Bao_CNN.xlsx của nhóm;
#        "nguon" = "nhom_du_thao" là bản nháp, nhóm PHẢI đối chiếu QCVN 41:2024/BGTVT trước khi nộp.
# CẦN KIỂM TRA: Excel ghi p124 = "cấm rẽ trái và rẽ phải", còn bản nháp P.124a = "cấm quay đầu xe".
#        Hãy đối chiếu với ảnh và văn bản gốc rồi giữ lại mục đúng.
#
# "dieu_kien_vi_pham" là điều kiện (fact) trong hệ luật Chức năng 2 (src/rules/he_chuyen_gia_giao_thong.py).
# Biển cấm (P) và hiệu lệnh (R) -> "khong_chap_hanh_bien_bao" (R01); P.102 -> "di_nguoc_chieu" (R17).
# Biển nguy hiểm (W), chỉ dẫn (I), DP -> None: không có lỗi "không chấp hành biển" trực tiếp, Chức năng 4 chỉ hiển thị ý nghĩa.
import re

THONG_TIN_BIEN = {
    'I.407a': {"ten": 'Để chỉ dẫn những đoạn đường chạy một chiều', "y_nghia": 'Để chỉ dẫn những đoạn đường chạy một chiều.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'I.409': {"ten": 'Chỉ dẫn vị trí được phép quay đầu xe', "y_nghia": 'Chỉ dẫn vị trí được phép quay đầu xe.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'I.414a': {"ten": 'Chỉ hướng đường đến các địa danh, địa điểm tại nơi đường giao nhau', "y_nghia": 'Chỉ hướng đường đến các địa danh, địa điểm tại nơi đường giao nhau.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'I.414c': {"ten": 'Chỉ hướng đường đi thẳng và rẽ trái/phải tại ngã tư', "y_nghia": 'Chỉ hướng đường đi thẳng và rẽ trái/phải tại ngã tư.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'I.424a': {"ten": 'Chỉ dẫn cầu vượt qua đường cho người đi bộ', "y_nghia": 'Chỉ dẫn cầu vượt qua đường cho người đi bộ.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'I.434a': {"ten": 'Chỉ dẫn trạm xe buýt', "y_nghia": 'Chỉ dẫn trạm xe buýt.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'I.434b': {"ten": 'Chỉ dẫn khu vực có chợ trên tuyến đường', "y_nghia": 'Chỉ dẫn khu vực có chợ trên tuyến đường.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'I.439': {"ten": 'Chỉ dẫn tên cầu và thông số cầu', "y_nghia": 'Chỉ dẫn tên cầu và thông số cầu.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'P.102': {"ten": 'Cấm đi ngược chiều', "y_nghia": 'Cấm các loại xe đi vào đoạn đường theo chiều đặt biển (trừ xe ưu tiên theo quy định).', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'di_nguoc_chieu', "nguon": 'nhom_du_thao'},
    'P.103a': {"ten": 'Cấm các loại xe ô tô đi qua', "y_nghia": 'Cấm các loại xe ô tô đi qua.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.103c': {"ten": 'Cấm xe ô tô rẽ trái', "y_nghia": 'Cấm xe ô tô rẽ trái.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.104': {"ten": 'Cấm xe máy', "y_nghia": 'Cấm xe máy đi vào đoạn đường đặt biển.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'nhom_du_thao'},
    'P.106a': {"ten": 'Cấm xe ô tô tải', "y_nghia": 'Cấm xe ô tô tải.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.106b': {"ten": 'Cấm xe ô tô tải có khối lượng chuyên chở vượt quá mức quy định', "y_nghia": 'Cấm xe ô tô tải có khối lượng chuyên chở vượt quá mức quy định.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.108': {"ten": 'Cấm xe cơ giới kéo theo rơ-moóc hoặc sơ-mi rơ-moóc', "y_nghia": 'Cấm xe cơ giới kéo theo rơ-moóc hoặc sơ-mi rơ-moóc.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.112': {"ten": 'Cấm người đi bộ', "y_nghia": 'Cấm người đi bộ qua lại đoạn đường đặt biển.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'nhom_du_thao'},
    'P.115': {"ten": 'Cấm các loại xe có trọng tải toàn bộ vượt quá trị số ghi trên biển đi qua', "y_nghia": 'Cấm các loại xe có trọng tải toàn bộ vượt quá trị số ghi trên biển đi qua.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.123a': {"ten": 'Cấm rẽ trái', "y_nghia": 'Cấm các loại xe rẽ trái tại nơi đường giao nhau.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'nhom_du_thao'},
    'P.123b': {"ten": 'Cấm rẽ phải', "y_nghia": 'Cấm rẽ phải.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.124': {"ten": 'Cấm rẽ trái và rẽ phải', "y_nghia": 'Cấm rẽ trái và rẽ phải.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.124a': {"ten": 'Cấm quay đầu xe', "y_nghia": 'Cấm các loại xe quay đầu (quay ngược lại) tại vị trí đặt biển.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'nhom_du_thao'},
    'P.127': {"ten": 'Tốc độ tối đa cho phép', "y_nghia": 'Tốc độ tối đa cho phép.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.127c': {"ten": 'Biển ghép tốc độ tối đa cho phép theo phương tiện, trên từng làn đường', "y_nghia": 'Biển ghép tốc độ tối đa cho phép theo phương tiện, trên từng làn đường.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.128': {"ten": 'Cấm sử dụng còi', "y_nghia": 'Cấm các loại xe cơ giới sử dụng còi trong đoạn đường đặt biển.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'nhom_du_thao'},
    'P.130': {"ten": 'Cấm dừng và đỗ xe', "y_nghia": 'Cấm dừng và đỗ xe.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'P.131a': {"ten": 'Cấm đỗ xe', "y_nghia": 'Cấm đỗ xe.', "nhom": 'Biển cấm',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'R.122': {"ten": 'Dừng lại', "y_nghia": 'Dừng lại.', "nhom": 'Biển hiệu lệnh',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'R.301a': {"ten": 'Các xe chỉ được đi thẳng', "y_nghia": 'Các xe chỉ được đi thẳng.', "nhom": 'Biển hiệu lệnh',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'R.301c': {"ten": 'Các xe chỉ được rẽ phải', "y_nghia": 'Các xe chỉ được rẽ phải.', "nhom": 'Biển hiệu lệnh',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'R.301d': {"ten": 'Các xe chỉ được rẽ trái', "y_nghia": 'Các xe chỉ được rẽ trái.', "nhom": 'Biển hiệu lệnh',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'R.302a': {"ten": 'Hướng phải đi vòng chướng ngại vật sang bên phải', "y_nghia": 'Hướng phải đi vòng chướng ngại vật sang bên phải.', "nhom": 'Biển hiệu lệnh',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'R.302c': {"ten": 'Hướng đi vòng chướng ngại vật sang bên trái hoặc bên phải', "y_nghia": 'Hướng đi vòng chướng ngại vật sang bên trái hoặc bên phải.', "nhom": 'Biển hiệu lệnh',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'R.303': {"ten": 'Nơi giao nhau chạy theo vòng xuyến', "y_nghia": 'Nơi giao nhau chạy theo vòng xuyến.', "nhom": 'Biển hiệu lệnh',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'R.306': {"ten": 'Tốc độ tối thiểu cho phép', "y_nghia": 'Tốc độ tối thiểu cho phép.', "nhom": 'Biển hiệu lệnh',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'R.412f': {"ten": 'Chỉ dẫn làn đường dành riêng cho từng loại xe', "y_nghia": 'Chỉ dẫn làn đường dành riêng cho từng loại xe.', "nhom": 'Biển chỉ dẫn',
        "dieu_kien_vi_pham": 'khong_chap_hanh_bien_bao', "nguon": 'excel_nhom'},
    'W.201b': {"ten": 'Chỗ ngoặt nguy hiểm vòng bên phải', "y_nghia": 'Chỗ ngoặt nguy hiểm vòng bên phải.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'W.202a': {"ten": 'Nhiều chỗ ngoặt nguy hiểm liên tiếp', "y_nghia": 'Nhiều chỗ ngoặt nguy hiểm liên tiếp.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'W.207b': {"ten": 'Giao nhau với đường không ưu tiên', "y_nghia": 'Giao nhau với đường không ưu tiên.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'W.207c': {"ten": 'Giao nhau với đường không ưu tiên', "y_nghia": 'Giao nhau với đường không ưu tiên.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'W.208': {"ten": 'Giao nhau với đường ưu tiên', "y_nghia": 'Giao nhau với đường ưu tiên.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'W.209': {"ten": 'Giao nhau có tín hiệu đèn', "y_nghia": 'Giao nhau có tín hiệu đèn.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'W.210': {"ten": 'Giao nhau với đường sắt có rào chắn', "y_nghia": 'Giao nhau với đường sắt có rào chắn.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'W.211a': {"ten": 'Giao nhau với đường sắt không có rào chắn', "y_nghia": 'Giao nhau với đường sắt không có rào chắn.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'W.224': {"ten": 'Đường người đi bộ cắt ngang', "y_nghia": 'Đường người đi bộ cắt ngang.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'W.225': {"ten": 'Trẻ em', "y_nghia": 'Trẻ em.', "nhom": 'Biển nguy hiểm',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
    'DP.135': {"ten": 'Hết tất cả các lệnh cấm', "y_nghia": 'Hết tất cả các lệnh cấm.', "nhom": 'Biển hiệu lệnh',
        "dieu_kien_vi_pham": None, "nguon": 'excel_nhom'},
}


def chuan_hoa_ma(ten_lop):
    """'p103a' / 'P-103a' / 'P.103A' / 'dp135' -> 'P.103a' / 'DP.135'  (các bộ dữ liệu đặt tên thư mục không thống nhất)."""
    m = re.match(r"^([A-Za-z]+)[.\-_]?(\d+.*)$", ten_lop.strip())
    if not m:
        return ten_lop.strip()
    return m.group(1).upper() + "." + m.group(2).lower()


def tra_cuu(ten_lop):
    """Trả về dict {ma, ten, y_nghia, nhom, dieu_kien_vi_pham, nguon}. Lớp chưa có trong bảng vẫn trả về hợp lệ."""
    ma = chuan_hoa_ma(ten_lop)
    tt = THONG_TIN_BIEN.get(ma)
    if tt is None:
        return {"ma": ma, "ten": ma, "y_nghia": "Chưa có mô tả cho loại biển này (bổ sung vào thong_tin_bien.py).",
                "nhom": "", "dieu_kien_vi_pham": "khong_chap_hanh_bien_bao" if ma[:1] in "PR" else None, "nguon": "chua_co"}
    return {"ma": ma, **tt}
