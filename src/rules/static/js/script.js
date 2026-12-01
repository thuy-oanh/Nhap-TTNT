const analysisForm = document.getElementById("analysisForm");
const result = document.getElementById("result");
const resultContent = document.getElementById("resultContent");

const submitButton = analysisForm.querySelector('button[type="submit"]');

function formatMoney(value) { // Chuyển đổi giá trị tiền thành định dạng tiền tệ Việt Nam
    return new Intl.NumberFormat("vi-VN").format(value) + " đồng";
}
function getVehicleName(vehicle) { // Chuyển đổi tên loại phương tiện thành tiếng Việt
    const names = {
        xe_mo_to: "Xe mô tô",
        xe_gan_may: "Xe gắn máy"
    };

    return names[vehicle] || vehicle;
}

function getAreaName(area) {
    const names = {
        kdc: "Trong khu dân cư",
        ngoai_kdc: "Ngoài khu dân cư"
    };

    return names[area] || area;
}

function getRoadName(road) { // Chuyển đổi tên loại đường thành tiếng Việt
    const names = {
        duong_doi_nhieu_lan:
            "Đường đôi hoặc đường một chiều có từ hai làn xe cơ giới",

        duong_mot_lan_hoac_hai_chieu:
            "Đường hai chiều hoặc đường một chiều có một làn xe cơ giới"
    };

    return names[road] || road;
}
function escapeHTML(value) {           // Chuyển đổi các ký tự đặc biệt thành thực thể HTML để tránh lỗi hiển thị
    return String(value ?? "").replace(/[&<>"']/g, function (char) {
        const entities = {
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        };

        return entities[char];
    });
}
function displayPenalty(text, value) {  // Hiển thị mức phạt, nếu có văn bản thì hiển thị văn bản, nếu không thì hiển thị giá trị tiền
    if (text) {
        return escapeHTML(text) + " đồng";
    }

    return formatMoney(value);
}

function renderDetails(details) {
    return `
        <div class="result-section">

            <h3>Thông tin tình huống</h3>

            <div class="result-summary">

                <div class="summary-item">
                    Phương tiện
                    <strong>${escapeHTML(getVehicleName(details.vehicle))}</strong>
                </div>

                <div class="summary-item">
                    Khu vực
                    <strong>${escapeHTML(getAreaName(details.area))}</strong>
                </div>

                <div class="summary-item">
                    Tốc độ đang chạy
                    <strong>${escapeHTML(details.speed)} km/h</strong>
                </div>

                <div class="summary-item">
                    Giới hạn tốc độ
                    <strong>${escapeHTML(details.limit)} km/h</strong>
                </div>

                <div class="summary-item">
                    Loại đường
                    <strong>${escapeHTML(getRoadName(details.road))}</strong>
                </div>

                <div class="summary-item">
                    Chênh lệch tốc độ
                    <strong>${Number(details.over).toFixed(1)} km/h</strong>
                </div>

            </div>

        </div>
    `;
}

function renderForward(forward) {

    let html = `
        <div class="result-section">

            <h3>1. Kết quả suy diễn tiến</h3>

            <h4>Quá trình suy diễn</h4>
    `;

    if (forward.trace.length > 0) {

        html += '<ul class="trace-list">';

        forward.trace.forEach(function (step) {
            html += `<li>${escapeHTML(step)}</li>`;
        });

        html += "</ul>";

    } else {

        html += "<p>Không có luật nào được kích hoạt.</p>";

    }


    // Danh sách vi phạm
    html += "<h4>Danh sách vi phạm</h4>";

    if (forward.violations.length > 0) {

        forward.violations.forEach(function (item) {

            html += `
                <div class="result-card">

                    <h4>
                        ${escapeHTML(item.rule_id)}
                        - ${escapeHTML(item.name)}
                    </h4>

                    <p>
                        <strong>Căn cứ pháp lý:</strong>
                        ${escapeHTML(item.legal_basis)}
                    </p>

                    <p>${escapeHTML(item.legal_text)}</p>

                    <p>
                        <strong>Mức phạt:</strong>
                        ${displayPenalty(item.penalty_min_text, item.penalty_min)}
                        -
                        ${displayPenalty(item.penalty_max_text, item.penalty_max)}
                    </p>

                    <p>
                        <strong>Hình thức xử phạt:</strong>
                        ${escapeHTML(item.punishment_form)}
                    </p>

                </div>
            `;

        });

        html += `
            <div class="total-fine">

                <h4>Tổng tiền phạt tham khảo</h4>

                <p>
                    ${displayPenalty(forward.total_min_text, forward.total_min)}
                    -
                    ${displayPenalty(forward.total_max_text, forward.total_max)}
                </p>

            </div>
        `;

    } else {

        html += `
            <p class="status-success">
                Chưa phát hiện vi phạm theo 20 luật đã xây dựng.
            </p>
        `;

    }

    html += "</div>";

    return html;
}



function renderBackward(backward) { //Hàm hiển thị kết quả suy diễn lùi

    let html = `
        <div class="result-section">

            <h3>2. Kết quả suy diễn lùi</h3>

            <div class="result-summary">

                <div class="summary-item">
                    Số luật chứng minh được
                    <strong>${backward.proved_count} luật</strong>
                </div>

                <div class="summary-item">
                    Số luật chưa chứng minh được
                    <strong>${backward.not_proved_count} luật</strong>
                </div>

            </div>

            <h4>Chi tiết 20 luật</h4>
    `;


    backward.results.forEach(function (item) {

        const statusClass = item.proved
            ? "status-success"
            : "status-failed";

        const statusText = item.proved
            ? "Chứng minh thành công"
            : "Không chứng minh được";

        html += `
            <div class="result-card">

                <h4>
                    ${escapeHTML(item.rule_id)}
                    - ${escapeHTML(item.name)}
                </h4>

                <p>
                    Kết quả:
                    <span class="${statusClass}">
                        ${statusText}
                    </span>
                </p>

                <p>
                    <strong>Căn cứ pháp lý:</strong>
                    ${escapeHTML(item.legal_basis)}
                </p>

                <details>

                    <summary>Xem quá trình suy diễn</summary>

                    <ul class="trace-list">

                        ${item.trace.map(function (step) {
            return `<li>${escapeHTML(step)}</li>`;
        }).join("")}

                    </ul>

                </details>

            </div>
        `;

    });

    html += "</div>";

    return html;
}

analysisForm.addEventListener("submit", async function (event) {  //Lắng nghe sự kiện submit của form phân tích vi phạm

    // Ngăn trình duyệt tải lại trang
    event.preventDefault();


    // Lấy các hành vi được tích chọn
    const checkedBehaviors = document.querySelectorAll(
        'input[name="behavior"]:checked'
    );

    const behaviors = {};

    checkedBehaviors.forEach(function (item) {
        behaviors[item.value] = true;
    });


    // Thu thập dữ liệu biểu mẫu
    const data = {
        vehicle: document.getElementById("vehicle").value,

        area: document.getElementById("area").value,

        road: document.getElementById("road").value,

        speed: document.getElementById("speed").value,

        sign_limit:
            document.getElementById("sign_limit").value || null,

        behaviors: behaviors
    };


    // Hiển thị trạng thái đang xử lý
    result.style.display = "block";

    resultContent.innerHTML = `
        <p>Đang phân tích tình huống...</p>
    `;

    submitButton.disabled = true;
    submitButton.textContent = "ĐANG PHÂN TÍCH...";


    try {

        // Gửi dữ liệu đến Flask
        const response = await fetch("/api/analyze", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(data)

        });


        // Nhận kết quả JSON
        const responseData = await response.json();


        // Kiểm tra lỗi
        if (!response.ok || !responseData.success) {

            throw new Error(
                responseData.error || "Không thể phân tích tình huống."
            );

        }


        // Lấy kết quả từ Python
        const analysis = responseData.result;


        // Ghép các phần kết quả
        let html = "";

        html += renderDetails(analysis.details);

        html += renderForward(analysis.forward);

        html += renderBackward(analysis.backward);


        // Hiển thị kết quả
        resultContent.innerHTML = html;

        // Cuộn đến khu vực kết quả
        result.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });


    } catch (error) {

        resultContent.innerHTML = `
            <p class="error">
                Lỗi: ${escapeHTML(error.message)}
            </p>
        `;

    } finally {

        // Khôi phục nút phân tích
        submitButton.disabled = false;
        submitButton.textContent = "PHÂN TÍCH VI PHẠM";

    }

});

// Tự động chạy câu hỏi suy diễn lùi khi mở trang chủ
window.addEventListener("DOMContentLoaded", async function () {

    const container = document.getElementById("sampleBackwardResult");

    if (!container) return;

    try {
        const response = await fetch("/api/sample-backward");
        const data = await response.json();

        if (!response.ok || !data.success) {
            throw new Error(
                data.error || "Không thể lấy kết quả suy diễn lùi."
            );
        }

        const sample = data.result;

        let html = `
            <div class="result-summary">
                <div class="summary-item">
                    Tốc độ thực tế
                    <strong>${sample.speed} km/h</strong>
                </div>

                <div class="summary-item">
                    Tốc độ giới hạn
                    <strong>${sample.limit} km/h</strong>
                </div>

                <div class="summary-item">
                    Chênh lệch
                    <strong>${sample.over} km/h</strong>
                </div>
            </div>

            <h4>Chuỗi suy luận lùi</h4>

            <ol class="trace-list">
        `;

        sample.trace.forEach(function (step) {
            html += `<li>${escapeHTML(step)}</li>`;
        });

        html += `
            </ol>

            <h4>Kết luận</h4>

            <p class="${sample.proved ? "status-failed" : "status-success"}">
                ${escapeHTML(sample.conclusion)}
            </p>
        `;

        container.innerHTML = html;

    } catch (error) {

        container.innerHTML = `
            <p class="error">
                Lỗi: ${escapeHTML(error.message)}
            </p>
        `;

    }

});
