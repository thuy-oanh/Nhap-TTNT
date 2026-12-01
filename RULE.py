import sys
from pathlib import Path

RULES_DIR = Path(__file__).parent / "src" / "rules"
sys.path.insert(0, str(RULES_DIR))

import he_chuyen_gia_giao_thong as expert

def print_line():
    print("=" * 70)


def run_program_2():
    print_line()
    print("CHƯƠNG TRÌNH 2: HỆ CHUYÊN GIA PHÁT HIỆN VI PHẠM GIAO THÔNG")
    print_line()

    # Kiểm tra cơ sở luật
    print("\n1. CƠ SỞ LUẬT")
    print(f"Tổng số luật: {len(expert.RULES)}")

    # Tạo tình huống giao thông mẫu
    sample = {
        "vehicle": "xe_mo_to",
        "area": "kdc",
        "road": "duong_doi_nhieu_lan",
        "speed": 66,
        "sign_limit": None,
        "behaviors": {
            "vuot_den_do": True
        }
    }

    print("\n2. TÌNH HUỐNG GIAO THÔNG")
    print("Loại phương tiện: Xe mô tô")
    print("Khu vực: Trong khu dân cư")
    print("Loại đường: Đường đôi có nhiều làn xe cơ giới")
    print("Tốc độ thực tế: 66 km/h")
    print("Hành vi: Không chấp hành đèn tín hiệu giao thông")

    # Chạy hệ chuyên gia
    result = expert.analyze_web_case(sample)

    # Hiển thị thông tin tốc độ
    details = result["details"]

    print("\n3. KẾT QUẢ PHÂN TÍCH")
    print(f"Tốc độ thực tế: {details['speed']} km/h")
    print(f"Tốc độ giới hạn: {details['limit']} km/h")
    print(f"Vượt quá: {details['over']} km/h")

    # Hiển thị suy diễn tiến
    forward = result["forward"]

    print("\n4. SUY DIỄN TIẾN")
    print_line()

    if forward["trace"]:
        for step in forward["trace"]:
            print(step)
    else:
        print("Không có luật nào được kích hoạt.")

    print("\nCác vi phạm được xác định:")

    if forward["violations"]:
        for violation in forward["violations"]:
            print(f"\n[{violation['rule_id']}] {violation['name']}")
            print(f"Căn cứ: {violation['legal_basis']}")
            print(f"Mức phạt: {violation['penalty_min_text']} - "
                  f"{violation['penalty_max_text']} đồng")
    else:
        print("Không phát hiện vi phạm.")

    print("\nTổng tiền phạt tham khảo:")
    print(f"{forward['total_min_text']} - "
          f"{forward['total_max_text']} đồng")

    # Hiển thị suy diễn lùi
    backward = result["backward"]

    print("\n5. SUY DIỄN LÙI")
    print_line()

    print(f"Số luật chứng minh thành công: {backward['proved_count']}")
    print(f"Số luật không chứng minh được: {backward['not_proved_count']}")

    for item in backward["results"]:
        if item["proved"]:
            print(f"\n[{item['rule_id']}] {item['name']}")
            print("Kết quả: Chứng minh thành công.")

            for step in item["trace"]:
                print(step)

    # Chạy thêm tình huống kiểm tra suy diễn lùi 60 km/h
    print("\n6. TÌNH HUỐNG KIỂM TRA SUY DIỄN LÙI")
    print_line()

    backward_sample = expert.Cau_60km()

    print(backward_sample["question"])

    for step in backward_sample["trace"]:
        print(step)

    print("\nKết luận:")
    print(backward_sample["conclusion"])

    print_line()
    print("HOÀN THÀNH CHƯƠNG TRÌNH 2")
    print_line()


if __name__ == "__main__":
    run_program_2()
