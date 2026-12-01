import os
from flask import Flask, render_template, request, jsonify
import he_chuyen_gia_giao_thong as expert

app = Flask(__name__)


# Trang giao diện chính
@app.route("/")
def index():
    return render_template("index.html")


# API kiểm tra kết nối
@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "success": True,
        "message": "Flask đã kết nối với hệ chuyên gia giao thông!"
    })


# API lấy danh sách 20 luật
@app.route("/api/rules", methods=["GET"])
def get_rules():
    rules = []

    for rule in expert.RULES:
        rules.append({
            "rule_id": rule.rule_id,
            "name": rule.name,
            "conditions": rule.conditions,
            "conclusion": rule.conclusion,
            "legal_basis": rule.legal_basis,
            "penalty_min": rule.penalty_min,
            "penalty_max": rule.penalty_max,
            "punishment_form": rule.punishment_form,
            "legal_text": rule.legal_text
        })

    return jsonify(rules)


# API phân tích tình huống giao thông
@app.route("/api/analyze", methods=["POST"])
def analyze():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "success": False,
            "error": "Dữ liệu gửi lên không hợp lệ."
        }), 400

    try:
        result = expert.analyze_web_case(data)

        return jsonify({
            "success": True,
            "result": result
        })

    except ValueError as e:
        return jsonify({
            "success": False,
            "error": str(e)
        }), 400

    except Exception as e:
        app.logger.exception("Lỗi khi phân tích tình huống")
        return jsonify({
            "success": False,
            "error": "Đã xảy ra lỗi trong quá trình phân tích."
        }), 500

@app.route("/api/sample-backward", methods=["GET"])
def sample_backward():
    result = expert.Cau_60km()

    return jsonify({
        "success": True,
        "result": result
    })


if __name__ == "__main__":
    cong = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=cong, debug=False)

