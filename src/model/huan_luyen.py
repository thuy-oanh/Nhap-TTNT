# Chức năng 3 - huấn luyện CNN tự thiết kế và MobileNetV2 transfer learning.
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
#
# Cách chạy (từ thư mục gốc dự án):
#   python src/model/huan_luyen.py                      # huấn luyện cả hai mô hình
#   python src/model/huan_luyen.py --mo_hinh cnn        # chỉ CNN tự thiết kế
#   python src/model/huan_luyen.py --khong_tang_cuong   # thí nghiệm đối chứng: không tăng cường dữ liệu
#   python src/model/huan_luyen.py --khong_pretrained   # không tải trọng số ImageNet (máy không có mạng)
#
# Dữ liệu cần có:  data/bienbao/train/<lớp>/*.jpg , data/bienbao/val/<lớp>/... , data/bienbao/test/<lớp>/...
import argparse
import json
import os

import keras
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from sklearn.utils.class_weight import compute_class_weight

import danh_gia
import mo_hinh as kien_truc
from cau_hinh import (BATCH, DATA_DAY_DU, KICH_THUOC_ANH, SEED, TEN_MO_HINH, duong_dan_chi_so,
                      duong_dan_model, luu_ten_lop)
from tang_cuong import tang_cuong_batch

import tensorflow as tf


# ---------------------------------------------------------------- dữ liệu
def nap_du_lieu(thu_muc_goc, ten_lop=None):
    """Đọc 3 tập train/val/test từ thư mục. Thứ tự lớp = thứ tự bảng chữ cái của thư mục con tập train."""
    def _doc(tap, shuffle, ten_lop_):
        return keras.utils.image_dataset_from_directory(
            os.path.join(thu_muc_goc, tap),
            labels="inferred", label_mode="int",
            class_names=ten_lop_,
            image_size=(KICH_THUOC_ANH, KICH_THUOC_ANH),
            batch_size=BATCH, shuffle=shuffle, seed=SEED,
        )

    ds_train = _doc("train", True, ten_lop)
    ten_lop = ds_train.class_names
    ds_val = _doc("val", False, ten_lop)
    ds_test = _doc("test", False, ten_lop)
    return ds_train, ds_val, ds_test, ten_lop


def tinh_trong_so_lop(ds_train, so_lop):
    """Lớp ít ảnh được trọng số lớn hơn khi tính loss -> bớt thiên vị lớp nhiều ảnh."""
    nhan = np.concatenate([y.numpy() for _, y in ds_train])
    tl = compute_class_weight("balanced", classes=np.arange(so_lop), y=nhan)
    return {i: float(w) for i, w in enumerate(tl)}


def them_tang_cuong(ds, bat_tang_cuong, nhan_ban=1):
    if nhan_ban > 1:
        # Dữ liệu ít: lặp tập train nhiều lần; mỗi lần lặp, ảnh bị biến đổi NGẪU NHIÊN KHÁC NHAU
        # (xoay, tối, mưa, che...) nên mỗi epoch mô hình thấy nhiều biến thể của cùng một ảnh.
        ds = ds.repeat(nhan_ban)
    if bat_tang_cuong:
        ds = ds.map(lambda x, y: (tang_cuong_batch(x), y), num_parallel_calls=tf.data.AUTOTUNE)
    return ds.prefetch(tf.data.AUTOTUNE)


# ---------------------------------------------------------------- huấn luyện
def _callbacks(kien_nhan=6):
    return [
        keras.callbacks.EarlyStopping(monitor="val_loss", patience=kien_nhan, restore_best_weights=True),
        keras.callbacks.ReduceLROnPlateau(monitor="val_loss", factor=0.5, patience=3, min_lr=1e-6),
    ]


def _compile(mh, lr):
    mh.compile(optimizer=keras.optimizers.Adam(lr), loss="sparse_categorical_crossentropy", metrics=["accuracy"])


def luu_mo_hinh_gon(mh, duong_dan):
    """Lưu .keras KHÔNG kèm trạng thái optimizer (Adam lưu thêm 2 bản sao trọng số -> file to gấp ~3 lần).
    Cách làm: nhân bản kiến trúc (chưa compile) rồi chép trọng số sang."""
    ban_sao = keras.Model.from_config(mh.get_config())   # mô hình mới, chưa compile -> không có optimizer
    ban_sao.set_weights(mh.get_weights())
    ban_sao.save(duong_dan)


def _gop_lich_su(*cac_history):
    gop = {}
    for h in cac_history:
        for k, v in h.history.items():
            gop.setdefault(k, []).extend(float(x) for x in v)
    return gop


def ve_duong_cong_hoc(lich_su, duong_dan, tieu_de):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4))
    a1.plot(lich_su["loss"], label="train")
    a1.plot(lich_su["val_loss"], label="val")
    a1.set_title("Loss")
    a1.set_xlabel("epoch")
    a1.legend()
    a2.plot(lich_su["accuracy"], label="train")
    a2.plot(lich_su["val_accuracy"], label="val")
    a2.set_title("Accuracy")
    a2.set_xlabel("epoch")
    a2.legend()
    fig.suptitle(tieu_de)
    fig.tight_layout()
    fig.savefig(duong_dan, dpi=150)
    plt.close(fig)


def huan_luyen_cnn(ds_train, ds_val, so_lop, trong_so_lop, so_epoch):
    mh = kien_truc.xay_cnn_tu_thiet_ke(so_lop)
    _compile(mh, 1e-3)
    h = mh.fit(ds_train, validation_data=ds_val, epochs=so_epoch,
               class_weight=trong_so_lop, callbacks=_callbacks(), verbose=2)
    return mh, _gop_lich_su(h)


def huan_luyen_transfer(ds_train, ds_val, so_lop, trong_so_lop, so_epoch_dau, so_epoch_tinh_chinh, pretrained):
    mh = kien_truc.xay_mobilenetv2(so_lop, dung_trong_so_imagenet=pretrained)
    # Giai đoạn 1: chỉ học đầu phân lớp (thân đóng băng)
    _compile(mh, 1e-3)
    h1 = mh.fit(ds_train, validation_data=ds_val, epochs=so_epoch_dau,
                class_weight=trong_so_lop, callbacks=_callbacks(4), verbose=2)
    # Giai đoạn 2: mở khóa 30 lớp cuối, learning rate rất nhỏ để không phá trọng số ImageNet
    kien_truc.mo_khoa_fine_tune(mh, so_lop_cuoi=30)
    _compile(mh, 1e-5)
    h2 = mh.fit(ds_train, validation_data=ds_val, epochs=so_epoch_tinh_chinh,
                class_weight=trong_so_lop, callbacks=_callbacks(4), verbose=2)
    return mh, _gop_lich_su(h1, h2)


def main():
    ap = argparse.ArgumentParser(description="Huấn luyện mô hình nhận diện biển báo (Chức năng 3)")
    ap.add_argument("--du_lieu", default=DATA_DAY_DU, help="thư mục chứa train/ val/ test/")
    ap.add_argument("--mo_hinh", choices=["cnn", "mobilenetv2", "ca_hai"], default="ca_hai")
    ap.add_argument("--epochs", type=int, default=40, help="số epoch tối đa của CNN tự thiết kế")
    ap.add_argument("--epochs_dau", type=int, default=10, help="transfer: số epoch giai đoạn 1 (thân đóng băng)")
    ap.add_argument("--epochs_tinh_chinh", type=int, default=10, help="transfer: số epoch giai đoạn 2 (fine-tune)")
    ap.add_argument("--khong_tang_cuong", action="store_true", help="tắt tăng cường dữ liệu (thí nghiệm đối chứng)")
    ap.add_argument("--khong_pretrained", action="store_true", help="không dùng trọng số ImageNet")
    ap.add_argument("--nhan_ban", type=int, default=1,
                    help="lặp tập train N lần mỗi epoch (dùng khi ít ảnh, vd 20-50; cần bật tăng cường dữ liệu)")
    ap.add_argument("--hau_to", default="", help="thêm hậu tố vào tên file (vd _khong_tc) để không ghi đè mô hình chính")
    args = ap.parse_args()

    keras.utils.set_random_seed(SEED)

    ds_train, ds_val, ds_test, ten_lop = nap_du_lieu(args.du_lieu)
    so_lop = len(ten_lop)
    print(f"\nCác lớp ({so_lop}): {ten_lop}")
    if so_lop < 10:
        print("CẢNH BÁO: đề yêu cầu tối thiểu 10 loại biển!")
    luu_ten_lop(ten_lop)

    trong_so = tinh_trong_so_lop(ds_train, so_lop)
    train_aug = them_tang_cuong(ds_train, not args.khong_tang_cuong, args.nhan_ban)
    val = them_tang_cuong(ds_val, False)
    print(f"Tăng cường dữ liệu: {'TẮT' if args.khong_tang_cuong else 'BẬT'}")

    ket_qua_chung = {}
    for ten in (["cnn", "mobilenetv2"] if args.mo_hinh == "ca_hai" else [args.mo_hinh]):
        ten_file = TEN_MO_HINH[ten] + args.hau_to
        print(f"\n################ HUẤN LUYỆN: {ten_file} ################")
        if ten == "cnn":
            mh, ls = huan_luyen_cnn(train_aug, val, so_lop, trong_so, args.epochs)
        else:
            mh, ls = huan_luyen_transfer(train_aug, val, so_lop, trong_so, args.epochs_dau,
                                         args.epochs_tinh_chinh, not args.khong_pretrained)

        luu_mo_hinh_gon(mh, duong_dan_model(ten_file))
        ve_duong_cong_hoc(ls, duong_dan_chi_so(ten_file, "curves.png"), f"Quá trình huấn luyện - {ten_file}")
        with open(duong_dan_chi_so(ten_file, "history.json"), "w", encoding="utf-8") as f:
            json.dump(ls, f, indent=2)

        kq = danh_gia.danh_gia_day_du(mh, ten_file, ds_test, ten_lop)
        danh_gia.in_bao_cao(ten_file, kq)
        ket_qua_chung[ten_file] = kq

    print("\n================ TÓM TẮT ================")
    for ten_file, kq in ket_qua_chung.items():
        print(f"{ten_file:<28} accuracy={kq['accuracy']:.4f}  macro-F1={kq['macro_f1']:.4f}")
    print(f"\nĐã lưu mô hình (.keras) vào models/ và kết quả đánh giá vào models/metrics/")


if __name__ == "__main__":
    main()
