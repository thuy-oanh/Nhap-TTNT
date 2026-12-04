# Chức năng 3 - đánh giá mô hình: accuracy, precision/recall/F1 từng lớp, ma trận nhầm lẫn,
# các cặp biển hay bị nhầm, và độ bền khi gặp điều kiện xấu (tối, mưa, nghiêng, bị che).
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
import json

import keras
import matplotlib

matplotlib.use("Agg")  # vẽ ra file, không cần cửa sổ
import matplotlib.pyplot as plt
import numpy as np
from sklearn.metrics import confusion_matrix, precision_recall_fscore_support

from cau_hinh import SEED, duong_dan_chi_so
from tang_cuong import DIEU_KIEN_DANH_GIA, ap_dieu_kien


def du_doan_toan_bo(mo_hinh, ds, kieu_dieu_kien="goc"):
    """Chạy mô hình trên cả tập (ds KHÔNG được shuffle). Trả về (nhãn thật, nhãn dự đoán)."""
    y_that, y_dd = [], []
    for x, y in ds:
        x = ap_dieu_kien(x, kieu_dieu_kien)
        xs = mo_hinh(x, training=False).numpy()
        y_that.append(y.numpy())
        y_dd.append(np.argmax(xs, axis=1))
    return np.concatenate(y_that), np.concatenate(y_dd)


def tinh_chi_so(y_that, y_dd, ten_lop, so_cap_nham=10):
    n = len(ten_lop)
    nhan = list(range(n))
    p, r, f1, ho_tro = precision_recall_fscore_support(y_that, y_dd, labels=nhan, zero_division=0)
    cm = confusion_matrix(y_that, y_dd, labels=nhan)

    tung_lop = {
        ten_lop[i]: {
            "precision": round(float(p[i]), 4),
            "recall": round(float(r[i]), 4),
            "f1": round(float(f1[i]), 4),
            "so_anh": int(ho_tro[i]),
        }
        for i in range(n)
    }

    # các cặp (thật -> dự đoán sai) nhiều nhất
    cap_nham = []
    for i in range(n):
        for j in range(n):
            if i != j and cm[i, j] > 0:
                cap_nham.append(
                    {
                        "that": ten_lop[i],
                        "du_doan": ten_lop[j],
                        "so_anh": int(cm[i, j]),
                        "ti_le_trong_lop": round(float(cm[i, j] / max(ho_tro[i], 1)), 4),
                    }
                )
    cap_nham.sort(key=lambda c: c["so_anh"], reverse=True)

    return {
        "accuracy": round(float(np.mean(y_that == y_dd)), 4),
        "macro_precision": round(float(np.mean(p)), 4),
        "macro_recall": round(float(np.mean(r)), 4),
        "macro_f1": round(float(np.mean(f1)), 4),
        "so_anh_test": int(len(y_that)),
        "tung_lop": tung_lop,
        "ma_tran_nham_lan": cm.tolist(),
        "ten_lop": list(ten_lop),
        "cap_hay_nham": cap_nham[:so_cap_nham],
    }


def ve_ma_tran_nham_lan(cm, ten_lop, duong_dan, tieu_de):
    cm = np.array(cm)
    n = len(ten_lop)
    fig, ax = plt.subplots(figsize=(max(6, n * 0.7), max(5, n * 0.65)))
    ax.imshow(cm, cmap="Blues")
    ax.set_xticks(range(n))
    ax.set_yticks(range(n))
    ax.set_xticklabels(ten_lop, rotation=60, ha="right")
    ax.set_yticklabels(ten_lop)
    ax.set_xlabel("Dự đoán")
    ax.set_ylabel("Thực tế")
    ax.set_title(tieu_de)
    nguong = cm.max() / 2.0 if cm.max() > 0 else 0
    for i in range(n):
        for j in range(n):
            if cm[i, j] > 0:
                ax.text(j, i, int(cm[i, j]), ha="center", va="center",
                        color="white" if cm[i, j] > nguong else "black", fontsize=8)
    fig.tight_layout()
    fig.savefig(duong_dan, dpi=150)
    plt.close(fig)


def danh_gia_theo_dieu_kien(mo_hinh, ds, ten_lop):
    """Accuracy / macro-F1 của CÙNG mô hình khi toàn bộ ảnh test bị tối / mưa / nghiêng / che. Dùng cho Chương 4."""
    ket_qua = {}
    for kieu in DIEU_KIEN_DANH_GIA:
        keras.utils.set_random_seed(SEED)     # cùng nhiễu cho mọi mô hình -> so sánh công bằng
        y_that, y_dd = du_doan_toan_bo(mo_hinh, ds, kieu)
        cs = tinh_chi_so(y_that, y_dd, ten_lop, so_cap_nham=0)
        ket_qua[kieu] = {"accuracy": cs["accuracy"], "macro_f1": cs["macro_f1"]}
    return ket_qua


def danh_gia_day_du(mo_hinh, ten, ds_test, ten_lop):
    """Đánh giá trên tập test, lưu models/metrics/<ten>_metrics.json và <ten>_confusion.png."""
    y_that, y_dd = du_doan_toan_bo(mo_hinh, ds_test)
    kq = tinh_chi_so(y_that, y_dd, ten_lop)
    kq["do_ben_theo_dieu_kien"] = danh_gia_theo_dieu_kien(mo_hinh, ds_test, ten_lop)
    kq["so_tham_so"] = int(mo_hinh.count_params())

    with open(duong_dan_chi_so(ten, "metrics.json"), "w", encoding="utf-8") as f:
        json.dump(kq, f, ensure_ascii=False, indent=2)
    ve_ma_tran_nham_lan(kq["ma_tran_nham_lan"], ten_lop, duong_dan_chi_so(ten, "confusion.png"),
                        f"Ma trận nhầm lẫn - {ten}")
    return kq


def in_bao_cao(ten, kq, in_ma_tran=False):
    """In kết quả gọn trên Terminal (dùng trong huan_luyen.py và demo)."""
    print(f"\n  === {ten} ===  ({kq['so_anh_test']} ảnh, {kq.get('so_tham_so', '?')} tham số)")
    print(f"  Accuracy: {kq['accuracy']:.4f} | macro-Precision: {kq['macro_precision']:.4f} | "
          f"macro-Recall: {kq['macro_recall']:.4f} | macro-F1: {kq['macro_f1']:.4f}")
    print(f"  {'Lớp':<10}{'Precision':>10}{'Recall':>10}{'F1':>10}{'Số ảnh':>9}")
    for lop, v in kq["tung_lop"].items():
        print(f"  {lop:<10}{v['precision']:>10.3f}{v['recall']:>10.3f}{v['f1']:>10.3f}{v['so_anh']:>9}")
    if kq["cap_hay_nham"]:
        print("  Các cặp biển hay bị nhầm (thật -> dự đoán):")
        for c in kq["cap_hay_nham"][:5]:
            print(f"    {c['that']:<8} -> {c['du_doan']:<8} {c['so_anh']:>3} ảnh ({c['ti_le_trong_lop']:.1%} của lớp)")
    else:
        print("  Không có ảnh nào bị nhầm lớp.")
    if "do_ben_theo_dieu_kien" in kq:
        print("  Độ bền theo điều kiện (accuracy):  " + " | ".join(
            f"{k}: {v['accuracy']:.3f}" for k, v in kq["do_ben_theo_dieu_kien"].items()))
