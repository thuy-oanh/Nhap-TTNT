import csv
import os
import sys
from flask import Flask, jsonify, render_template, render_template_string, request, send_from_directory

APP_DIR = os.path.dirname(os.path.abspath(__file__))
GIAODIEN_TRANGCHU_DIR = os.path.join(APP_DIR, "giaodientrangchu")
CHUCNANG1_DIR = os.path.join(APP_DIR, "chucnang1")
SEARCH_UI_DIR = os.path.join(CHUCNANG1_DIR, "giaodien")
CHUCNANG2_DIR = os.path.join(APP_DIR, "chucnang2")
DATA_SAMPLE_DIR = os.path.abspath(os.path.join(APP_DIR, "..", "..", "data", "sample"))

for p in (CHUCNANG1_DIR, CHUCNANG2_DIR):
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








if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
    
    
