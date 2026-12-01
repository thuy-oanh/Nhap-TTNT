

from dataclasses import dataclass # Thư viện dataclasses để định nghĩa lớp dữ liệu
from typing import Dict, List, Optional, Set, Tuple # Thư viện typing để định nghĩa kiểu dữ liệu


@dataclass
class Rule:
    rule_id: str
    name: str
    conditions: Tuple[str, ...]
    conclusion: str
    legal_basis: str
    penalty_min: int
    penalty_max: int
    punishment_form: str
    legal_text: str


RULES: List[Rule] = [ # Danh sách các luật logic được định nghĩa bằng lớp Rule
    Rule("R01", "Không chấp hành biển báo/vạch kẻ đường",
         ("xe_mo_to_hoac_gan_may", "khong_chap_hanh_bien_bao"), "vp_d7_k1_a",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 1 điểm a",
         200_000, 400_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Không chấp hành hiệu lệnh, chỉ dẫn của biển báo hiệu, vạch kẻ đường."),
    Rule("R02", "Không có tín hiệu khi vượt xe",
         ("xe_mo_to_hoac_gan_may", "vuot_khong_bao_hieu"), "vp_d7_k1_b",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 1 điểm b",
         200_000, 400_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Không có tín hiệu trước khi vượt hoặc có tín hiệu vượt xe nhưng không sử dụng trong suốt quá trình vượt xe."),
    Rule("R03", "Người được chở sử dụng ô (dù)",
         ("xe_mo_to_hoac_gan_may", "nguoi_duoc_cho_su_dung_o"), "vp_d7_k1_d",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 1 điểm d",
         200_000, 400_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Chở người ngồi trên xe sử dụng ô (dù)."),
    Rule("R04", "Chuyển làn sai quy định",
         ("xe_mo_to_hoac_gan_may", "chuyen_lan_sai"), "vp_d7_k1_e",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 1 điểm e",
         200_000, 400_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Chuyển làn đường không đúng nơi cho phép hoặc không có tín hiệu báo trước hoặc chuyển làn đường không đúng quy định mỗi lần chuyển làn đường chỉ được phép chuyển sang một làn đường liền kề."),
    Rule("R05", "Không sử dụng đèn chiếu sáng khi phải sử dụng",
         ("xe_mo_to_hoac_gan_may", "khong_su_dung_den"), "vp_d7_k1_g",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 1 điểm g",
         200_000, 400_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Không sử dụng đèn chiếu sáng trong thời gian từ 18 giờ ngày hôm trước đến 06 giờ ngày hôm sau hoặc khi có sương mù, khói, bụi, trời mưa, thời tiết xấu làm hạn chế tầm nhìn."),
    Rule("R06", "Sử dụng còi trong giờ cấm tại khu đông dân cư",
         ("xe_mo_to_hoac_gan_may", "coi_gio_cam_kdc"), "vp_d7_k1_i",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 1 điểm i",
         200_000, 400_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Sử dụng còi trong thời gian từ 22 giờ ngày hôm trước đến 05 giờ ngày hôm sau trong khu đông dân cư, khu vực cơ sở khám bệnh, chữa bệnh, trừ các xe ưu tiên đang đi làm nhiệm vụ theo quy định."),
    Rule("R07", "Chạy quá tốc độ từ 05 km/h đến dưới 10 km/h",
         ("xe_mo_to_hoac_gan_may", "qua_toc_do_5_den_duoi_10"), "vp_d7_k2_b",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 2 điểm b",
         400_000, 600_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Điều khiển xe chạy quá tốc độ quy định từ 05 km/h đến dưới 10 km/h."),
    Rule("R08", "Không đội mũ bảo hiểm hoặc không cài quai đúng quy cách",
         ("xe_mo_to_hoac_gan_may", "khong_doi_mu"), "vp_d7_k2_h",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 2 điểm h",
         400_000, 600_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Không đội mũ bảo hiểm cho người đi mô tô, xe máy hoặc đội mũ bảo hiểm cho người đi mô tô, xe máy không cài quai đúng quy cách khi điều khiển xe tham gia giao thông trên đường bộ."),
    Rule("R09", "Chở người ngồi trên xe không đội mũ bảo hiểm",
         ("xe_mo_to_hoac_gan_may", "nguoi_ngoi_sau_khong_mu"), "vp_d7_k2_i",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 2 điểm i",
         400_000, 600_000,
         "Phạt tiền chính (trừ trường hợp chở người bệnh đi cấp cứu, trẻ em dưới 06 tuổi, áp giải người có hành vi vi phạm pháp luật).",
         "Chở người ngồi trên xe không đội mũ bảo hiểm cho người đi mô tô, xe máy hoặc đội mũ bảo hiểm cho người đi mô tô, xe máy không cài quai đúng quy cách."),
    Rule("R10", "Chở theo từ 03 người trở lên trên xe",
         ("xe_mo_to_hoac_gan_may", "cho_tu_3_nguoi"), "vp_d7_k3_b",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 3 điểm b",
         600_000, 800_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Chở theo từ 03 người trở lên trên xe."),
    Rule("R11", "Dừng xe, đỗ xe trên cầu",
         ("xe_mo_to_hoac_gan_may", "dung_do_tren_cau"), "vp_d7_k3_c",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 3 điểm c",
         600_000, 800_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Dừng xe, đỗ xe trên cầu."),
    Rule("R12", "Đi không đúng phần đường/làn đường",
         ("xe_mo_to_hoac_gan_may", "di_sai_phan_duong"), "vp_d7_k3_d",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 3 điểm d",
         600_000, 800_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Điều khiển xe không đi bên phải theo chiều đi của mình; đi không đúng phần đường, làn đường quy định (làn cùng chiều hoặc làn ngược chiều); điều khiển xe đi qua dải phân cách cố định ở giữa hai phần đường xe chạy."),
    Rule("R13", "Chạy trong hầm đường bộ không sử dụng đèn chiếu sáng gần",
         ("xe_mo_to_hoac_gan_may", "vao_ham_khong_bat_den_gan"), "vp_d7_k3_h",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 3 điểm h",
         600_000, 800_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Chạy trong hầm đường bộ không sử dụng đèn chiếu sáng gần."),
    Rule("R14", "Chạy quá tốc độ từ 10 km/h đến 20 km/h",
         ("xe_mo_to_hoac_gan_may", "qua_toc_do_10_den_20"), "vp_d7_k4_a",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 4 điểm a",
         800_000, 1_000_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Điều khiển xe chạy quá tốc độ quy định từ 10 km/h đến 20 km/h."),
    Rule("R15", "Sử dụng ô (dù), thiết bị âm thanh hoặc điện thoại khi lái xe",
         ("xe_mo_to_hoac_gan_may", "dung_dien_thoai_hoac_o_am_thanh"), "vp_d7_k4_dd",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 4 điểm đ",
         800_000, 1_000_000,
         "Phạt tiền chính (không trừ điểm GPLX theo Điều 7 khoản 13).",
         "Người đang điều khiển xe sử dụng ô (dù), thiết bị âm thanh (trừ thiết bị trợ thính), dùng tay cầm và sử dụng điện thoại hoặc các thiết bị điện tử khác."),
    Rule("R16", "Không chấp hành hiệu lệnh của đèn tín hiệu giao thông",
         ("xe_mo_to_hoac_gan_may", "vuot_den_do"), "vp_d7_k7_c",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 7 điểm c",
         4_000_000, 6_000_000,
         "Phạt tiền chính và trừ 04 điểm giấy phép lái xe (Điều 7 khoản 13 điểm b).",
         "Không chấp hành hiệu lệnh của đèn tín hiệu giao thông."),
    Rule("R17", "Đi ngược chiều đường một chiều/đường cấm đi ngược chiều",
         ("xe_mo_to_hoac_gan_may", "di_nguoc_chieu"), "vp_d7_k7_a",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 7 điểm a",
         4_000_000, 6_000_000,
         "Phạt tiền chính (trừ trường hợp đi vào đường cao tốc, đi trên vỉa hè vào nhà/cơ quan hoặc xe ưu tiên làm nhiệm vụ khẩn cấp).",
         "Đi ngược chiều của đường một chiều, đi ngược chiều trên đường có biển Cấm đi ngược chiều."),
    Rule("R18", "Chạy quá tốc độ quy định trên 20 km/h",
         ("xe_mo_to_hoac_gan_may", "qua_toc_do_tren_20"), "vp_d7_k8_a",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 8 điểm a",
         6_000_000, 8_000_000,
         "Phạt tiền chính và trừ 04 điểm giấy phép lái xe (Điều 7 khoản 13 điểm b).",
         "Điều khiển xe chạy quá tốc độ quy định trên 20 km/h."),
    Rule("R19", "Điều khiển xe khi có nồng độ cồn vượt quá 50 đến 80 mg/100ml máu hoặc 0,25 đến 0,4 mg/l khí thở",
         ("xe_mo_to_hoac_gan_may", "con_tren_50_den_80"), "vp_d7_k8_b",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 8 điểm b",
         6_000_000, 8_000_000,
         "Phạt tiền chính và trừ 10 điểm giấy phép lái xe (Điều 7 khoản 13 điểm d).",
         "Điều khiển xe trên đường mà trong máu hoặc hơi thở có nồng độ cồn vượt quá 50 miligam đến 80 miligam/100 mililít máu hoặc vượt quá 0,25 miligam đến 0,4 miligam/1 lít khí thở."),
    Rule("R20", "Điều khiển xe khi có chất ma túy hoặc chất kích thích bị cấm",
         ("xe_mo_to_hoac_gan_may", "co_chat_ma_tuy"), "vp_d7_k9_e",
         "Nghị định 168/2024/NĐ-CP, Điều 7 khoản 9 điểm e",
         8_000_000, 10_000_000,
         "Phạt tiền chính và tước quyền sử dụng giấy phép lái xe từ 22 tháng đến 24 tháng (Điều 7 khoản 12 điểm c).",
         "Điều khiển xe trên đường mà trong cơ thể có chất ma túy hoặc chất kích thích khác mà pháp luật cấm sử dụng."),
]

# Hàm định dạng số tiền với dấu chấm phân cách hàng nghìn
def money(value: int) -> str:
    return f"{value:,}".replace(",", ".")


# Hàm tính tốc độ giới hạn dựa trên loại phương tiện, khu vực, loại đường và biển báo
def speed_limit(vehicle: str, area: str, road: str, sign: Optional[float]) -> float:
    if vehicle == "xe_gan_may":
        base_limit = 40.0
    elif area == "kdc":
        base_limit = 60.0 if road == "duong_doi_nhieu_lan" else 50.0
    else:
        base_limit = 70.0 if road == "duong_doi_nhieu_lan" else 60.0

    if sign is not None:
        return min(base_limit, sign)

    return base_limit


# Hàm phân tích dữ liệu từ Web và trả về kết quả
def analyze_web_case(data: Dict[str, object]) -> Dict[str, object]:
    # 1. Lấy và kiểm tra thông tin phương tiện
    vehicle = str(data.get("vehicle", "xe_mo_to"))
    if vehicle not in ("xe_mo_to", "xe_gan_may"):
        raise ValueError("Loại phương tiện không hợp lệ.")

    area = str(data.get("area", "kdc"))
    if area not in ("kdc", "ngoai_kdc"):
        raise ValueError("Khu vực không hợp lệ.")

    road = str(data.get("road", "duong_doi_nhieu_lan"))
    if road not in (
        "duong_doi_nhieu_lan",
        "duong_mot_lan_hoac_hai_chieu"
    ):
        raise ValueError("Loại đường không hợp lệ.")

    # 2. Kiểm tra tốc độ
    try:
        speed = float(data.get("speed", 0))
    except (TypeError, ValueError):
        raise ValueError("Tốc độ phải là một số.")

    if speed < 0:
        raise ValueError("Tốc độ không được âm.")

    # 3. Kiểm tra giới hạn tốc độ trên biển báo
    raw_sign = data.get("sign_limit")

    if raw_sign is None or raw_sign == "":
        sign_limit = None
    else:
        try:
            sign_limit = float(raw_sign)
        except (TypeError, ValueError):
            raise ValueError("Giới hạn biển báo phải là một số.")

        if sign_limit < 0:
            raise ValueError("Giới hạn biển báo không được âm.")

    limit = speed_limit(vehicle, area, road, sign_limit)
    over = speed - limit

    # 4. Khởi tạo tập sự kiện ban đầu
    facts: Set[str] = {"xe_mo_to_hoac_gan_may"}

    # 5. Xác định sự kiện vi phạm tốc độ
    if 5 <= over < 10:
        facts.add("qua_toc_do_5_den_duoi_10")
    elif 10 <= over <= 20:
        facts.add("qua_toc_do_10_den_20")
    elif over > 20:
        facts.add("qua_toc_do_tren_20")

    # 6. Chuyển các hành vi từ Web thành facts
    behavior_keys = [
        "khong_chap_hanh_bien_bao",
        "vuot_khong_bao_hieu",
        "nguoi_duoc_cho_su_dung_o",
        "chuyen_lan_sai",
        "khong_su_dung_den",
        "coi_gio_cam_kdc",
        "khong_doi_mu",
        "nguoi_ngoi_sau_khong_mu",
        "cho_tu_3_nguoi",
        "dung_do_tren_cau",
        "di_sai_phan_duong",
        "vao_ham_khong_bat_den_gan",
        "dung_dien_thoai_hoac_o_am_thanh",
        "vuot_den_do",
        "di_nguoc_chieu",
        "con_tren_50_den_80",
        "co_chat_ma_tuy",
    ]

    behaviors = data.get("behaviors", {})
    if not isinstance(behaviors, dict):
        raise ValueError("Danh sách hành vi không hợp lệ.")

    for key in behavior_keys:
        if behaviors.get(key) is True:
            facts.add(key)

    # 7. Chạy suy diễn tiến
    known, forward_trace, violations = forward_chaining(facts)

    # 8. Chạy suy diễn lùi cho toàn bộ 20 luật
    backward_results = []

    for rule in RULES:
        backward_trace: List[str] = []

        result = backward_chaining(
            rule.conclusion,
            facts,
            backward_trace
        )

        backward_results.append({
            "rule_id": rule.rule_id,
            "name": rule.name,
            "proved": result,
            "trace": backward_trace,
            "legal_basis": rule.legal_basis,
            "penalty_min": rule.penalty_min,
            "penalty_max": rule.penalty_max,
            "penalty_min_text": money(rule.penalty_min),
            "penalty_max_text": money(rule.penalty_max),
            "punishment_form": rule.punishment_form,
            "legal_text": rule.legal_text,
        })

    # 9. Tính tổng tiền phạt tham khảo
    total_min = sum(rule.penalty_min for rule in violations)
    total_max = sum(rule.penalty_max for rule in violations)

    # 10. Trả kết quả về Flask
    return {
        "details": {
            "vehicle": vehicle,
            "area": area,
            "road": road,
            "speed": speed,
            "limit": limit,
            "over": over,
        },
        "forward": {
            "trace": forward_trace,
            "violations": [
                {
                    "rule_id": rule.rule_id,
                    "name": rule.name,
                    "legal_basis": rule.legal_basis,
                    "legal_text": rule.legal_text,
                    "penalty_min": rule.penalty_min,
                    "penalty_max": rule.penalty_max,
                    "penalty_min_text": money(rule.penalty_min),
                    "penalty_max_text": money(rule.penalty_max),
                    "punishment_form": rule.punishment_form,
                }
                for rule in violations
            ],
            "total_min": total_min,
            "total_max": total_max,
            "total_min_text": money(total_min),
            "total_max_text": money(total_max),
        },
        "backward": {
            "results": backward_results,
            "proved_count": sum(
                1 for item in backward_results if item["proved"]
            ),
            "not_proved_count": sum(
                1 for item in backward_results if not item["proved"]
            ),
        }
    }

def forward_chaining(initial_facts: Set[str]) -> Tuple[Set[str], List[str], List[Rule]]:

    known = set(initial_facts)
    trace: List[str] = []
    fired: List[Rule] = []
    changed = True
    while changed:
        changed = False
        for rule in RULES:
            if rule.conclusion not in known and all(c in known for c in rule.conditions):
                known.add(rule.conclusion)
                fired.append(rule)
                trace.append(
                    f"[{rule.rule_id}] forall x: ({' AND '.join(f'{c}(x)' for c in rule.conditions)}) "
                    f"-> {rule.conclusion}(x)"
                )
                changed = True
    return known, trace, fired


def backward_chaining(goal: str, facts: Set[str], trace: List[str],
                      visited: Optional[Set[str]] = None, depth: int = 0) -> bool:

    indent = "  " * depth
    if goal in facts:
        trace.append(f"{indent}Sự kiện '{goal}' đã được xác lập.")
        return True
    if visited is None:
        visited = set()
    if goal in visited:
        trace.append(f"{indent}Phát hiện chu trình khi xét '{goal}', dừng nhánh.")
        return False

    next_visited = visited | {goal}
    candidates = [r for r in RULES if r.conclusion == goal]
    if not candidates:
        trace.append(f"{indent}Không có sự kiện và không có luật nào kết luận '{goal}'.")
        return False

    for rule in candidates:
        cond_str = " AND ".join(rule.conditions)
        trace.append(f"{indent}→ Xét luật {rule.rule_id} để chứng minh '{goal}': cần ({cond_str}).")
        all_ok = True
        for condition in rule.conditions:
            if not backward_chaining(condition, facts, trace, next_visited, depth + 1):
                trace.append(f"{indent}  Thiếu điều kiện '{condition}' -> luật {rule.rule_id} chưa thỏa.")
                all_ok = False
                break
        if all_ok:
            trace.append(f"{indent}Suy ra thành công '{goal}' theo luật {rule.rule_id}.")
            return True

    trace.append(f"{indent}Không chứng minh được '{goal}' từ tập sự kiện hiện tại.")
    return False

def Cau_60km():

    vehicle = "xe_mo_to"
    area = "kdc"
    road = "duong_doi_nhieu_lan"

    speed = 60.0
    limit = speed_limit(vehicle, area, road, None)
    over = speed - limit

    # Tập sự kiện ban đầu
    facts = {"xe_mo_to_hoac_gan_may"}

    # Xác định sự kiện vượt tốc độ
    if 5 <= over < 10:
        facts.add("qua_toc_do_5_den_duoi_10")
        goal = "vp_d7_k2_b"
    elif 10 <= over <= 20:
        facts.add("qua_toc_do_10_den_20")
        goal = "vp_d7_k4_a"
    elif over > 20:
        facts.add("qua_toc_do_tren_20")
        goal = "vp_d7_k8_a"
    else:
        # Kiểm tra giả thuyết vi phạm tốc độ từ 5 đến dưới 10 km/h
        goal = "vp_d7_k2_b"

    trace = []

    trace.append(
        f"Giả thuyết: Xe máy chạy {speed:g} km/h "
        f"trong khu dân cư có vi phạm tốc độ không?"
    )

    trace.append(f"Tốc độ giới hạn: {limit:g} km/h.")
    trace.append(f"Tốc độ thực tế: {speed:g} km/h.")
    trace.append(f"Chênh lệch: {over:g} km/h.")

    trace.append(
        "Mục tiêu cần chứng minh: "
        "Điều khiển xe chạy quá tốc độ từ 05 km/h đến dưới 10 km/h."
    )

    result = backward_chaining(goal, facts, trace)

    return {
        "question": "Xe máy chạy 60 km/h trong khu dân cư có vi phạm không?",
        "speed": speed,
        "limit": limit,
        "over": over,
        "proved": result,
        "trace": trace,
        "conclusion": (
            "Có vi phạm tốc độ."
            if result
            else "Không vi phạm tốc độ theo ngưỡng xử phạt trong mô hình."
        )
    }


# Đã xóa bớt không còn chạy được trên terminal, chỉ còn chạy được trên Flask