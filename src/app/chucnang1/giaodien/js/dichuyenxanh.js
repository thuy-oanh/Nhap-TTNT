const FONT_CHU = '"Times New Roman", Times, serif';
let toaDoBanDo = {};
let cacCanhNen = [];

function dongBoTimKiem(loai) {
    const inputEl = document.getElementById(loai === "di" ? "diem_di_tim" : "diem_den_tim");
    const selectEl = document.getElementById(loai === "di" ? "diem_di" : "diem_den");
    const giaTri = inputEl.value.trim();

    for (let i = 0; i < selectEl.options.length; i++) {
        if (selectEl.options[i].value.toLowerCase() === giaTri.toLowerCase()) {
            selectEl.selectedIndex = i;
            inputEl.value = selectEl.options[i].value;
            break;
        }
    }
}

function dongBoTuSelect(loai) {
    const selectEl = document.getElementById(loai === "di" ? "diem_di" : "diem_den");
    const inputEl = document.getElementById(loai === "di" ? "diem_di_tim" : "diem_den_tim");
    inputEl.value = selectEl.value;
}

function xoaThanhTimKiem() {
    document.getElementById("diem_di_tim").value = "Ga Bến Thành";
    document.getElementById("diem_den_tim").value = "Ga Bến xe Suối Tiên";
    dongBoTimKiem("di");
    dongBoTimKiem("den");
}

function quyDoiToaDo(x, y, maxX, maxY) {
    const leftMargin = 80;
    const rightMargin = 110;
    const usableW = 1320 - leftMargin - rightMargin;
    const px = maxX === 0 ? leftMargin : leftMargin + (x / maxX) * usableW;

    let py = 85;
    if (y > 3) {
        const busTop = 180;
        const busHeight = 675;
        py = busTop + ((y - 5.5) / Math.max(maxY - 5.5, 1)) * busHeight;
    }
    return [Math.round(px), Math.round(py)];
}

async function taiDuLieuBanDoTuFile() {
    const resTram = await fetch("/api/tram");
    const resTuyen = await fetch("/api/tuyen");
    const dsTram = await resTram.json();
    const dsTuyen = await resTuyen.json();

    const tenTramSorted = dsTram.map(t => t.ten).sort();
    const datalistEl = document.getElementById("danh_sach_tram_goi_y");
    const selectDi = document.getElementById("diem_di");
    const selectDen = document.getElementById("diem_den");

    if (datalistEl && selectDi && selectDen && tenTramSorted.length > 0) {
        datalistEl.innerHTML = "";
        selectDi.innerHTML = "";
        selectDen.innerHTML = "";

        for (let i = 0; i < tenTramSorted.length; i++) {
            const tram = tenTramSorted[i];

            const optList = document.createElement("option");
            optList.value = tram;
            datalistEl.appendChild(optList);

            const optDi = document.createElement("option");
            optDi.value = tram;
            optDi.textContent = tram;
            if (tram === "Ga Bến Thành") optDi.selected = true;
            selectDi.appendChild(optDi);

            const optDen = document.createElement("option");
            optDen.value = tram;
            optDen.textContent = tram;
            if (tram === "Ga Bến xe Suối Tiên") optDen.selected = true;
            selectDen.appendChild(optDen);
        }
    }

    let maxX = 1;
    let maxY = 1;
    for (let i = 0; i < dsTram.length; i++) {
        if (dsTram[i].x > maxX) maxX = dsTram[i].x;
        if (dsTram[i].y > maxY) maxY = dsTram[i].y;
    }

    toaDoBanDo = {};
    for (let i = 0; i < dsTram.length; i++) {
        const t = dsTram[i];
        toaDoBanDo[t.ten] = quyDoiToaDo(t.x, t.y, maxX, maxY);
    }

    cacCanhNen = [];
    for (let i = 0; i < dsTuyen.length; i++) {
        const c = dsTuyen[i];
        cacCanhNen.push([c.u, c.v, c.loai]);
    }

    dongBoTimKiem("di");
    dongBoTimKiem("den");
    veBanDo();
}

function veBanDo(loTrinhTram = []) {
    const canvas = document.getElementById("banDoCanvas");
    const ctx = canvas.getContext("2d");
    ctx.clearRect(0, 0, canvas.width, canvas.height);

    ctx.fillStyle = "rgb(206, 206, 255)";
    ctx.fillRect(18, 20, 1284, 115);
    ctx.strokeStyle = "blue";
    ctx.lineWidth = 2;
    ctx.strokeRect(18, 20, 1284, 115);
    ctx.fillStyle = "black";
    ctx.font = "bold 14px " + FONT_CHU;
    ctx.fillText("TUYẾN METRO SỐ 1: BẾN THÀNH - SUỐI TIÊN", 30, 40);

    ctx.fillStyle = "rgb(255, 255, 206)";
    ctx.fillRect(18, 150, 1284, 765);
    ctx.strokeStyle = "#d4ac0d";
    ctx.lineWidth = 2;
    ctx.strokeRect(18, 150, 1284, 765);
    ctx.fillStyle = "black";
    ctx.font = "bold 14px " + FONT_CHU;
    ctx.fillText("TUYẾN XE BUÝT & ĐI BỘ", 30, 902);

    for (let i = 0; i < cacCanhNen.length; i++) {
        const [u, v, loai] = cacCanhNen[i];
        if (toaDoBanDo[u] && toaDoBanDo[v]) {
            ctx.beginPath();
            ctx.moveTo(toaDoBanDo[u][0], toaDoBanDo[u][1]);
            ctx.lineTo(toaDoBanDo[v][0], toaDoBanDo[v][1]);

            const loaiThuong = String(loai).toLowerCase().trim();
            if (loaiThuong.includes("metro")) {
                ctx.strokeStyle = "blue";
                ctx.lineWidth = 3.5;
                ctx.setLineDash([]);
            } else if (loaiThuong.includes("đi bộ") || loaiThuong.includes("di bo") || loaiThuong === "dibo") {
                ctx.strokeStyle = "gray";
                ctx.lineWidth = 1.6;
                ctx.setLineDash([5, 6]);
            } else {
                ctx.strokeStyle = "yellow";
                ctx.lineWidth = 2.2;
                ctx.setLineDash([]);
            }
            ctx.stroke();
        }
    }
    ctx.setLineDash([]);

    for (let i = 0; i < loTrinhTram.length - 1; i++) {
        const u = loTrinhTram[i];
        const v = loTrinhTram[i + 1];
        if (toaDoBanDo[u] && toaDoBanDo[v]) {
            ctx.beginPath();
            ctx.moveTo(toaDoBanDo[u][0], toaDoBanDo[u][1]);
            ctx.lineTo(toaDoBanDo[v][0], toaDoBanDo[v][1]);
            ctx.strokeStyle = "black";
            ctx.lineWidth = 5;
            ctx.stroke();
        }
    }

    let dem = 0;
    for (const tenTram in toaDoBanDo) {
        const x = toaDoBanDo[tenTram][0];
        const y = toaDoBanDo[tenTram][1];
        const laMetro = tenTram.startsWith("Ga ");
        const namTrenLoTrinh = loTrinhTram.includes(tenTram);

        ctx.beginPath();
        ctx.arc(x, y, namTrenLoTrinh ? 7 : 4.5, 0, Math.PI * 2);
        ctx.fillStyle = namTrenLoTrinh ? "black" : (laMetro ? "blue" : "green");
        ctx.fill();
        ctx.strokeStyle = "white";
        ctx.lineWidth = 2;
        ctx.stroke();

        ctx.font = (namTrenLoTrinh ? "bold 11px " : "10px ") + FONT_CHU;
        const tenNgan = tenTram
            .replace("Ga ", "")
            .replace("Bến xe ", "BX ")
            .replace("Trạm ", "");

        const rongChu = ctx.measureText(tenNgan).width;
        let chuX = x - rongChu / 2;
        let chuY = y + 15;

        if (laMetro) {
            chuX = x - rongChu / 2;
            chuY = (dem % 2 === 0) ? (y - 12) : (y + 20);
        }

        ctx.fillStyle = namTrenLoTrinh ? "white" : "rgba(255, 255, 206, 1)";
        ctx.fillRect(chuX - 2, chuY - 9, rongChu + 4, 12);
        if (namTrenLoTrinh) {
            ctx.strokeStyle = "blue";
            ctx.lineWidth = 0.8;
            ctx.strokeRect(chuX - 2, chuY - 9, rongChu + 4, 12);
        }

        ctx.fillStyle = namTrenLoTrinh ? "blue" : "black";
        ctx.fillText(tenNgan, chuX, chuY);
        dem++;
    }
}

window.onload = function () {
    taiDuLieuBanDoTuFile();
};

taiDuLieuBanDoTuFile();

async function guiYeuCauTimDuong() {
    dongBoTimKiem("di");
    dongBoTimKiem("den");

    const duLieuGui = {
        diem_di: document.getElementById("diem_di").value,
        diem_den: document.getElementById("diem_den").value,
        thuat_toan: document.getElementById("thuat_toan").value,
        tieu_chi: document.getElementById("tieu_chi").value,
        khung_gio: document.getElementById("khung_gio").value,
        thoi_tiet: document.getElementById("thoi_tiet").value
    };

    if (duLieuGui.diem_di === duLieuGui.diem_den) {
        alert("Điểm đi và điểm đến trùng nhau!");
        return;
    }

    const phanHoi = await fetch("/tim-lo-trinh", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(duLieuGui)
    });
    const ketQua = await phanHoi.json();

    const hopKetQua = document.getElementById("hop_ket_qua");
    hopKetQua.style.display = "block";

    if (!ketQua.ThanhCong) {
        document.getElementById("thong_tin_tong").innerText = "Không tìm thấy đường đi!";
        document.getElementById("danh_sach_buoc").innerHTML = "";
        veBanDo();
        return;
    }

    const tongVeSo = Number(String(ketQua.TongVe).replace(/[^\d.-]/g, "")) || 0;
    document.getElementById("thong_tin_tong").innerHTML =
        "<b>Tổng thời gian:</b> " + ketQua.TongTg + "p | " +
        "<b>Vé:</b> " + tongVeSo.toLocaleString("vi-VN") + "đ | " +
        "<b>Đổi tuyến:</b> " + ketQua.SoChuyen + "<br>" +
        "<b>Bayes:</b> Tỷ lệ trễ buýt <b>" + ketQua.xs_tre + "%</b> (+" + ketQua.tg_tre_buyt + "p chờ)";

    const ul = document.getElementById("danh_sach_buoc");
    ul.innerHTML = "";
    let danhSachTramDiQua = [duLieuGui.diem_di];

    for (let idx = 0; idx < ketQua.LoTrinh.length; idx++) {
        const buoc = ketQua.LoTrinh[idx];
        const li = document.createElement("li");
        li.innerText = buoc;
        ul.appendChild(li);

        if (idx > 0 && buoc.includes("➔ ")) {
            const tenTram = buoc.split("➔ ")[1].split(" (+")[0].trim();
            danhSachTramDiQua.push(tenTram);
        }
    }

    veBanDo(danhSachTramDiQua);
}

