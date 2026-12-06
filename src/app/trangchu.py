import csv
import os
import sys
from datetime import datetime
from flask import Flask, jsonify, render_template, render_template_string, request, send_from_directory

APP_DIR = os.path.dirname(os.path.abspath(__file__))
GIAODIEN_TRANGCHU_DIR = os.path.join(APP_DIR, "giaodientrangchu")
CHUCNANG1_DIR = os.path.join(APP_DIR, "chucnang1")
SEARCH_UI_DIR = os.path.join(CHUCNANG1_DIR, "giaodien")
CHUCNANG2_DIR = os.path.join(APP_DIR, "chucnang2")
CHUCNANG3_DIR = os.path.join(APP_DIR, "chucnang3")
MODEL_DIR = os.path.abspath(os.path.join(APP_DIR, "..", "model"))
DATA_SAMPLE_DIR = os.path.abspath(os.path.join(APP_DIR, "..", "..", "data", "sample"))

for p in (CHUCNANG1_DIR, CHUCNANG2_DIR, CHUCNANG3_DIR, MODEL_DIR):
    if p not in sys.path:
        sys.path.insert(0, p)

import N35 as search_mod
import he_chuyen_gia_giao_thong as expert

app = Flask(
    __name__,
    template_folder=os.path.join(CHUCNANG2_DIR, "templates"),
    static_folder=os.path.join(CHUCNANG2_DIR, "static"),
    static_url_path="/static",
)


@app.route("/")
def trang_chu():
    duong_dan = os.path.join(GIAODIEN_TRANGCHU_DIR, "trangchu.html")
    with open(duong_dan, encoding="utf-8") as f:
        return f.read()


@app.route("/trangchu-css/<path:filename>")
def trang_chu_css(filename):
    return send_from_directory(os.path.join(GIAODIEN_TRANGCHU_DIR, "css"), filename)


@app.route("/trangchu-js/<path:filename>")
def trang_chu_js(filename):
    return send_from_directory(os.path.join(GIAODIEN_TRANGCHU_DIR, "js"), filename)


@app.route("/anh-nen/<path:ten_file>")
def lay_anh_nen(ten_file):
    return send_from_directory(DATA_SAMPLE_DIR, ten_file)


# CHỨC NĂNG 1
@app.route("/chucnang1")
def chuc_nang_1():
    danh_sach_tram = sorted(list(search_mod.TaiDanhSachTram().keys()))
    duong_dan = os.path.join(SEARCH_UI_DIR, "dichuyenxanh.html")
    with open(duong_dan, encoding="utf-8") as f:
        noi_dung_html = f.read()
    return render_template_string(noi_dung_html, danh_sach_tram=danh_sach_tram)


@app.route("/css/<path:filename>")
def search_css(filename):
    return send_from_directory(os.path.join(SEARCH_UI_DIR, "css"), filename)


@app.route("/js/<path:filename>")
def search_js(filename):
    return send_from_directory(os.path.join(SEARCH_UI_DIR, "js"), filename)


@app.route("/tim-lo-trinh", methods=["POST"])
def api_tim_lo_trinh():
    dulieu = request.get_json(force=True) or {}
    xs_tre, tg_tre_buyt = search_mod.dudoan_bayes(
        dulieu.get("khung_gio", ""), dulieu.get("thoi_tiet", "")
    )
    ketqua = search_mod.TimDuong(
        dulieu.get("diem_di", ""),
        dulieu.get("diem_den", ""),
        dulieu.get("thuat_toan", "A*"),
        dulieu.get("tieu_chi", "Nhanh nhất"),
        tg_tre_buyt,
    )
    ketqua["xs_tre"] = xs_tre
    ketqua["tg_tre_buyt"] = tg_tre_buyt
    return jsonify(ketqua)


@app.route("/api/lo-trinh-tot-nhat", methods=["POST"])
def api_lo_trinh_tot_nhat():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Dữ liệu tìm lộ trình không hợp lệ."}), 400

    diem_di = str(data.get("diem_di", "")).strip()
    diem_den = str(data.get("diem_den", "")).strip()
    tieu_chi = data.get("tieu_chi", "Nhanh nhất")
    gio_di = data.get("gio_di", "08:00")
    toa_do = search_mod.TaiDanhSachTram()
    if diem_di not in toa_do or diem_den not in toa_do:
        return jsonify({"success": False, "error": "Vui lòng chọn điểm đi và điểm đến hợp lệ."}), 400
    if diem_di == diem_den:
        return jsonify({"success": False, "error": "Điểm đi và điểm đến phải khác nhau."}), 400
    if tieu_chi not in ("Nhanh nhất", "Ít chuyển tuyến nhất", "Rẻ nhất"):
        return jsonify({"success": False, "error": "Tiêu chí tìm đường không hợp lệ."}), 400

    try:
        thoi_diem = datetime.strptime(gio_di, "%H:%M").time()
    except (TypeError, ValueError):
        return jsonify({"success": False, "error": "Giờ khởi hành không hợp lệ."}), 400

    la_gio_cao_diem = 6 <= thoi_diem.hour < 9 or 16 <= thoi_diem.hour < 19
    khung_gio = "Cao điểm" if la_gio_cao_diem else "Bình thường"
    xs_tre, tg_tre = search_mod.dudoan_bayes(khung_gio, "Nắng")
    routes = search_mod.TimTop3Duong(diem_di, diem_den, tieu_chi, tg_tre, 3)
    if not routes:
        return jsonify({"success": False, "error": "Không tìm được lộ trình giữa hai điểm đã chọn."}), 404

    for route in routes:
        route["CacToaDo"] = [
            {"ten": ten, "x": toa_do[ten][0], "y": toa_do[ten][1]}
            for ten in route["CacTram"] if ten in toa_do
        ]
    return jsonify({
        "success": True,
        "routes": routes,
        "gio_di": gio_di,
        "khung_gio": khung_gio,
        "xac_suat_tre": xs_tre,
        "thoi_gian_tre_uoc_tinh": tg_tre,
        "thoi_tiet_gia_dinh": "Nắng",
    })


@app.route("/api/tram")
def api_danh_sach_tram():
    toa_do = search_mod.TaiDanhSachTram()
    return jsonify([{"ten": ten, "x": x, "y": y} for ten, (x, y) in toa_do.items()])


@app.route("/api/tuyen")
def api_danh_sach_tuyen():
    tuyen_list = []
    if os.path.exists(search_mod.FILE_TUYEN):
        with open(search_mod.FILE_TUYEN, mode="r", encoding="utf-8-sig") as file:
            reader = csv.reader(file, delimiter=";")
            next(reader, None)
            for row in reader:
                if len(row) >= 6:
                    ten_tuyen = row[2].strip()
                    low = ten_tuyen.lower()
                    loai = (
                        "dibo"
                        if ("đi bộ" in low or "di bo" in low)
                        else ("metro" if "metro" in low else "buyt")
                    )
                    tuyen_list.append(
                        {
                            "u": row[0].strip(),
                            "v": row[1].strip(),
                            "tuyen": ten_tuyen,
                            "loai": loai,
                        }
                    )
    return jsonify(tuyen_list)


# CHỨC NĂNG 2
@app.route("/chucnang2")
def chuc_nang_2():
    return render_template("index.html")


@app.route("/api/health", methods=["GET"])
def health():
    return jsonify(
        {
            "success": True,
            "message": "Flask đã kết nối với hệ chuyên gia giao thông!",
        }
    )


@app.route("/api/rules", methods=["GET"])
def get_rules():
    rules = []
    for rule in expert.RULES:
        rules.append(
            {
                "rule_id": rule.rule_id,
                "name": rule.name,
                "conditions": rule.conditions,
                "conclusion": rule.conclusion,
                "legal_basis": rule.legal_basis,
                "penalty_min": rule.penalty_min,
                "penalty_max": rule.penalty_max,
                "punishment_form": rule.punishment_form,
                "legal_text": rule.legal_text,
            }
        )
    return jsonify(rules)


@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"success": False, "error": "Dữ liệu gửi lên không hợp lệ."}), 400
    try:
        result = expert.analyze_web_case(data)
        return jsonify({"success": True, "result": result})
    except ValueError as e:
        return jsonify({"success": False, "error": str(e)}), 400
    except Exception:
        app.logger.exception("Lỗi khi phân tích tình huống")
        return jsonify({"success": False, "error": "Đã xảy ra lỗi trong quá trình phân tích."}), 500


@app.route("/api/sample-backward", methods=["GET"])
def sample_backward():
    result = expert.Cau_60km()
    return jsonify({"success": True, "result": result})


# CHỨC NĂNG 3
@app.route("/chucnang3")
def chuc_nang_3():
    duong_dan = os.path.join(CHUCNANG3_DIR, "templates", "nhan-dien-bien-bao.html")
    with open(duong_dan, encoding="utf-8") as f:
        return f.read()


@app.route("/chucnang3-css/<path:filename>")
def chuc_nang_3_css(filename):
    return send_from_directory(os.path.join(CHUCNANG3_DIR, "static", "css"), filename)


@app.route("/chucnang3-js/<path:filename>")
def chuc_nang_3_js(filename):
    return send_from_directory(os.path.join(CHUCNANG3_DIR, "static", "js"), filename)


@app.route("/api/nhan-dien-bien-bao", methods=["POST"])
def api_nhan_dien_bien_bao():
    tep = request.files.get("anh")
    if tep is None or not tep.filename:
        return jsonify({"success": False, "error": "Vui lòng chọn một ảnh biển báo."}), 400

    try:
        from nhan_dien import NhanDienBienBao, chon_mo_hinh_tot_nhat
    except ImportError as loi:
        app.logger.exception("Không thể nạp mô hình Chức năng 3")
        return jsonify({"success": False, "error": f"Thiếu thư viện TensorFlow/Keras: {loi}"}), 503

    try:
        if not hasattr(app, "_cnn_nhan_dien_models"):
            app._cnn_nhan_dien_models = {
                "cnn": NhanDienBienBao("cnn"),
                "mobilenetv2": NhanDienBienBao("mobilenetv2"),
            }
        anh = tep.read()
        ket_qua_cac_model = {
            ten: model.du_doan(anh, top_k=3)
            for ten, model in app._cnn_nhan_dien_models.items()
        }
        model_duoc_chon = chon_mo_hinh_tot_nhat()
        return jsonify({
            "success": True,
            "result": ket_qua_cac_model[model_duoc_chon],
            "results": ket_qua_cac_model,
            "selected_model": model_duoc_chon,
        })
    except FileNotFoundError as loi:
        return jsonify({"success": False, "error": str(loi)}), 503
    except Exception:
        app.logger.exception("Lỗi khi nhận diện ảnh biển báo")
        return jsonify({"success": False, "error": "Không thể xử lý ảnh này. Hãy thử ảnh JPG/PNG rõ hơn."}), 500








if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
    
    
