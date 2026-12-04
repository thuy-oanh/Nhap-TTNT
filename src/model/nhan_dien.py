# Chức năng 3 - nhận diện một ảnh biển báo bằng mô hình đã huấn luyện. Đây là cầu nối sang Chức năng 4.
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
#
# Cách dùng trong Chức năng 4 (Flask):
#     from nhan_dien import NhanDienBienBao
#     nd = NhanDienBienBao()                       # nạp mô hình MỘT lần khi khởi động app
#     kq = nd.du_doan(request.files["anh"].read()) # nhận bytes, đường dẫn, PIL.Image hoặc numpy
#     kq["ten"], kq["y_nghia"], kq["do_tin_cay"], kq["dieu_kien_vi_pham"], kq["canh_bao"]
import io
import json
import os

import keras
import numpy as np
import tensorflow as tf
from PIL import Image

from cau_hinh import (NGUONG_TIN_CAY, THU_MUC_CHI_SO, TEN_MO_HINH, doc_ten_lop, duong_dan_model)
from thong_tin_bien import tra_cuu


def chon_mo_hinh_tot_nhat():
    """Chọn mô hình có macro-F1 cao nhất trên tập test (đọc từ models/metrics/*_metrics.json).
    Không có file metrics thì mặc định dùng MobileNetV2."""
    tot_nhat, f1_tot = "mobilenetv2", -1.0
    for ten, ten_file in TEN_MO_HINH.items():
        fm = os.path.join(THU_MUC_CHI_SO, f"{ten_file}_metrics.json")
        if os.path.exists(duong_dan_model(ten)) and os.path.exists(fm):
            with open(fm, encoding="utf-8") as f:
                f1 = json.load(f)["macro_f1"]
            if f1 > f1_tot:
                tot_nhat, f1_tot = ten, f1
    return tot_nhat


def _thanh_mang_anh(anh):
    """Chấp nhận đường dẫn / bytes / PIL.Image / numpy -> numpy RGB uint8 [H,W,3]."""
    if isinstance(anh, (str, os.PathLike)):
        anh = Image.open(anh)
    elif isinstance(anh, (bytes, bytearray)):
        anh = Image.open(io.BytesIO(anh))
    if isinstance(anh, Image.Image):
        return np.array(anh.convert("RGB"))
    mang = np.asarray(anh)
    if mang.ndim == 2:
        mang = np.stack([mang] * 3, axis=-1)
    return mang[..., :3].astype(np.uint8)


class NhanDienBienBao:
    def __init__(self, ten_mo_hinh=None):
        self.ten_mo_hinh = ten_mo_hinh or chon_mo_hinh_tot_nhat()
        duong_dan = duong_dan_model(self.ten_mo_hinh)
        if not os.path.exists(duong_dan):
            raise FileNotFoundError(
                f"Không thấy {duong_dan}. Hãy huấn luyện trước: python src/model/huan_luyen.py")
        self.mo_hinh = keras.models.load_model(duong_dan, compile=False)
        self.ten_lop = doc_ten_lop()
        self.kich_thuoc = self.mo_hinh.input_shape[1]

    def _tien_xu_ly(self, mang):
        # cùng cách co ảnh với lúc huấn luyện (bilinear); chuẩn hóa nằm sẵn trong mô hình
        x = tf.image.resize(tf.convert_to_tensor(mang, tf.float32), (self.kich_thuoc, self.kich_thuoc))
        return x[None, ...]

    def du_doan(self, anh, top_k=3):
        xs = self.mo_hinh(self._tien_xu_ly(_thanh_mang_anh(anh)), training=False).numpy()[0]
        thu_tu = np.argsort(xs)[::-1][:top_k]

        tt = tra_cuu(self.ten_lop[thu_tu[0]])
        do_tin_cay = float(xs[thu_tu[0]])
        return {
            **tt,                                   # ma, ten, y_nghia, dieu_kien_vi_pham
            "do_tin_cay": round(do_tin_cay, 4),
            "canh_bao": None if do_tin_cay >= NGUONG_TIN_CAY
            else f"Độ tin cậy thấp (<{NGUONG_TIN_CAY:.0%}): ảnh có thể không phải biển báo trong tập nhận diện, hãy chụp lại rõ hơn.",
            "top_k": [
                {"ma": tra_cuu(self.ten_lop[i])["ma"], "ten": tra_cuu(self.ten_lop[i])["ten"],
                 "xac_suat": round(float(xs[i]), 4)}
                for i in thu_tu
            ],
            "mo_hinh": self.ten_mo_hinh,
        }
