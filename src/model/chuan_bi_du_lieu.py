# Chức năng 3 - chuẩn bị dữ liệu ảnh biển báo.
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
#
# Phần lớn bộ dữ liệu biển báo VN công khai (Roboflow...) là bộ PHÁT HIỆN đối tượng (ảnh cả cảnh + file nhãn
# YOLO), không phải thư mục ảnh theo lớp. Script này có 3 lệnh con:
#
# 1) yolo   : cắt từng biển theo khung (bounding box) ra thư mục theo lớp, GIỮ NGUYÊN cách chia train/valid/test
#             python src/model/chuan_bi_du_lieu.py yolo --nguon <thu_muc_roboflow> --lop P.102 P.123a ... --toi_thieu 30
# 2) chia   : nếu đã có thư mục <lớp>/*.jpg phẳng, chia ngẫu nhiên thành train/val/test (70/15/15)
#             python src/model/chuan_bi_du_lieu.py chia --nguon <thu_muc_phang>
# 3) tao_mau: lấy mỗi lớp vài ảnh từ tập test để làm data/sample/bienbao (nhỏ, nộp kèm zip cho demo.py)
#             python src/model/chuan_bi_du_lieu.py tao_mau --so_anh 6
#
# LƯU Ý RÒ RỈ DỮ LIỆU: ảnh chụp liên tiếp từ video hoặc ảnh đã "augment" sẵn của cùng một biển rất giống nhau.
# Nếu chia ngẫu nhiên từng ảnh, bản gần giống nhau có thể rơi vào cả train lẫn test -> accuracy cao giả tạo.
# Vì vậy lệnh `yolo` ưu tiên giữ cách chia sẵn của bộ dữ liệu gốc.
import argparse
import os
import random
import re
import shutil

from PIL import Image

from cau_hinh import DATA_DAY_DU, DATA_MAU, DATA_NGOAI, DUOI_ANH, SEED

TAP_ROBOFLOW = {"train": "train", "valid": "val", "val": "val", "test": "test"}


# ---------------------------------------------------------------- đọc data.yaml (không cần PyYAML)
def doc_ten_lop_yaml(duong_dan_yaml):
    """Hỗ trợ: names: ['a','b']  |  names:\\n - a\\n - b  |  names:\\n  0: a\\n  1: b"""
    with open(duong_dan_yaml, encoding="utf-8") as f:
        noi_dung = f.read()
    m = re.search(r"^names:\s*\[(.*?)\]", noi_dung, flags=re.S | re.M)
    if m:
        return [s.strip().strip("'\"") for s in m.group(1).split(",") if s.strip()]
    ten, dang_doc = [], False
    for dong in noi_dung.splitlines():
        if re.match(r"^names:\s*$", dong):
            dang_doc = True
            continue
        if dang_doc:
            if re.match(r"^\s*-\s*(.+)$", dong):
                ten.append(re.match(r"^\s*-\s*(.+)$", dong).group(1).strip().strip("'\""))
            elif re.match(r"^\s*\d+\s*:\s*(.+)$", dong):
                ten.append(re.match(r"^\s*\d+\s*:\s*(.+)$", dong).group(1).strip().strip("'\""))
            elif dong.strip() and not dong.startswith((" ", "\t")):
                break
    return ten


# ---------------------------------------------------------------- 1. YOLO -> ảnh cắt theo lớp
def cat_tu_yolo(nguon, dich, lop_chon, le=0.10, kich_thuoc_toi_thieu=24, toi_thieu=30):
    ten_lop = doc_ten_lop_yaml(os.path.join(nguon, "data.yaml"))
    if not ten_lop:
        raise SystemExit("Không đọc được danh sách lớp từ data.yaml")
    print(f"data.yaml có {len(ten_lop)} lớp.")
    chon = set(lop_chon) if lop_chon else None

    dem = {}   # (tap, lop) -> số ảnh
    for ten_tap, tap_dich in TAP_ROBOFLOW.items():
        thu_muc_anh = os.path.join(nguon, ten_tap, "images")
        thu_muc_nhan = os.path.join(nguon, ten_tap, "labels")
        if not os.path.isdir(thu_muc_anh):
            continue
        for ten_file in sorted(os.listdir(thu_muc_anh)):
            goc, duoi = os.path.splitext(ten_file)
            if duoi.lower() not in DUOI_ANH:
                continue
            file_nhan = os.path.join(thu_muc_nhan, goc + ".txt")
            if not os.path.exists(file_nhan):
                continue
            with Image.open(os.path.join(thu_muc_anh, ten_file)) as im:
                im = im.convert("RGB")
                W, H = im.size
                with open(file_nhan, encoding="utf-8") as f:
                    for k, dong in enumerate(f):
                        phan = dong.split()
                        if len(phan) < 5:
                            continue
                        lop = ten_lop[int(phan[0])]
                        if chon and lop not in chon:
                            continue
                        cx, cy, w, h = (float(v) for v in phan[1:5])
                        w, h = w * (1 + 2 * le), h * (1 + 2 * le)            # nới khung thêm lề cho đỡ cắt sát
                        x1, y1 = max(0, int((cx - w / 2) * W)), max(0, int((cy - h / 2) * H))
                        x2, y2 = min(W, int((cx + w / 2) * W)), min(H, int((cy + h / 2) * H))
                        if x2 - x1 < kich_thuoc_toi_thieu or y2 - y1 < kich_thuoc_toi_thieu:
                            continue                                          # biển quá nhỏ/mờ, bỏ
                        thu_muc_ra = os.path.join(dich, tap_dich, lop)
                        os.makedirs(thu_muc_ra, exist_ok=True)
                        im.crop((x1, y1, x2, y2)).save(os.path.join(thu_muc_ra, f"{goc}_{k}.jpg"), quality=95)
                        dem[(tap_dich, lop)] = dem.get((tap_dich, lop), 0) + 1

    # bỏ các lớp quá ít ảnh (không đủ để huấn luyện/đánh giá có ý nghĩa)
    tong = {}
    for (tap, lop), n in dem.items():
        tong[lop] = tong.get(lop, 0) + n
    for lop, n in sorted(tong.items()):
        if n < toi_thieu:
            print(f"  BỎ lớp {lop}: chỉ có {n} ảnh (< {toi_thieu})")
            for tap in ("train", "val", "test"):
                shutil.rmtree(os.path.join(dich, tap, lop), ignore_errors=True)
    in_thong_ke(dich)


# ---------------------------------------------------------------- 2. chia ngẫu nhiên
def chia_tap(nguon, dich, ti_le=(0.70, 0.15, 0.15)):
    rd = random.Random(SEED)
    for lop in sorted(os.listdir(nguon)):
        thu_muc = os.path.join(nguon, lop)
        if not os.path.isdir(thu_muc):
            continue
        anh = sorted(f for f in os.listdir(thu_muc) if f.lower().endswith(DUOI_ANH))
        rd.shuffle(anh)
        n = len(anh)
        moc = [int(n * ti_le[0]), int(n * (ti_le[0] + ti_le[1]))]
        phan = {"train": anh[:moc[0]], "val": anh[moc[0]:moc[1]], "test": anh[moc[1]:]}
        for tap, ds in phan.items():
            os.makedirs(os.path.join(dich, tap, lop), exist_ok=True)
            for f in ds:
                shutil.copy2(os.path.join(thu_muc, f), os.path.join(dich, tap, lop, f))
    in_thong_ke(dich)


# ---------------------------------------------------------------- 3. dữ liệu mẫu cho demo.py
def tao_mau(nguon, dich, so_anh):
    rd = random.Random(SEED)
    thu_muc_test = os.path.join(nguon, "test")
    if os.path.isdir(dich):
        shutil.rmtree(dich)
    for lop in sorted(os.listdir(thu_muc_test)):
        anh = sorted(f for f in os.listdir(os.path.join(thu_muc_test, lop)) if f.lower().endswith(DUOI_ANH))
        for f in rd.sample(anh, min(so_anh, len(anh))):
            os.makedirs(os.path.join(dich, lop), exist_ok=True)
            shutil.copy2(os.path.join(thu_muc_test, lop, f), os.path.join(dich, lop, f))
    print(f"Đã tạo dữ liệu mẫu tại {dich}")
    for lop in sorted(os.listdir(dich)):
        print(f"  {lop:<10}: {len(os.listdir(os.path.join(dich, lop)))} ảnh")


# ---------------------------------------------------------------- 4. DỮ LIỆU RẤT ÍT ẢNH (vd: ảnh nhóm tự chụp)
def chia_it_anh(nguon, dich):
    """Chia <lớp>/*.jpg (đã cắt sát biển) thành train/val/test khi mỗi lớp chỉ có vài ảnh:
         >=3 ảnh: 1 ảnh test, 1 ảnh val, còn lại train
          2 ảnh : 1 ảnh test, 1 ảnh train        (không có val)
          1 ảnh : chỉ train                      (KHÔNG đánh giá được lớp này)
    Mọi thư mục lớp đều được tạo ở cả 3 tập (có thể rỗng) để Keras đọc đúng thứ tự lớp.
    Ảnh được chia từng file; mỗi ảnh gốc chỉ nên có MỘT bản cắt để tránh rò rỉ giữa các tập."""
    rd = random.Random(SEED)
    if os.path.isdir(dich):
        shutil.rmtree(dich)
    cac_lop = sorted(l for l in os.listdir(nguon) if os.path.isdir(os.path.join(nguon, l)))
    for lop in cac_lop:
        anh = sorted(f for f in os.listdir(os.path.join(nguon, lop)) if f.lower().endswith(DUOI_ANH))
        rd.shuffle(anh)
        n = len(anh)
        if n >= 3:
            phan = {"test": anh[:1], "val": anh[1:2], "train": anh[2:]}
        elif n == 2:
            phan = {"test": anh[:1], "val": [], "train": anh[1:]}
        else:
            phan = {"test": [], "val": [], "train": anh}
        for tap, ds in phan.items():
            os.makedirs(os.path.join(dich, tap, lop), exist_ok=True)
            for f in ds:
                shutil.copy2(os.path.join(nguon, lop, f), os.path.join(dich, tap, lop, f))
    in_thong_ke(dich)
    print("\nLƯU Ý: tập val/test chỉ có vài ảnh -> mọi con số accuracy/F1 chỉ mang tính minh họa, không kết luận chắc chắn.")


def in_thong_ke(thu_muc):
    print(f"\nThống kê {thu_muc}:")
    cac_lop = sorted({l for tap in ("train", "val", "test") if os.path.isdir(os.path.join(thu_muc, tap))
                      for l in os.listdir(os.path.join(thu_muc, tap))})
    print(f"  {'Lớp':<10}{'train':>8}{'val':>8}{'test':>8}")
    for lop in cac_lop:
        so = []
        for tap in ("train", "val", "test"):
            p = os.path.join(thu_muc, tap, lop)
            so.append(len(os.listdir(p)) if os.path.isdir(p) else 0)
        print(f"  {lop:<10}{so[0]:>8}{so[1]:>8}{so[2]:>8}")
    print(f"  Tổng số lớp: {len(cac_lop)}")


def main():
    ap = argparse.ArgumentParser(description="Chuẩn bị dữ liệu biển báo (Chức năng 3)")
    sub = ap.add_subparsers(dest="lenh", required=True)

    a = sub.add_parser("yolo", help="cắt biển từ bộ dữ liệu dạng YOLO (Roboflow)")
    a.add_argument("--nguon", required=True, help="thư mục giải nén từ Roboflow (có data.yaml, train/, valid/, test/)")
    a.add_argument("--dich", default=DATA_DAY_DU)
    a.add_argument("--lop", nargs="*", help="chỉ lấy các lớp này (vd P.102 P.123a); bỏ trống = lấy tất cả")
    a.add_argument("--toi_thieu", type=int, default=30, help="bỏ lớp có ít hơn số ảnh này")

    b = sub.add_parser("chia", help="chia thư mục <lớp>/*.jpg thành train/val/test")
    b.add_argument("--nguon", required=True)
    b.add_argument("--dich", default=DATA_DAY_DU)

    d = sub.add_parser("it_anh", help="chia ảnh đã cắt (data/ngoai) khi mỗi lớp chỉ có vài ảnh")
    d.add_argument("--nguon", default=DATA_NGOAI)
    d.add_argument("--dich", default=DATA_DAY_DU)

    c = sub.add_parser("tao_mau", help="tạo data/sample/bienbao từ tập test")
    c.add_argument("--nguon", default=DATA_DAY_DU)
    c.add_argument("--dich", default=DATA_MAU)
    c.add_argument("--so_anh", type=int, default=6, help="số ảnh mỗi lớp")

    args = ap.parse_args()
    if args.lenh == "yolo":
        cat_tu_yolo(args.nguon, args.dich, args.lop, toi_thieu=args.toi_thieu)
    elif args.lenh == "chia":
        chia_tap(args.nguon, args.dich)
    elif args.lenh == "it_anh":
        chia_it_anh(args.nguon, args.dich)
    else:
        tao_mau(args.nguon, args.dich, args.so_anh)


if __name__ == "__main__":
    main()
