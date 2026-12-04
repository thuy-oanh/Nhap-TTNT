# Chức năng 3 - phần demo: nạp mô hình ĐÃ HUẤN LUYỆN trong models/, chạy trên data/sample/bienbao, in độ đo.
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
#
# Được gọi từ demo.py (run_program_3). Không huấn luyện lại -> chạy trong vài chục giây trên CPU.
import json
import os
import random

import keras
import tensorflow as tf

import danh_gia
from cau_hinh import (DATA_MAU, DUOI_ANH, KICH_THUOC_ANH, SEED, TEN_MO_HINH, THU_MUC_CHI_SO, BATCH,
                      doc_ten_lop, duong_dan_model)
from nhan_dien import NhanDienBienBao
from thong_tin_bien import tra_cuu


def _nap_mau(ten_lop):
    """Chỉ đọc các lớp CÓ thư mục trong data/sample (lớp thiếu ảnh mẫu bị bỏ qua), nhưng nhãn vẫn đánh theo
    thứ tự lớp của mô hình để so sánh đúng."""
    co_mat = [l for l in ten_lop if os.path.isdir(os.path.join(DATA_MAU, l))
              and any(f.lower().endswith(DUOI_ANH) for f in os.listdir(os.path.join(DATA_MAU, l)))]
    ds = keras.utils.image_dataset_from_directory(
        DATA_MAU, labels="inferred", label_mode="int", class_names=co_mat,
        image_size=(KICH_THUOC_ANH, KICH_THUOC_ANH), batch_size=BATCH, shuffle=False)
    anh_xa = tf.constant([ten_lop.index(l) for l in co_mat], dtype=tf.int32)
    return ds.map(lambda x, y: (x, tf.gather(anh_xa, y)))


def chay_demo():
    print("\n" + "#" * 70)
    print("DEMO ĐỒ ÁN - CHƯƠNG TRÌNH 3: NHẬN DIỆN BIỂN BÁO GIAO THÔNG (CNN, TensorFlow/Keras)")
    print("#" * 70)

    if not os.path.isdir(DATA_MAU) or not os.path.exists(duong_dan_model("cnn")) \
            or not os.path.exists(duong_dan_model("mobilenetv2")):
        print("\n  CHƯA CÓ mô hình hoặc dữ liệu mẫu. Cần có:")
        print("   - models/cnn_tu_thiet_ke.keras và models/mobilenetv2_transfer.keras  (python src/model/huan_luyen.py)")
        print("   - data/sample/bienbao/<lớp>/*.jpg                                  (python src/model/chuan_bi_du_lieu.py tao_mau)")
        return

    keras.utils.set_random_seed(SEED)
    ten_lop = doc_ten_lop()
    ds_mau = _nap_mau(ten_lop)
    so_anh = sum(len(os.listdir(os.path.join(DATA_MAU, l))) for l in os.listdir(DATA_MAU)
                 if os.path.isdir(os.path.join(DATA_MAU, l)))
    print(f"\n1. DỮ LIỆU MẪU: {so_anh} ảnh, {len(ten_lop)} loại biển (đề yêu cầu >= 10 -> "
          f"{'ĐẠT' if len(ten_lop) >= 10 else 'CHƯA ĐẠT'})")
    print("   Các lớp: " + ", ".join(ten_lop))

    print("\n2. ĐÁNH GIÁ HAI MÔ HÌNH TRÊN DỮ LIỆU MẪU (data/sample/bienbao)")
    for ten in TEN_MO_HINH:
        mh = keras.models.load_model(duong_dan_model(ten), compile=False)
        y_that, y_dd = danh_gia.du_doan_toan_bo(mh, ds_mau)
        kq = danh_gia.tinh_chi_so(y_that, y_dd, ten_lop)
        kq["so_tham_so"] = int(mh.count_params())
        danh_gia.in_bao_cao(TEN_MO_HINH[ten], kq)

    print("\n3. KẾT QUẢ TRÊN TOÀN BỘ TẬP TEST (đã tính khi huấn luyện, đọc từ models/metrics/)")
    for ten, ten_file in TEN_MO_HINH.items():
        f = os.path.join(THU_MUC_CHI_SO, f"{ten_file}_metrics.json")
        if os.path.exists(f):
            with open(f, encoding="utf-8") as fh:
                m = json.load(fh)
            print(f"   - {ten_file:<24} {m['so_anh_test']:>5} ảnh | accuracy={m['accuracy']:.4f} | macro-F1={m['macro_f1']:.4f}")
            print("     Độ bền: " + " | ".join(f"{k}={v['accuracy']:.3f}" for k, v in m["do_ben_theo_dieu_kien"].items()))
            for c in m["cap_hay_nham"][:3]:
                print(f"     Nhầm: {c['that']} -> {c['du_doan']} ({c['so_anh']} ảnh)")
        else:
            print(f"   - {ten_file}: chưa có file {os.path.basename(f)}")

    print("\n4. DỰ ĐOÁN MẪU (mô hình tốt nhất) + gợi ý cho Chức năng 4")
    nd = NhanDienBienBao()
    print(f"   Mô hình đang dùng: {nd.ten_mo_hinh}")
    rd = random.Random(SEED)
    for lop in rd.sample(sorted(os.listdir(DATA_MAU)), min(4, len(os.listdir(DATA_MAU)))):
        f = rd.choice([x for x in os.listdir(os.path.join(DATA_MAU, lop)) if x.lower().endswith(DUOI_ANH)])
        kq = nd.du_doan(os.path.join(DATA_MAU, lop, f))
        dung = "ĐÚNG" if kq["ma"] == tra_cuu(lop)["ma"] else "SAI"
        print(f"   - ảnh thật là {lop:<8} -> dự đoán {kq['ma']} ({kq['ten']}), tin cậy {kq['do_tin_cay']:.1%} [{dung}]")
        print(f"       ý nghĩa: {kq['y_nghia']}")
        print(f"       điều kiện đưa sang hệ luật (Chức năng 2): {kq['dieu_kien_vi_pham']}")
        if kq["canh_bao"]:
            print(f"       ! {kq['canh_bao']}")
