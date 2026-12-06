from flask import Flask, render_template, request, jsonify
import math
import csv
import heapq
import itertools
import os
import time


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_ROOT = os.path.abspath(os.path.join(BASE_DIR, "..", "..", ".."))
DATA_SAMPLE_DIR = os.path.join(PROJECT_ROOT, "data", "sample")

app = Flask(
    __name__,
    template_folder=os.path.join(BASE_DIR, "giaodien"),
    static_folder=os.path.join(BASE_DIR, "giaodien"),
    static_url_path="",
)

FILE_TRAM = os.path.join(DATA_SAMPLE_DIR, "tram.csv")
FILE_TUYEN = os.path.join(DATA_SAMPLE_DIR, "tuyen.csv")
DULIEU_BAYES = os.path.join(DATA_SAMPLE_DIR, "dulieubayes.csv")

# 1. Đồ thị

def TaiDanhSachTram():
    toa_do = {}
    if os.path.exists(FILE_TRAM):
        try:
            with open(FILE_TRAM, mode="r", encoding="utf-8-sig") as file:
                reader = csv.reader(file, delimiter=";")
                next(reader, None)
                for row in reader:
                    if len(row) >= 3:
                        ten_tram = row[0].strip()
                        if ten_tram:
                            toa_do[ten_tram] = (float(row[1].strip()), float(row[2].strip()))
        except Exception as e:
            print(f"Lỗi đọc {FILE_TRAM}: {e}")
    return toa_do


def TaoDoThi():
    do_thi = {}
    if os.path.exists(FILE_TUYEN):
        try:
            with open(FILE_TUYEN, mode="r", encoding="utf-8-sig") as file:
                reader = csv.reader(file, delimiter=";")
                next(reader, None)
                for row in reader:
                    if len(row) >= 6:
                        tram_di = row[0].strip()
                        tram_den = row[1].strip()
                        ten_tuyen = row[2].strip()
                        tg_di = float(row[3].strip())
                        tg_cho = float(row[4].strip())
                        gia_ve = int(float(row[5].strip()))
                        do_thi.setdefault(tram_di, []).append(
                            (tram_den, ten_tuyen, tg_di, tg_cho, gia_ve)
                        )
        except Exception as e:
            print(f"Lỗi đọc {FILE_TUYEN}: {e}")
    return do_thi

# 2. Heuristic

def TinhVanTocLonNhat(toa_do_tram, do_thi):
    van_toc_lon_nhat = 0.0
    for tram_di, cac_canh in do_thi.items():
        x1, y1 = toa_do_tram.get(tram_di, (0, 0))
        for tram_den, _, tg_di, _, _ in cac_canh:
            x2, y2 = toa_do_tram.get(tram_den, (0, 0))
            if tg_di > 0:
                van_toc_lon_nhat = max(van_toc_lon_nhat, math.hypot(x2 - x1, y2 - y1) / tg_di)
    return van_toc_lon_nhat


def TinhHeuristic(tram_a, tram_b, toa_do_tram):
    x1, y1 = toa_do_tram.get(tram_a, (0, 0))
    x2, y2 = toa_do_tram.get(tram_b, (0, 0))
    khoang_cach = math.hypot(x2 - x1, y2 - y1)
    return khoang_cach / VAN_TOC_MAX if VAN_TOC_MAX > 0 else khoang_cach


TOA_DO_TRAM = TaiDanhSachTram()
DO_THI_MAC_DINH = TaoDoThi()
VAN_TOC_MAX = TinhVanTocLonNhat(TOA_DO_TRAM, DO_THI_MAC_DINH)


def TimDuong(DiemDi, DiemDen, ThuatToan, TieuChi, TgTreBuyt):
    bat_dau_ms = time.perf_counter()
    toa_do_tram = TaiDanhSachTram()
    do_thi = TaoDoThi()

    # Trạng thái: (f_cost, g_cost, ViTri, TuyenDangDi, TongTg, TongVe, SoChuyen, LoTrinh, CacTram)
    hang_doi = [(0, 0, DiemDi, "Bắt đầu", 0, 0, 0, [f"Bắt đầu tại: {DiemDi}"], [DiemDi])]
    da_duyet = {}
    so_nut_mo_rong = 0

    while hang_doi:
        hang_doi.sort(key=lambda x: x[0])
        f_cost, g_cost, hien_tai, tuyen_ht, tong_tg, tong_ve, so_chuyen, lo_trinh, cac_tram = hang_doi.pop(0)

        if hien_tai == DiemDen:
            return {
                "ThanhCong": True,
                "TongTg": round(tong_tg, 1),
                "TongVe": tong_ve,
                "SoChuyen": max(0, so_chuyen - 1),
                "LoTrinh": lo_trinh,
                "CacTram": cac_tram,
                "ChiPhi": round(g_cost, 6),
                "SoNutMoRong": so_nut_mo_rong,
                "ThoiGianMs": round((time.perf_counter() - bat_dau_ms) * 1000, 3),
            }

        so_nut_mo_rong += 1
        trang_thai = (hien_tai, tuyen_ht)
        if trang_thai in da_duyet and da_duyet[trang_thai] <= g_cost:
            continue
        da_duyet[trang_thai] = g_cost

        for ke, tuyen_ke, tg_di, tg_cho, gia_ve in do_thi.get(hien_tai, []):
            doi_tuyen = (tuyen_ke != "Đi bộ" and tuyen_ht != tuyen_ke)
            phat_chuyen = 5 if (doi_tuyen and tuyen_ht != "Bắt đầu") else 0

            cho_thuc_te = (tg_cho + (TgTreBuyt if "Buýt" in tuyen_ke else 0)) if tuyen_ht != tuyen_ke else 0
            ve_thuc_te = gia_ve if tuyen_ht != tuyen_ke else 0
            tg_canh = tg_di + cho_thuc_te + phat_chuyen

            if TieuChi == "Nhanh nhất":
                trong_so = tg_canh
            elif TieuChi == "Ít chuyển tuyến nhất":
                trong_so = (1000 if doi_tuyen else 0) + tg_canh
            else:
                trong_so = ve_thuc_te + (tg_canh * 0.01)

            g_moi = g_cost + trong_so
            h_moi = TinhHeuristic(ke, DiemDen, toa_do_tram) if (ThuatToan == "A*" and TieuChi == "Nhanh nhất") else 0
            f_moi = g_moi + h_moi

            buoc_di = f"Đi [{tuyen_ke}] ➔ {ke} (+{round(tg_canh, 1)}p, vé: {ve_thuc_te:,}đ)"
            hang_doi.append((
                f_moi,
                g_moi,
                ke,
                tuyen_ke,
                tong_tg + tg_canh,
                tong_ve + ve_thuc_te,
                so_chuyen + (1 if doi_tuyen else 0),
                lo_trinh + [buoc_di],
                cac_tram + [ke],
            ))

    return {
        "ThanhCong": False,
        "ChiPhi": 0,
        "SoNutMoRong": so_nut_mo_rong,
        "ThoiGianMs": round((time.perf_counter() - bat_dau_ms) * 1000, 3),
    }


def TimTop3Duong(diem_di, diem_den, tieu_chi, tg_tre_buyt, so_luong=3):
    do_thi = TaoDoThi()
    hang_doi = []
    thu_tu = itertools.count()
    heapq.heappush(hang_doi, (0, next(thu_tu), diem_di, "Bắt đầu", None, 0, 0, 0, [diem_di], []))
    ket_qua = []
    da_co = set()

    while hang_doi and len(ket_qua) < so_luong:
        chi_phi, _, hien_tai, tuyen_ht, tuyen_xe_truoc, tong_tg, tong_ve, so_chuyen, cac_tram, cac_canh = heapq.heappop(hang_doi)
        if hien_tai == diem_den:
            ma_duong = tuple((canh["v"], canh["tuyen"]) for canh in cac_canh)
            if ma_duong in da_co:
                continue
            da_co.add(ma_duong)
            ket_qua.append({
                "ThanhCong": True,
                "TongTg": round(tong_tg, 1),
                "TongVe": tong_ve,
                "SoChuyen": so_chuyen,
                "ChiPhi": round(chi_phi, 6),
                "CacTram": cac_tram,
                "CacCanh": cac_canh,
            })
            continue

        for ke, tuyen_ke, tg_di, tg_cho, gia_ve in do_thi.get(hien_tai, []):
            if ke in cac_tram:
                continue
            la_di_bo = "đi bộ" in tuyen_ke.lower() or "di bo" in tuyen_ke.lower()
            doi_tuyen = not la_di_bo and tuyen_ht != tuyen_ke
            phat_chuyen = 5 if doi_tuyen and tuyen_ht != "Bắt đầu" else 0
            cho_thuc_te = (tg_cho + (tg_tre_buyt if "Buýt" in tuyen_ke else 0)) if tuyen_ht != tuyen_ke else 0
            ve_thuc_te = gia_ve if tuyen_ht != tuyen_ke else 0
            tg_canh = tg_di + cho_thuc_te + phat_chuyen
            doi_chuyen_thuc_te = not la_di_bo and tuyen_xe_truoc is not None and tuyen_ke != tuyen_xe_truoc
            tuyen_xe_tiep = tuyen_xe_truoc if la_di_bo else tuyen_ke

            if tieu_chi == "Nhanh nhất":
                trong_so = tg_canh
            elif tieu_chi == "Ít chuyển tuyến nhất":
                trong_so = (1000 if doi_chuyen_thuc_te else 0) + tg_canh
            else:
                trong_so = ve_thuc_te + tg_canh * 0.01

            canh = {
                "u": hien_tai,
                "v": ke,
                "tuyen": tuyen_ke,
                "thoi_gian": round(tg_canh, 1),
                "gia_ve": ve_thuc_te,
                "loai": "dibo" if la_di_bo else ("metro" if "metro" in tuyen_ke.lower() else "buyt"),
            }
            heapq.heappush(hang_doi, (
                chi_phi + trong_so,
                next(thu_tu),
                ke,
                tuyen_ke,
                tuyen_xe_tiep,
                tong_tg + tg_canh,
                tong_ve + ve_thuc_te,
                so_chuyen + (1 if doi_chuyen_thuc_te else 0),
                cac_tram + [ke],
                cac_canh + [canh],
            ))

    return ket_qua

# 3 . Bayes

def tai_dulieu_bayes():
    dulieu = []
    if os.path.exists(DULIEU_BAYES):
        try:
            with open(DULIEU_BAYES, mode="r", encoding="utf-8-sig") as file:
                reader = csv.reader(file, delimiter=";")
                next(reader, None)
                for row in reader:
                    if len(row) >= 3:
                        khunggio = row[0].strip()
                        thoitiet = row[1].strip()
                        trangthai = row[2].strip()
                        if khunggio and thoitiet and trangthai:
                            dulieu.append([khunggio, thoitiet, trangthai])
        except Exception as e:
            print(f"Lỗi file Bayes: {e}")

    if not dulieu:
        dulieu = [["Cao điểm", "Mưa", "Trễ"], ["Bình thường", "Nắng", "Đúng giờ"]]
    return dulieu


def dudoan_bayes(khunggio_nhap, thoitiet_nhap):
    dulieu_lichsu = tai_dulieu_bayes()
    tongso_mau = len(dulieu_lichsu)
    if tongso_mau == 0:
        return 50.0, 10.0

    solan_tre = sum(1 for row in dulieu_lichsu if row[2] == "Trễ")
    solan_dung = tongso_mau - solan_tre

    p_tre = solan_tre / tongso_mau
    p_dung = solan_dung / tongso_mau

    demkg_tre = sum(1 for row in dulieu_lichsu if row[2] == "Trễ" and row[0] == khunggio_nhap)
    demtt_tre = sum(1 for row in dulieu_lichsu if row[2] == "Trễ" and row[1] == thoitiet_nhap)

    demkg_dung = sum(1 for row in dulieu_lichsu if row[2] == "Đúng giờ" and row[0] == khunggio_nhap)
    demtt_dung = sum(1 for row in dulieu_lichsu if row[2] == "Đúng giờ" and row[1] == thoitiet_nhap)

    p_kgkhi_tre = (demkg_tre + 1) / (solan_tre + 2)
    p_ttkhi_tre = (demtt_tre + 1) / (solan_tre + 2)

    p_kgkhi_dung = (demkg_dung + 1) / (solan_dung + 2)
    p_ttkhi_dung = (demtt_dung + 1) / (solan_dung + 2)

    tuso_tre = p_tre * p_kgkhi_tre * p_ttkhi_tre
    tuso_dung = p_dung * p_kgkhi_dung * p_ttkhi_dung

    mauso = tuso_tre + tuso_dung
    if mauso == 0:
        return 0.0, 0.0

    xacsuat_tre = tuso_tre / mauso
    tgkhi_them = xacsuat_tre * 40
    return round(xacsuat_tre * 100, 1), round(tgkhi_them, 1)

# 4. HTML

@app.route("/")
def trang_chu():
    danh_sach_tram = sorted(list(TaiDanhSachTram().keys()))
    return render_template("dichuyenxanh.html", danh_sach_tram=danh_sach_tram)


@app.route("/tim-lo-trinh", methods=["POST"])
def api_tim_lo_trinh():
    dulieu = request.get_json(force=True) or {}
    xs_tre, tg_tre_buyt = dudoan_bayes(dulieu.get("khung_gio", ""), dulieu.get("thoi_tiet", ""))
    ketqua = TimDuong(
        dulieu.get("diem_di", ""),
        dulieu.get("diem_den", ""),
        dulieu.get("thuat_toan", "A*"),
        dulieu.get("tieu_chi", "Nhanh nhất"),
        tg_tre_buyt,
    )
    ketqua["xs_tre"] = xs_tre
    ketqua["tg_tre_buyt"] = tg_tre_buyt
    return jsonify(ketqua)


@app.route("/api/tram")
def api_danh_sach_tram():
    toa_do = TaiDanhSachTram()
    return jsonify([{"ten": ten, "x": x, "y": y} for ten, (x, y) in toa_do.items()])


@app.route("/api/tuyen")
def api_danh_sach_tuyen():
    tuyen_list = []
    if os.path.exists(FILE_TUYEN):
        with open(FILE_TUYEN, mode="r", encoding="utf-8-sig") as file:
            reader = csv.reader(file, delimiter=";")
            next(reader, None)
            for row in reader:
                if len(row) >= 6:
                    ten_tuyen = row[2].strip()
                    low = ten_tuyen.lower()
                    loai = "dibo" if ("đi bộ" in low or "di bo" in low) else ("metro" if "metro" in low else "buyt")
                    tuyen_list.append({
                        "u": row[0].strip(),
                        "v": row[1].strip(),
                        "tuyen": ten_tuyen,
                        "loai": loai,
                    })
    return jsonify(tuyen_list)



if __name__ == "__main__":
    cong = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=cong, debug=False)


    