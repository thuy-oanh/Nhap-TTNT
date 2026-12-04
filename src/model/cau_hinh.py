# Chức năng 3 - Nhận diện biển báo giao thông Việt Nam (CNN, TensorFlow/Keras)
# File: cau_hinh.py - hằng số và đường dẫn dùng chung cho toàn bộ Chức năng 3.
# Người phụ trách: <ĐIỀN TÊN THÀNH VIÊN>
# AI-assisted: Claude (Anthropic) - nhóm đã đọc, chạy lại và chỉnh sửa (khai báo trong Mẫu 04)
import json
import os

# ---------------------------------------------------------------- đường dẫn
THU_MUC_MODEL_SRC = os.path.dirname(os.path.abspath(__file__))          # src/model
THU_MUC_GOC = os.path.abspath(os.path.join(THU_MUC_MODEL_SRC, "..", ".."))  # thư mục gốc dự án

DATA_DAY_DU = os.path.join(THU_MUC_GOC, "data", "bienbao")              # train/ val/ test/ (KHÔNG đưa lên git)
DATA_NGOAI = os.path.join(THU_MUC_GOC, "data", "ngoai")                      # ảnh thật nhóm tự chụp, đã cắt sát biển
DATA_MAU = os.path.join(THU_MUC_GOC, "data", "sample", "bienbao")       # dữ liệu mẫu nhỏ cho demo.py (đưa lên git)
THU_MUC_MODEL = os.path.join(THU_MUC_GOC, "models")                     # nơi lưu file .keras
THU_MUC_CHI_SO = os.path.join(THU_MUC_MODEL, "metrics")                 # json + png kết quả đánh giá
FILE_TEN_LOP = os.path.join(THU_MUC_MODEL, "class_names.json")          # thứ tự lớp lúc huấn luyện

# ---------------------------------------------------------------- tham số chung
KICH_THUOC_ANH = 96     # ảnh được co về 96x96 (MobileNetV2 hỗ trợ 96/128/160/192/224)
BATCH = 32
SEED = 35               # cố định để chạy lại ra cùng kết quả
NGUONG_TIN_CAY = 0.60   # dưới ngưỡng này, ứng dụng nên cảnh báo "không chắc chắn"
DUOI_ANH = (".jpg", ".jpeg", ".png", ".bmp", ".webp")

# hai mô hình bắt buộc theo đề: CNN tự thiết kế + transfer learning
TEN_MO_HINH = {
    "cnn": "cnn_tu_thiet_ke",
    "mobilenetv2": "mobilenetv2_transfer",
}


def duong_dan_model(ten):
    """models/<ten>.keras"""
    return os.path.join(THU_MUC_MODEL, TEN_MO_HINH.get(ten, ten) + ".keras")


def duong_dan_chi_so(ten, hau_to):
    """models/metrics/<ten>_<hau_to>  (vd: cnn_tu_thiet_ke_metrics.json)"""
    os.makedirs(THU_MUC_CHI_SO, exist_ok=True)
    return os.path.join(THU_MUC_CHI_SO, f"{TEN_MO_HINH.get(ten, ten)}_{hau_to}")


def luu_ten_lop(ten_lop):
    os.makedirs(THU_MUC_MODEL, exist_ok=True)
    with open(FILE_TEN_LOP, "w", encoding="utf-8") as f:
        json.dump(list(ten_lop), f, ensure_ascii=False, indent=2)


def doc_ten_lop():
    with open(FILE_TEN_LOP, encoding="utf-8") as f:
        return json.load(f)
