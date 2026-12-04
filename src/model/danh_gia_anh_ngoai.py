# Chức năng 3 - kiểm thử "ngoài": chấm mô hình trên ảnh thật nhóm tự chụp (đã cắt sát biển).
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
#
#     python src/model/danh_gia_anh_ngoai.py                  # mặc định đọc data/ngoai/<lớp>/*.jpg
#     python src/model/danh_gia_anh_ngoai.py --mo_hinh cnn
# Lớp nào mô hình CHƯA được học (không có trong models/class_names.json) sẽ được liệt kê riêng, không tính vào accuracy.
# Ảnh rất ít (1-6 ảnh/lớp) nên chỉ báo cáo accuracy tổng và bảng từng ảnh, KHÔNG nên suy ra F1 từng lớp từ tập này.
import argparse
import json
import os

from cau_hinh import DATA_NGOAI, DUOI_ANH, THU_MUC_CHI_SO, doc_ten_lop
from nhan_dien import NhanDienBienBao
from thong_tin_bien import chuan_hoa_ma


def chay(thu_muc, ten_mo_hinh=None):
    nd = NhanDienBienBao(ten_mo_hinh)
    da_hoc = {chuan_hoa_ma(t) for t in doc_ten_lop()}
    dung = tong = 0
    ngoai_tap, bang = {}, []
    for lop in sorted(os.listdir(thu_muc)):
        p = os.path.join(thu_muc, lop)
        if not os.path.isdir(p):
            continue
        anh = [f for f in sorted(os.listdir(p)) if f.lower().endswith(DUOI_ANH)]
        ma = chuan_hoa_ma(lop)
        if ma not in da_hoc:
            ngoai_tap[ma] = len(anh)
            continue
        for f in anh:
            kq = nd.du_doan(os.path.join(p, f))
            ok = kq["ma"] == ma
            dung += ok
            tong += 1
            bang.append({"anh": f"{lop}/{f}", "that": ma, "du_doan": kq["ma"], "tin_cay": kq["do_tin_cay"], "dung": bool(ok)})

    print(f"\nMô hình: {nd.ten_mo_hinh}")
    if tong:
        print(f"Kiểm thử ngoài: {dung}/{tong} ảnh đúng = {dung / tong:.1%}")
    for b in bang:
        print(f"  {'ĐÚNG' if b['dung'] else 'SAI ':<5} {b['that']:<8} -> {b['du_doan']:<8} ({b['tin_cay']:.0%})  {b['anh']}")
    if ngoai_tap:
        print("Lớp có ảnh nhưng mô hình CHƯA học (không tính điểm): " + ", ".join(f"{k}({v})" for k, v in ngoai_tap.items()))
    os.makedirs(THU_MUC_CHI_SO, exist_ok=True)
    with open(os.path.join(THU_MUC_CHI_SO, "anh_ngoai.json"), "w", encoding="utf-8") as f:
        json.dump({"mo_hinh": nd.ten_mo_hinh, "dung": dung, "tong": tong, "chi_tiet": bang, "lop_chua_hoc": ngoai_tap},
                  f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--du_lieu", default=DATA_NGOAI)
    ap.add_argument("--mo_hinh", choices=["cnn", "mobilenetv2"])
    a = ap.parse_args()
    chay(a.du_lieu, a.mo_hinh)
