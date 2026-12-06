const form = document.getElementById("form-nhan-dien");
const input = document.getElementById("anh-bien-bao");
const xemTruoc = document.getElementById("xem-truoc");
const ketQua = document.getElementById("ket-qua");
const nut = document.getElementById("nut-nhan-dien");

input.addEventListener("change", () => {
    const tep = input.files[0];
    if (!tep) return;
    xemTruoc.src = URL.createObjectURL(tep);
    xemTruoc.hidden = false;
    ketQua.textContent = "";
});

form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (!input.files[0]) return;

    nut.disabled = true;
    nut.textContent = "Đang nhận diện...";
    ketQua.textContent = "";

    const duLieu = new FormData();
    duLieu.append("anh", input.files[0]);

    try {
        const phanHoi = await fetch("/api/nhan-dien-bien-bao", {
            method: "POST",
            body: duLieu,
        });
        const duLieuJson = await phanHoi.json();
        if (!phanHoi.ok || !duLieuJson.success) {
            throw new Error(duLieuJson.error || "Không thể nhận diện ảnh.");
        }

        ketQua.replaceChildren();
        const heading = document.createElement("h2");
        heading.textContent = "So sánh kết quả hai mô hình";
        ketQua.appendChild(heading);
        const grid = document.createElement("div");
        grid.className = "so-sanh-mo-hinh";
        for (const [tenMoHinh, kq] of Object.entries(duLieuJson.results)) {
            const card = document.createElement("article");
            card.className = "ket-qua-khoi";
            const ten = document.createElement("h3");
            ten.textContent = tenMoHinh === "cnn" ? "CNN tự thiết kế" : "MobileNetV2 Transfer Learning";
            card.appendChild(ten);
            for (const dong of [
                `Mã biển: ${kq.ma}`,
                `Tên biển: ${kq.ten}`,
                `Độ tin cậy: ${(kq.do_tin_cay * 100).toFixed(2)}%`,
                `Ý nghĩa: ${kq.y_nghia}`,
            ]) {
                const p = document.createElement("p");
                p.textContent = dong;
                card.appendChild(p);
            }
            if (tenMoHinh === duLieuJson.selected_model) {
                const selected = document.createElement("strong");
                selected.textContent = "Được chọn để dùng trong ứng dụng";
                card.appendChild(selected);
            }
            if (kq.canh_bao) {
                const warning = document.createElement("p");
                warning.className = "loi";
                warning.textContent = kq.canh_bao;
                card.appendChild(warning);
            }
            grid.appendChild(card);
        }
        ketQua.appendChild(grid);
    } catch (loi) {
        ketQua.innerHTML = `<p class="loi">${loi.message}</p>`;
    } finally {
        nut.disabled = false;
        nut.textContent = "Nhận diện";
    }
});
