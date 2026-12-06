const tabs = document.querySelectorAll(".tab");
const panels = document.querySelectorAll(".panel");
const routeForm = document.getElementById("form-lo-trinh");
const routeError = document.getElementById("loi-lo-trinh");
const routeResults = document.getElementById("ket-qua-lo-trinh");
const svgNs = "http://www.w3.org/2000/svg";
let lastRoutes = [];
let previewUrl = null;

for (const tab of tabs) {
    tab.addEventListener("click", () => {
        for (const item of tabs) {
            const active = item === tab;
            item.classList.toggle("active", active);
            item.setAttribute("aria-selected", String(active));
        }
        for (const panel of panels) {
            const active = panel.id === tab.getAttribute("aria-controls");
            panel.classList.toggle("active", active);
            panel.hidden = !active;
        }
    });
}

function svgNode(name, attributes = {}, text = "") {
    const node = document.createElementNS(svgNs, name);
    for (const [key, value] of Object.entries(attributes)) node.setAttribute(key, value);
    if (text) node.textContent = text;
    return node;
}

function money(value) {
    return `${Number(value || 0).toLocaleString("vi-VN")} đ`;
}

async function napDanhSachTram() {
    const phanHoi = await fetch("/api/tram");
    const tram = await docJsonPhanHoi(phanHoi);
    if (!phanHoi.ok || !Array.isArray(tram) || tram.length === 0) {
        throw new Error("Không tải được danh sách trạm.");
    }
    for (const id of ["diem-di", "diem-den"]) {
        const select = document.getElementById(id);
        select.replaceChildren(new Option("Chọn trạm", ""));
        for (const item of tram) select.add(new Option(item.ten, item.ten));
    }
    const diemDiMacDinh = tram.find((item) => item.ten === "Ga Bến Thành")?.ten || tram[0].ten;
    const diemDenMacDinh = tram.find((item) => item.ten === "Ga Bến xe Suối Tiên")?.ten
        || tram.find((item) => item.ten !== diemDiMacDinh)?.ten;
    document.getElementById("diem-di").value = diemDiMacDinh;
    document.getElementById("diem-den").value = diemDenMacDinh || "";
}

async function docJsonPhanHoi(response) {
    const contentType = response.headers.get("content-type") || "";
    if (!contentType.includes("application/json")) {
        if (response.status === 404) {
            throw new Error("Flask đang chạy phiên bản cũ hoặc thiếu API. Hãy dừng bằng Ctrl+C rồi chạy lại python src\\app\\trangchu.py.");
        }
        throw new Error(`Máy chủ trả phản hồi không phải JSON (HTTP ${response.status}). Hãy khởi động lại Flask bằng python src\\app\\trangchu.py.`);
    }
    return response.json();
}

function veBanDo(route) {
    const host = document.getElementById("ban-do-lo-trinh");
    host.replaceChildren();
    const coords = route.CacToaDo;
    if (!coords || coords.length < 2) {
        host.textContent = "Không có đủ tọa độ để vẽ lộ trình.";
        return;
    }

    const width = 800, height = 300, padding = 48;
    const xs = coords.map((point) => point.x);
    const ys = coords.map((point) => point.y);
    const minX = Math.min(...xs), maxX = Math.max(...xs);
    const minY = Math.min(...ys), maxY = Math.max(...ys);
    const scaleX = (width - padding * 2) / Math.max(maxX - minX, 1);
    const scaleY = (height - padding * 2) / Math.max(maxY - minY, 1);
    const scale = Math.min(scaleX, scaleY);
    const offsetX = (width - (maxX - minX) * scale) / 2;
    const offsetY = (height - (maxY - minY) * scale) / 2;
    const pointMap = new Map(coords.map((point) => [point.ten, {
        x: offsetX + (point.x - minX) * scale,
        y: height - offsetY - (point.y - minY) * scale,
    }]));
    const svg = svgNode("svg", { viewBox: `0 0 ${width} ${height}`, role: "img", "aria-label": "Bản đồ tuyến được chọn" });
    svg.appendChild(svgNode("rect", { x: 0, y: 0, width, height, rx: 12, fill: "#f6faf7" }));

    const colors = { metro: "#2877c7", buyt: "#e89228", dibo: "#82938d" };
    for (const edge of route.CacCanh) {
        const from = pointMap.get(edge.u), to = pointMap.get(edge.v);
        if (!from || !to) continue;
        svg.appendChild(svgNode("line", {
            x1: from.x, y1: from.y, x2: to.x, y2: to.y,
            stroke: colors[edge.loai] || "#758681", "stroke-width": 5,
            "stroke-linecap": "round",
        }));
    }
    coords.forEach((point, index) => {
        const at = pointMap.get(point.ten);
        const terminal = index === 0 || index === coords.length - 1;
        svg.appendChild(svgNode("circle", {
            cx: at.x, cy: at.y, r: terminal ? 8 : 5,
            fill: terminal ? (index === 0 ? "#157a55" : "#d45b45") : "#fff",
            stroke: terminal ? "#fff" : "#49635b", "stroke-width": 2,
        }));
        svg.appendChild(svgNode("title", {}, point.ten));
        if (terminal) {
            const labelY = at.y < 30 ? at.y + 22 : at.y - 13;
            svg.appendChild(svgNode("text", {
                x: at.x, y: labelY, "text-anchor": "middle", fill: "#18312d",
                "font-size": 12, "font-weight": 700,
            }, point.ten));
        }
    });
    host.appendChild(svg);
}

function hienThiTuyen(index) {
    const route = lastRoutes[index];
    if (!route) return;
    document.querySelectorAll(".route-card").forEach((card, cardIndex) => {
        card.classList.toggle("selected", cardIndex === index);
        card.setAttribute("aria-pressed", String(cardIndex === index));
    });
    document.getElementById("ten-ban-do").textContent = `Lộ trình ${index + 1}: ${route.CacTram[0]} → ${route.CacTram.at(-1)}`;
    veBanDo(route);
    const details = document.getElementById("chi-tiet-chang");
    details.replaceChildren();
    for (const edge of route.CacCanh) {
        const item = document.createElement("li");
        item.textContent = `${edge.u} → ${edge.v} · ${edge.tuyen} · ${edge.thoi_gian} phút`;
        details.appendChild(item);
    }
}

function hienThiCacTuyen(routes) {
    lastRoutes = routes;
    const list = document.getElementById("danh-sach-lo-trinh");
    list.replaceChildren();
    routes.forEach((route, index) => {
        const card = document.createElement("button");
        card.type = "button";
        card.className = "route-card";
        card.setAttribute("aria-pressed", "false");

        const head = document.createElement("div");
        head.className = "route-card-head";
        const title = document.createElement("strong");
        title.textContent = `Lộ trình ${index + 1}`;
        const cost = document.createElement("span");
        cost.textContent = money(route.TongVe);
        head.append(title, cost);

        const stats = document.createElement("div");
        stats.className = "route-stats";
        const duration = document.createElement("span");
        duration.textContent = `${route.TongTg} phút`;
        const transfers = document.createElement("span");
        transfers.textContent = `${route.SoChuyen} lần chuyển tuyến`;
        stats.append(duration, transfers);

        const path = document.createElement("p");
        path.className = "route-card-path";
        path.textContent = route.CacTram.join(" → ");
        card.append(head, stats, path);
        card.addEventListener("click", () => hienThiTuyen(index));
        list.appendChild(card);
    });
    routeResults.hidden = false;
    hienThiTuyen(0);
}

routeForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    routeError.textContent = "";
    const diemDi = document.getElementById("diem-di").value;
    const diemDen = document.getElementById("diem-den").value;
    if (!diemDi || !diemDen || diemDi === diemDen) {
        routeError.textContent = diemDi === diemDen && diemDi
            ? "Điểm đi và điểm đến đang trùng nhau. Hãy chọn hai trạm khác nhau."
            : "Vui lòng chọn điểm đi và điểm đến.";
        return;
    }
    const button = document.getElementById("nut-tim-duong");
    button.disabled = true;
    button.textContent = "Đang tìm…";
    try {
        const response = await fetch("/api/lo-trinh-tot-nhat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                diem_di: document.getElementById("diem-di").value,
                diem_den: document.getElementById("diem-den").value,
                gio_di: document.getElementById("gio-di").value,
                tieu_chi: document.getElementById("tieu-chi").value,
            }),
        });
        const data = await docJsonPhanHoi(response);
        if (!response.ok || !data.success) throw new Error(data.error || "Tìm lộ trình thất bại.");
        hienThiCacTuyen(data.routes);
        document.getElementById("ghi-chu-bayes").textContent =
            `${data.gio_di} · ${data.khung_gio} · xác suất trễ xe buýt ước tính ${data.xac_suat_tre}% (thời tiết giả định: ${data.thoi_tiet_gia_dinh}).`;
    } catch (error) {
        routeError.textContent = error.message;
    } finally {
        button.disabled = false;
        button.textContent = "Tìm 3 lộ trình";
    }
});

document.getElementById("doi-diem").addEventListener("click", () => {
    const start = document.getElementById("diem-di");
    const end = document.getElementById("diem-den");
    [start.value, end.value] = [end.value, start.value];
});

const signInput = document.getElementById("anh-bien-bao");
const signPreview = document.getElementById("khung-xem-truoc");
const signResult = document.getElementById("ket-qua-bien-bao");
const signForm = document.getElementById("form-bien-bao");
signInput.addEventListener("change", () => {
    const image = signInput.files[0];
    signResult.replaceChildren();
    if (!image) return;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = URL.createObjectURL(image);
    const preview = document.createElement("img");
    preview.src = previewUrl;
    preview.alt = "Ảnh biển báo đã chọn";
    signPreview.replaceChildren(preview);
});

function addText(parent, tag, text, className = "") {
    const element = document.createElement(tag);
    element.textContent = text;
    if (className) element.className = className;
    parent.appendChild(element);
    return element;
}

function renderSignResult(results, selectedModel, analysis) {
    signResult.replaceChildren();
    const comparison = document.createElement("div");
    comparison.className = "model-comparison";
    addText(comparison, "h3", "So sánh kết quả hai mô hình");
    for (const [modelName, recognition] of Object.entries(results)) {
        const card = document.createElement("article");
        card.className = "model-result-card";
        const title = modelName === "cnn" ? "CNN tự thiết kế" : "MobileNetV2 Transfer Learning";
        addText(card, "strong", title);
        if (modelName === selectedModel) addText(card, "span", "Dùng tra cứu luật", "model-selected");
        addText(card, "p", `${recognition.ma} · ${recognition.ten}`);
        addText(card, "p", `Độ tin cậy: ${(recognition.do_tin_cay * 100).toFixed(1)}%`);
        if (recognition.canh_bao) addText(card, "p", recognition.canh_bao, "error-text");
        comparison.appendChild(card);
    }
    signResult.appendChild(comparison);

    const recognition = results[selectedModel];
    const box = document.createElement("div");
    box.className = "result-box";
    addText(box, "h3", `Kết quả hệ luật · ${recognition.ma} · ${recognition.ten}`);
    addText(box, "p", `Ý nghĩa: ${recognition.y_nghia}`);

    const violations = analysis.forward.violations;
    if (violations.length === 0) {
        addText(box, "p", "Hệ luật hiện không suy ra lỗi vi phạm cụ thể cho tình huống này.");
    } else {
        addText(box, "p", "Kết quả suy luận của hệ luật:");
        for (const violation of violations) {
            const item = document.createElement("div");
            item.className = "violation";
            addText(item, "strong", `${violation.rule_id} · ${violation.name}`);
            addText(item, "p", violation.legal_text);
            addText(item, "p", `${violation.legal_basis} · Mức phạt tham khảo: ${violation.penalty_min_text}–${violation.penalty_max_text} đồng.`);
            addText(item, "p", violation.punishment_form);
            box.appendChild(item);
        }
    }
    addText(box, "p", "Đây là kết quả mô phỏng theo thông tin tình huống đã chọn, không phải kết luận pháp lý.", "helper-text");
    signResult.appendChild(box);
}

signForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const button = document.getElementById("nut-nhan-dien");
    const image = signInput.files[0];
    if (!image) return;
    button.disabled = true;
    button.textContent = "Đang nhận diện và suy luận…";
    signResult.replaceChildren();
    try {
        const upload = new FormData();
        upload.append("anh", image);
        const recognitionResponse = await fetch("/api/nhan-dien-bien-bao", { method: "POST", body: upload });
        const recognitionData = await recognitionResponse.json();
        if (!recognitionResponse.ok || !recognitionData.success) {
            throw new Error(recognitionData.error || "Không nhận diện được ảnh.");
        }

        const recognition = recognitionData.result;
        const behavior = {};
        if (document.getElementById("khong-chap-hanh").checked && recognition.dieu_kien_vi_pham) {
            behavior[recognition.dieu_kien_vi_pham] = true;
        }
        const analysisResponse = await fetch("/api/analyze", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                vehicle: document.getElementById("loai-xe").value,
                area: document.getElementById("khu-vuc").value,
                road: document.getElementById("loai-duong").value,
                speed: 0,
                behaviors: behavior,
            }),
        });
        const analysisData = await analysisResponse.json();
        if (!analysisResponse.ok || !analysisData.success) {
            throw new Error(analysisData.error || "Không thể truy vấn hệ luật.");
        }
        renderSignResult(recognitionData.results, recognitionData.selected_model, analysisData.result);
    } catch (error) {
        const box = document.createElement("div");
        box.className = "result-box";
        addText(box, "p", error.message, "error-text");
        signResult.replaceChildren(box);
    } finally {
        button.disabled = false;
        button.textContent = "Nhận diện và tra cứu luật";
    }
});

napDanhSachTram().catch((error) => {
    routeError.textContent = error.message;
    for (const id of ["diem-di", "diem-den"]) {
        document.getElementById(id).replaceChildren(new Option("Không tải được danh sách trạm", ""));
    }
});
