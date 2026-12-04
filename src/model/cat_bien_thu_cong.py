# Chức năng 3 - công cụ cắt tay từng biển báo từ ảnh chụp cả đường phố (ảnh nhóm tự chụp).
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
#
# Vì sao cần: mô hình CNN nhận ảnh CẮT SÁT biển, còn ảnh tự chụp thường là cả cảnh (biển rất nhỏ).
# Cách dùng (thư mục nguồn có dạng <lớp>/*.jpg, ví dụ CNN/p130/xxx.jpg):
#     python src/model/cat_bien_thu_cong.py --nguon D:\TTNT\CNN --dich data\ngoai
# Với mỗi ảnh: KÉO CHUỘT để vẽ khung quanh biển (chừa lề nhỏ), rồi
#     phím Enter = lưu và sang ảnh kế | phím s = bỏ qua ảnh này | phím q = thoát (lần sau chạy tiếp, ảnh đã cắt được bỏ qua)
# Kết quả: data/ngoai/<lớp>/<tên ảnh>_crop.jpg  -> dùng cho danh_gia_anh_ngoai.py (kiểm thử ngoài, KHÔNG dùng để huấn luyện).
import argparse
import os

import matplotlib.pyplot as plt
from matplotlib.widgets import RectangleSelector
from PIL import Image, ImageOps

from cau_hinh import DATA_NGOAI, DUOI_ANH


def mo_anh(duong_dan):
    """Mở ảnh và xoay đúng chiều theo EXIF (ảnh điện thoại thường bị nằm ngang nếu không xoay)."""
    return ImageOps.exif_transpose(Image.open(duong_dan)).convert("RGB")


def luu_crop(anh, khung, duong_dan_ra, le=0.08):
    """Cắt anh theo khung (x1,y1,x2,y2) + nới lề tỉ lệ `le`, lưu JPG. Trả về False nếu khung quá nhỏ."""
    x1, y1, x2, y2 = khung
    w, h = x2 - x1, y2 - y1
    if w < 8 or h < 8:
        return False
    x1, y1 = max(0, int(x1 - w * le)), max(0, int(y1 - h * le))
    x2, y2 = min(anh.width, int(x2 + w * le)), min(anh.height, int(y2 + h * le))
    os.makedirs(os.path.dirname(duong_dan_ra), exist_ok=True)
    anh.crop((x1, y1, x2, y2)).save(duong_dan_ra, quality=95)
    return True


def main():
    ap = argparse.ArgumentParser(description="Cắt tay biển báo từ ảnh cả cảnh")
    ap.add_argument("--nguon", required=True, help="thư mục chứa <lớp>/*.jpg")
    ap.add_argument("--dich", default=DATA_NGOAI)
    args = ap.parse_args()

    danh_sach = []
    for lop in sorted(os.listdir(args.nguon)):
        thu_muc = os.path.join(args.nguon, lop)
        if os.path.isdir(thu_muc):
            danh_sach += [(lop, f) for f in sorted(os.listdir(thu_muc)) if f.lower().endswith(DUOI_ANH)]
    print(f"Có {len(danh_sach)} ảnh cần cắt.")

    for stt, (lop, ten_file) in enumerate(danh_sach, 1):
        ra = os.path.join(args.dich, lop, os.path.splitext(ten_file)[0] + "_crop.jpg")
        if os.path.exists(ra):
            continue
        anh = mo_anh(os.path.join(args.nguon, lop, ten_file))
        trang_thai = {"khung": None, "thoat": False, "tiep": False}

        fig, ax = plt.subplots(figsize=(9, 7))
        ax.imshow(anh)
        ax.set_title(f"[{stt}/{len(danh_sach)}] lớp: {lop}  |  kéo chuột chọn biển, Enter=lưu, s=bỏ qua, q=thoát")

        def khi_chon(click, release):
            trang_thai["khung"] = tuple(sorted([click.xdata, release.xdata]))[0], tuple(sorted([click.ydata, release.ydata]))[0], \
                tuple(sorted([click.xdata, release.xdata]))[1], tuple(sorted([click.ydata, release.ydata]))[1]

        chon = RectangleSelector(ax, khi_chon, useblit=True, button=[1], interactive=True)

        def khi_nhan_phim(ev):
            if ev.key == "enter" and trang_thai["khung"]:
                luu_crop(anh, trang_thai["khung"], ra)
                trang_thai["tiep"] = True
                plt.close(fig)
            elif ev.key == "s":
                plt.close(fig)
            elif ev.key == "q":
                trang_thai["thoat"] = True
                plt.close(fig)

        fig.canvas.mpl_connect("key_press_event", khi_nhan_phim)
        plt.show()
        if trang_thai["thoat"]:
            break
    print("Xong. Ảnh đã cắt nằm trong", args.dich)


if __name__ == "__main__":
    main()
