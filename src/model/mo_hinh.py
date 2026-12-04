# Chức năng 3 - hai kiến trúc: (1) CNN tự thiết kế, (2) MobileNetV2 transfer learning.
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
#
# Cả hai mô hình nhận ảnh RGB thô giá trị 0..255 (bước chuẩn hóa nằm TRONG mô hình),
# nên khi suy luận không cần tự chia 255 -> file .keras dùng độc lập được.
import keras
from keras import layers

from cau_hinh import KICH_THUOC_ANH


# ---------------------------------------------------------------- 1. CNN TỰ THIẾT KẾ
def _khoi_conv(x, so_loc, ti_le_dropout):
    """Một khối: [Conv3x3 -> BatchNorm -> ReLU] x2 -> MaxPool -> Dropout.
    Hai conv 3x3 liên tiếp có vùng nhìn 5x5 nhưng ít tham số hơn một conv 5x5."""
    for _ in range(2):
        x = layers.Conv2D(so_loc, 3, padding="same", use_bias=False)(x)
        x = layers.BatchNormalization(momentum=0.9)(x)   # 0.9 (mặc định 0.99): thống kê hội tụ nhanh khi tập dữ liệu nhỏ
        x = layers.Activation("relu")(x)
    x = layers.MaxPooling2D(2)(x)
    return layers.Dropout(ti_le_dropout)(x)


def xay_cnn_tu_thiet_ke(so_lop, kich_thuoc=KICH_THUOC_ANH):
    """4 khối conv (32-64-128-256 bộ lọc) -> GlobalAveragePooling -> Dense(128) -> softmax.
    GlobalAveragePooling thay cho Flatten để giảm mạnh số tham số, hạn chế quá khớp."""
    vao = keras.Input((kich_thuoc, kich_thuoc, 3), name="anh")
    x = layers.Rescaling(1.0 / 255.0)(vao)                # chuẩn hóa về [0,1]
    for so_loc, dropout in [(32, 0.10), (64, 0.15), (128, 0.20), (256, 0.25)]:
        x = _khoi_conv(x, so_loc, dropout)
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dense(128, activation="relu")(x)
    x = layers.Dropout(0.4)(x)
    ra = layers.Dense(so_lop, activation="softmax", name="phan_lop")(x)
    return keras.Model(vao, ra, name="cnn_tu_thiet_ke")


# ---------------------------------------------------------------- 2. TRANSFER LEARNING
def xay_mobilenetv2(so_lop, kich_thuoc=KICH_THUOC_ANH, dung_trong_so_imagenet=True):
    """MobileNetV2 (tiền huấn luyện ImageNet) + đầu phân lớp mới.
    Giai đoạn 1: đóng băng toàn bộ phần thân, chỉ học đầu phân lớp.
    Giai đoạn 2 (hàm mo_khoa_fine_tune): mở khóa các lớp cuối của thân để tinh chỉnh."""
    than = keras.applications.MobileNetV2(
        input_shape=(kich_thuoc, kich_thuoc, 3),
        include_top=False,
        weights="imagenet" if dung_trong_so_imagenet else None,
    )
    than.trainable = False

    vao = keras.Input((kich_thuoc, kich_thuoc, 3), name="anh")
    x = layers.Rescaling(1.0 / 127.5, offset=-1.0)(vao)   # MobileNetV2 yêu cầu đầu vào trong [-1,1]
    x = than(x, training=False)                            # training=False: giữ BatchNorm ở chế độ suy luận
    x = layers.GlobalAveragePooling2D()(x)
    x = layers.Dropout(0.3)(x)
    ra = layers.Dense(so_lop, activation="softmax", name="phan_lop")(x)
    return keras.Model(vao, ra, name="mobilenetv2_transfer")


def mo_khoa_fine_tune(mo_hinh, so_lop_cuoi=30):
    """Mở khóa `so_lop_cuoi` lớp cuối của thân MobileNetV2 (trừ BatchNorm) để fine-tune.
    PHẢI compile lại mô hình (với learning rate nhỏ) sau khi gọi hàm này."""
    than = next(l for l in mo_hinh.layers if isinstance(l, keras.Model))
    than.trainable = True
    for lop in than.layers[:-so_lop_cuoi]:
        lop.trainable = False
    for lop in than.layers:
        if isinstance(lop, layers.BatchNormalization):
            lop.trainable = False
    return than
