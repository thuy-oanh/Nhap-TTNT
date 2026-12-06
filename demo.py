# demo.py - chạy Chức năng 1, 2 và 3 trên dữ liệu mẫu (data/sample/)
# [SỬA - Thúy Oanh] Trước đây demo.py chỉ gọi RULE.run_program_2() (Chức năng 2).
# Thêm run_program_1() chạy Chức năng 1 bằng CHÍNH hàm N35.TimDuong.
import os
import random
import sys

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "rules"))
import RULE

# [THÊM - Thúy Oanh] gọi module Chức năng 1 trong src/search/N35.py
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "search"))
import N35

# [THÊM - Chức năng 3] thư mục mã nguồn mô hình CNN nhận diện biển báo (src/model/)
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "src", "model"))

TIEU_CHI = ["Nhanh nhất", "Ít chuyển tuyến nhất", "Rẻ nhất"]


def _chay(di, den, thuat_toan, tieu_chi, tg_tre):
    """[THÊM - Thúy Oanh] Chạy 3 lần, lấy ms nhỏ nhất để giảm nhiễu; các số liệu khác không đổi giữa các lần."""
    kq = N35.TimDuong(di, den, thuat_toan, tieu_chi, tg_tre)
    if kq.get("ThanhCong"):
        for _ in range(2):
            lan2 = N35.TimDuong(di, den, thuat_toan, tieu_chi, tg_tre)
            kq["ThoiGianMs"] = min(kq["ThoiGianMs"], lan2["ThoiGianMs"])
    return kq


def _chon_cap_diem(cac_nut, tg_tre, so_cap=3, so_thu=80):
    """[THÊM - Thúy Oanh] Chọn (cố định theo seed) các cặp điểm mà 3 tiêu chí cho kết quả KHÁC nhau,
    để bảng so sánh chứng minh được 3 tiêu chí hoạt động khác nhau."""
    rd = random.Random(35)
    chon = []
    for _ in range(so_thu):
        di, den = rd.sample(cac_nut, 2)
        kq = [N35.TimDuong(di, den, "UCS", tc, tg_tre) for tc in TIEU_CHI]
        if not all(k["ThanhCong"] for k in kq):
            continue
        dau_van_tay = {(k["TongTg"], k["TongVe"], k["SoChuyen"]) for k in kq}
        if len(dau_van_tay) >= 2 and (di, den) not in chon:
            chon.append((di, den))
        if len(chon) == so_cap:
            break
    return chon


def run_program_1():
    print("\n" + "#" * 70)
    print("DEMO ĐỒ ÁN - CHƯƠNG TRÌNH 1: TÌM LỘ TRÌNH ĐA PHƯƠNG THỨC")
    print("#" * 70)

    toa_do = N35.TaiDanhSachTram()
    do_thi = N35.TaoDoThi()

    # ---- 1. Thống kê dữ liệu (suy ra từ các cạnh, không dựa vào tiền tố tên "Ga ")
    ga_metro, tram_buyt, tuyen_buyt, so_canh_di_bo = set(), set(), set(), 0
    for u, ds in do_thi.items():
        for v, tuyen, _, _, _ in ds:
            if "Metro" in tuyen:
                ga_metro.update([u, v])
            elif "Buýt" in tuyen:
                tram_buyt.update([u, v])
                tuyen_buyt.add(tuyen)
            elif "bộ" in tuyen.lower():
                so_canh_di_bo += 1
    print("\n1. THỐNG KÊ DỮ LIỆU ĐỒ THỊ (data/sample/)")
    print(f"   - Số ga Metro số 1 : {len(ga_metro):>3}  (đề yêu cầu 14)      -> {'ĐẠT' if len(ga_metro) == 14 else 'CHƯA ĐẠT'}")
    print(f"   - Số trạm xe buýt  : {len(tram_buyt):>3}  (đề yêu cầu >= 20)  -> {'ĐẠT' if len(tram_buyt) >= 20 else 'CHƯA ĐẠT'}")
    print(f"   - Số tuyến xe buýt : {len(tuyen_buyt):>3}  (đề yêu cầu >= 4)   -> {'ĐẠT' if len(tuyen_buyt) >= 4 else 'CHƯA ĐẠT'}: {', '.join(sorted(tuyen_buyt))}")
    print(f"   - Số cạnh đi bộ    : {so_canh_di_bo:>3}")
    print(f"   - Vận tốc lớn nhất dùng cho heuristic: {N35.VAN_TOC_MAX:.4f} (đơn vị toạ độ/phút)")

    # ---- 2. Bayes
    print("\n2. ƯỚC LƯỢNG XÁC SUẤT TRỄ XE BUÝT (NAIVE BAYES)")
    for kg in ["Thấp điểm", "Bình thường", "Cao điểm"]:
        for tt in ["Nắng", "Mưa"]:
            xs, them = N35.dudoan_bayes(kg, tt)
            print(f"   - {kg:<12} | {tt:<5} -> P(trễ) = {xs:>5}%  (+{them}p chờ)")

    _, tg_tre = N35.dudoan_bayes("Bình thường", "Nắng")
    cac_nut = [n for n in sorted(toa_do) if n in do_thi]

    # ---- 3. So sánh UCS và A* trên 3 tiêu chí
    cap_diem = _chon_cap_diem(cac_nut, tg_tre)
    if not cap_diem:
        print("\n   CẢNH BÁO: không tìm được cặp điểm nào mà 3 tiêu chí cho kết quả khác nhau -> kiểm tra lại dữ liệu/hàm chi phí.")
        cap_diem = [(cac_nut[0], cac_nut[-1])]

    print("\n3. SO SÁNH UCS VÀ A* (Bayes: Bình thường, Nắng)")
    tieu_de = (f"{'Tiêu chí':<21}| {'TT':<4}| {'Thời gian(p)':<13}| {'Vé (đ)':<8}| "
               f"{'Đổi tuyến':<10}| {'Chi phí':<9}| {'Nút MR':<7}| {'ms':<8}")
    for di, den in cap_diem:
        print(f"\n   {di}  ->  {den}")
        print("   " + tieu_de)
        print("   " + "-" * len(tieu_de))
        for tc in TIEU_CHI:
            for tt in ["UCS", "A*"]:
                k = _chay(di, den, tt, tc, tg_tre)
                if k["ThanhCong"]:
                    print(f"   {tc:<21}| {tt:<4}| {k['TongTg']:<13}| {k['TongVe']:<8,}| "
                          f"{k['SoChuyen']:<10}| {k['ChiPhi']:<9}| {k['SoNutMoRong']:<7}| {k['ThoiGianMs']:<8}")
                else:
                    print(f"   {tc:<21}| {tt:<4}| không tìm được đường")

    # ---- 4. Kiểm chứng A* tối ưu như UCS (tiêu chí Nhanh nhất)
    rd = random.Random(2026)
    so_cap, lech, a_nhieu_hon = 0, 0, 0
    for _ in range(40):
        di, den = rd.sample(cac_nut, 2)
        u = N35.TimDuong(di, den, "UCS", "Nhanh nhất", tg_tre)
        a = N35.TimDuong(di, den, "A*", "Nhanh nhất", tg_tre)
        if u["ThanhCong"] and a["ThanhCong"]:
            so_cap += 1
            if abs(u["ChiPhi"] - a["ChiPhi"]) > 1e-6:
                lech += 1
            if a["SoNutMoRong"] > u["SoNutMoRong"]:
                a_nhieu_hon += 1
    print(f"\n4. KIỂM CHỨNG TRÊN {so_cap} CẶP ĐIỂM NGẪU NHIÊN (Nhanh nhất)")
    print(f"   - Số cặp A* khác chi phí UCS (phải = 0)        : {lech}")
    print(f"   - Số cặp A* mở rộng NHIỀU nút hơn UCS (phải = 0): {a_nhieu_hon}")
    print("   * 'Ít chuyển tuyến' và 'Rẻ nhất' dùng h = 0 nên A* mở rộng bằng UCS (heuristic thời gian không áp dụng được).")

    # ---- 5. Lộ trình mẫu
    di, den = cap_diem[0]
    k = N35.TimDuong(di, den, "A*", "Nhanh nhất", tg_tre)
    if k["ThanhCong"]:
        print(f"\n5. CHI TIẾT LỘ TRÌNH MẪU (A*, Nhanh nhất): {di} -> {den}")
        for buoc in k["LoTrinh"]:
            print("   ", buoc)
        print(f"   Tổng: {k['TongTg']} phút | vé {k['TongVe']:,}đ | đổi tuyến {k['SoChuyen']}")


def run_program_3():
    """[THÊM - Chức năng 3] Nạp mô hình CNN đã huấn luyện (models/*.keras), đánh giá trên data/sample/bienbao.
    Import TensorFlow nằm TRONG hàm: máy chưa cài TensorFlow vẫn chạy được Chức năng 1 và 2."""
    try:
        import demo_cnn
    except ImportError as loi:
        print("\n" + "#" * 70)
        print("DEMO ĐỒ ÁN - CHƯƠNG TRÌNH 3: BỎ QUA vì thiếu thư viện:", loi)
        print("Cài đặt bằng: python -m pip install -r requirements.txt  (cần Python 3.11 cho TensorFlow 2.16)")
        print("#" * 70)
        return
    demo_cnn.chay_demo()


def main():
    run_program_1()  # [THÊM - Thúy Oanh] Chức năng 1

    print("\n")
    print("#" * 70)
    print("DEMO ĐỒ ÁN - CHƯƠNG TRÌNH 2")
    print("#" * 70)

    RULE.run_program_2()

    run_program_3()  # [THÊM - Chức năng 3]


if __name__ == "__main__":
    main()
