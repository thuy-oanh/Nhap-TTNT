# Chức năng 3 - tăng cường dữ liệu mô phỏng điều kiện thật: tối, mưa, nghiêng, bị che một phần.
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
#
# Quy ước: ảnh là tensor float32 kích thước [B, H, W, 3], giá trị 0..255.
# Mỗi hàm tự quyết định ngẫu nhiên TỪNG ẢNH trong batch có bị biến đổi hay không (tham số p).
#
# KHÔNG dùng lật ngang (horizontal flip): lật "Cấm rẽ trái" sẽ thành "Cấm rẽ phải",
# tức là tự tạo ra nhãn sai. Đây là điểm nên nêu trong báo cáo (Chương 4).
import keras
import tensorflow as tf


def _co_ap_dung(p, b):
    """Mặt nạ [B,1,1,1]: 1.0 nếu ảnh đó được áp dụng biến đổi (xác suất p), ngược lại 0.0."""
    return tf.cast(tf.random.uniform([b, 1, 1, 1]) < p, tf.float32)


# ---------------------------------------------------------------- 1. TỐI
def lam_toi(x, p=0.3, he_so_min=0.25, he_so_max=0.65):
    """Mô phỏng thiếu sáng (chiều tối, đường ít đèn): nhân độ sáng với hệ số < 1 và thêm nhiễu cảm biến."""
    b = tf.shape(x)[0]
    ap = _co_ap_dung(p, b)
    he_so = tf.random.uniform([b, 1, 1, 1], he_so_min, he_so_max)
    he_so = ap * he_so + (1.0 - ap)                     # ảnh không bị chọn -> hệ số 1
    nhieu = tf.random.normal(tf.shape(x), stddev=6.0) * ap
    return tf.clip_by_value(x * he_so + nhieu, 0.0, 255.0)


# ---------------------------------------------------------------- 2. MƯA
def them_mua(x, p=0.3, mat_do=0.02, do_dai=9):
    """Mô phỏng mưa: (1) làm mờ nhẹ như kính/ống kính ướt, (2) thêm các vệt mưa sáng chéo."""
    b = tf.shape(x)[0]
    h, w = tf.shape(x)[1], tf.shape(x)[2]
    ap = _co_ap_dung(p, b)

    giot = tf.cast(tf.random.uniform([b, h, w, 1]) < mat_do, tf.float32)     # các điểm "hạt mưa"
    nhan = tf.reshape(tf.eye(do_dai), [do_dai, do_dai, 1, 1])               # nhân đường chéo -> kéo hạt thành vệt
    vet = tf.clip_by_value(tf.nn.conv2d(giot, nhan, strides=1, padding="SAME"), 0.0, 1.0)

    mo = tf.nn.avg_pool2d(x, ksize=3, strides=1, padding="SAME")
    anh = 0.6 * x + 0.4 * mo                                                # mờ nhẹ
    anh = anh * (1.0 - 0.55 * vet) + 0.55 * vet * 210.0                     # vệt mưa màu xám sáng
    anh = tf.clip_by_value(anh * 0.92, 0.0, 255.0)                          # trời mưa hơi tối hơn
    return ap * anh + (1.0 - ap) * x


# ---------------------------------------------------------------- 3. BỊ CHE MỘT PHẦN
def che_mot_phan(x, p=0.3, ti_le_max=0.30):
    """Mô phỏng bị che (cành cây, xe khác, dán quảng cáo): vẽ 1 hình chữ nhật màu ngẫu nhiên, diện tích 5%..ti_le_max."""
    b = tf.shape(x)[0]
    h, w = tf.shape(x)[1], tf.shape(x)[2]
    ap = _co_ap_dung(p, b)

    dien_tich = tf.random.uniform([b, 1, 1, 1], 0.05, ti_le_max)            # tỉ lệ diện tích bị che
    ti_le_canh = tf.random.uniform([b, 1, 1, 1], 0.5, 2.0)                  # dài/rộng của hình chữ nhật
    cao = tf.minimum(tf.sqrt(dien_tich * ti_le_canh), 1.0)
    rong = tf.minimum(tf.sqrt(dien_tich / ti_le_canh), 1.0)
    cy = tf.random.uniform([b, 1, 1, 1])
    cx = tf.random.uniform([b, 1, 1, 1])

    ys = (tf.range(h, dtype=tf.float32) + 0.5) / tf.cast(h, tf.float32)
    xs = (tf.range(w, dtype=tf.float32) + 0.5) / tf.cast(w, tf.float32)
    ys = tf.reshape(ys, [1, -1, 1, 1])
    xs = tf.reshape(xs, [1, 1, -1, 1])
    vung = tf.cast((tf.abs(ys - cy) < cao / 2.0) & (tf.abs(xs - cx) < rong / 2.0), tf.float32)  # [B,H,W,1]
    vung = vung * ap

    mau = tf.random.uniform([b, 1, 1, 3], 0.0, 255.0)
    return x * (1.0 - vung) + mau * vung


# ---------------------------------------------------------------- 4. NGHIÊNG / DỊCH / PHÓNG
_HINH_HOC = keras.Sequential(
    [
        keras.layers.RandomRotation(0.05, fill_mode="nearest"),          # xoay tối đa ~ +-18 độ
        keras.layers.RandomTranslation(0.08, 0.08, fill_mode="nearest"),  # dịch tối đa 8%
        keras.layers.RandomZoom(0.15, fill_mode="nearest"),               # phóng/thu tối đa 15%
    ],
    name="hinh_hoc",
)


def doi_do_sang(x, p=0.5):
    """Thay đổi nhẹ độ sáng / tương phản (ánh nắng, bóng râm)."""
    b = tf.shape(x)[0]
    ap = _co_ap_dung(p, b)
    sang = tf.random.uniform([b, 1, 1, 1], 0.75, 1.25)
    tuong_phan = tf.random.uniform([b, 1, 1, 1], 0.75, 1.25)
    tb = tf.reduce_mean(x, axis=[1, 2, 3], keepdims=True)
    anh = (x - tb) * tuong_phan + tb * sang
    anh = tf.clip_by_value(anh, 0.0, 255.0)
    return ap * anh + (1.0 - ap) * x


# ---------------------------------------------------------------- GHÉP LẠI
def tang_cuong_batch(x):
    """Dùng khi HUẤN LUYỆN: ghép tất cả biến đổi (mỗi biến đổi xảy ra ngẫu nhiên theo xác suất riêng)."""
    x = _HINH_HOC(x, training=True)
    x = doi_do_sang(x)
    x = lam_toi(x)
    x = them_mua(x)
    x = che_mot_phan(x)
    return x


# Dùng khi ĐÁNH GIÁ độ bền: áp dụng MỘT điều kiện với cường độ cố định lên TOÀN BỘ ảnh test.
DIEU_KIEN_DANH_GIA = ["goc", "toi", "mua", "nghieng", "che"]


def ap_dieu_kien(x, kieu):
    if kieu == "goc":
        return x
    if kieu == "toi":
        return lam_toi(x, p=1.0, he_so_min=0.30, he_so_max=0.30)
    if kieu == "mua":
        return them_mua(x, p=1.0)
    if kieu == "nghieng":
        xoay = keras.layers.RandomRotation((0.055, 0.055), fill_mode="nearest")   # cố định ~ 20 độ
        return xoay(x, training=True)
    if kieu == "che":
        return che_mot_phan(x, p=1.0, ti_le_max=0.30)
    raise ValueError(f"Điều kiện không hợp lệ: {kieu}")
