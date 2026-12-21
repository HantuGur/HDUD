"""Sumbu — laboratorium aljabar linear untuk dijalankan di komputer sendiri."""

from pathlib import Path
import base64
import streamlit as st
import numpy as np
from team import roster
from PIL import Image
from algebra import OPS, SIGNS, solve, num, vec, norm
from charts import build, BLUE, ORANGE
from geometry import TRANSFORMS, AXES, matrix, sample, read_photo, compare, png

st.set_page_config(
    page_title="Sumbu · Aljabar Linear",
    page_icon="↗",
    layout="wide",
    initial_sidebar_state="collapsed",
)
root = Path(__file__).parent


def fonts():
    return (
        "@font-face{font-family:Book;src:url(data:font/ttf;base64,"
        + base64.b64encode((root / "italic.ttf").read_bytes()).decode()
        + ") format('truetype');font-style:italic;font-weight:400;}"
        + "".join(
            "@font-face{font-family:Sumbu;src:url(data:font/ttf;base64,"
            + base64.b64encode((root / f"font{w}.ttf").read_bytes()).decode()
            + ") format('truetype');font-weight:"
            + str(w)
            + ";}"
            for w in (400, 700)
        )
    )


st.html(
    "<style>" + fonts() + (root / "style.css").read_text(encoding="utf-8") + "</style>"
)
S = st.session_state
S.setdefault("page", 2)
S.setdefault("file_id", 0)
S.setdefault("epoch", 0)


def wid(name):
    return f"{name}_{S.epoch}"


def go(page):
    S.page = page


def reset():
    prefix = "v_" if S.page == 0 else "t_"
    for key in list(S):
        if key.startswith(prefix):
            del S[key]
    S.epoch += 1
    if S.page:
        S.file_id += 1


def change_op():
    if S[wid("v_op")] == OPS[4]:
        S[wid("v_dim")] = "3D"


def icon(key, sz=20, color=None):
    paths = {
        "input": '<path d="M3 6h5m4 0h9M3 12h11m4 0h3M3 18h3m4 0h11"/><circle cx="10" cy="6" r="2"/><circle cx="16" cy="12" r="2"/><circle cx="8" cy="18" r="2"/>',
        "graph": '<path d="M4 3v17h17M8 14l4-5 3 3 5-7m-5 0h5v5"/>',
        "image": '<rect x="3" y="3" width="18" height="18" rx="3"/><path d="M3 17l5-5 5 5 3-3 5 5"/><circle cx="15" cy="8" r="2"/>',
        "matrix": '<path d="M7 3H3v18h4M17 3h4v18h-4M8 9h1m6 0h1M8 15h1m6 0h1"/>',
        "arrow": '<path d="M5 19 19 5M6 5h13v13"/>',
        "result": '<path d="m14 3-10 11h7l-1 7 10-12h-7l1-6z"/>',
        "info": '<circle cx="12" cy="12" r="9"/><path d="M12 11v5m0-9v.1"/>',
    }
    svg = f'<svg aria-hidden="true" width="{sz}" height="{sz}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round">{paths[key]}</svg>'
    return svg_img(
        svg.replace(
            "currentColor",
            color
            or {"arrow": BLUE, "result": "#087966", "info": "#585956"}.get(
                key, "#C93C14"
            ),
        ),
        sz,
    )


def svg_img(svg, sz):
    data = base64.b64encode(
        svg.replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ').encode()
    ).decode()
    return f'<img alt="" width="{sz}" height="{sz}" src="data:image/svg+xml;base64,{data}">'


def heading(key, title):
    st.html(f'<div class="section">{icon(key)}{title}</div>')


def hint(text):
    st.html(f'<div class="hint">{icon("info", 16)}<span>{text}</span></div>')


@st.dialog("Panduan singkat")
def guide():
    st.write(
        "Di Home, putar torus dengan menyeretnya atau menekan tombol panah. Tombol panah melingkar mengembalikan posisi awal."
    )
    st.markdown("**Operasi vektor**")
    st.write(
        "Pilih operasi dan dimensi. Ketik angka lalu tekan Enter. Gunakan titik untuk desimal. Nilai komponen boleh dari −100 hingga 100. Cross product otomatis memakai 3D."
    )
    st.write(
        "Seret bidang 2D untuk menggeser, atau seret grafik 3D untuk memutar. Arahkan kursor ke grafik untuk alat zoom. Klik dua kali untuk memulihkan tampilan."
    )
    st.markdown("**Transformasi geometri**")
    st.write(
        "Pakai contoh bawaan atau unggah gambar. Pusat gambar adalah (0, 0). Sumbu x positif ke kanan dan y positif ke atas. Bagian kotak-kotak menandai area transparan."
    )
    st.write(
        "Tombol Atur ulang mengembalikan contoh awal pada menu aktif. Unduh hasil sebelum mengganti gambar atau menutup sesi."
    )
    st.caption("Sumbu · Laboratorium Aljabar Linear")


@st.dialog("Langkah perhitungan")
def explain(i, r, a, b, k):
    st.markdown("**" + OPS[i] + "**")
    st.latex(
        [
            r"A+B=(a_j+b_j)_j",
            r"A-B=(a_j-b_j)_j",
            r"kA=(ka_j)_j",
            r"A\cdot B=\sum_j a_j b_j",
            r"A\times B=\begin{pmatrix}a_y b_z-a_z b_y\\a_z b_x-a_x b_z\\a_x b_y-a_y b_x\end{pmatrix}",
            r"\|A\|=\sqrt{\sum_j a_j^2}",
            r"\theta=\arccos\frac{A\cdot B}{\|A\|\|B\|}",
            r"\mathrm{proj}_{B}A=\frac{A\cdot B}{B\cdot B}B",
        ][i]
    )
    st.write(r.note)
    if r.steps:
        for j, s in enumerate(r.steps, 1):
            st.write(f"**{j}.**  {s}")
        st.caption(
            "Tampilan dibulatkan hingga 5 angka signifikan. Perhitungan memakai nilai penuh."
        )


with st.container(
    key="topbar", horizontal=True, vertical_alignment="center", gap="small"
):
    mark = (
        '<svg width="42" height="42" viewBox="0 0 42 42">'
        + "".join(
            f'<path d="M21 20 L18 2 L24 2 Z" fill="#E94A1C" transform="rotate({i * 20} 21 21)"/>'
            for i in range(18)
        )
        + "</svg>"
    )
    logo = svg_img(mark, 40)
    st.html(f'<div class="brand">{logo}Sumbu</div>', width="content")
    for j, name in [(2, "Home"), (0, "Vektor"), (1, "Transformasi")]:
        st.button(
            name,
            key="nav" + str(j),
            type="primary" if S.page == j else "tertiary",
            on_click=go,
            args=(j,),
        )
    if st.button("Panduan", icon=":material/menu_book:", key="guide", type="tertiary"):
        guide()


def home():
    with st.container(key="front"):
        first, second = st.columns(
            [0.47, 0.53], vertical_alignment="center", gap="small"
        )
        with first:
            st.html("""
            <div class="cover">
            <div class="overline"><span></span>PROYEK AKHIR</div>
            <h1>Aljabar<br><em>Linear</em><b>.</b></h1>
            <p>Ubah arah vektor, putar gambar, dan lihat cara kerja matriks lewat grafik interaktif.</p>
            </div>""")
            with st.container(key="ctas", horizontal=True, gap="small", wrap=False):
                st.button(
                    "Operasi vektor",
                    icon=":material/arrow_forward:",
                    icon_position="right",
                    type="primary",
                    on_click=go,
                    args=(0,),
                    key="openv",
                )
                st.button(
                    "Transformasi",
                    icon=":material/arrow_forward:",
                    icon_position="right",
                    on_click=go,
                    args=(1,),
                    key="opent",
                )
        with second:
            diagram = (root / "torus.html").read_text(encoding="utf-8")
            if hasattr(st, "iframe"):
                st.iframe(
                    diagram,
                    height="content",
                    alt="Torus interaktif dalam koordinat tiga dimensi",
                )
            else:
                import streamlit.components.v1 as components

                components.html(diagram, height=405)
    roster()


def intro(title, desc):
    with st.container(
        key="intro",
        horizontal=True,
        vertical_alignment="center",
        horizontal_alignment="distribute",
    ):
        st.html(
            f'<div class="introtext"><h1>{title}</h1><div>{desc}</div></div>',
            width="content",
        )
        st.button(
            "Atur ulang", icon=":material/restart_alt:", on_click=reset, key="clear"
        )


def components(tag, defaults, n, col):
    st.html(
        f'<div class="vlabel" style="color:{col}">{icon("arrow", 18, col)} Vektor {tag}</div>'
    )
    values = []
    with st.container(key="row" + tag, horizontal=True, wrap=False, gap="small"):
        for j in range(n):
            axis = "xyz"[j]
            key = wid(f"v_{tag}{j}")
            with st.container(key="entry" + tag + axis):
                st.html(f'<div class="coord">{axis}</div>')
                values.append(
                    st.number_input(
                        f"{tag} {axis}",
                        -100.0,
                        100.0,
                        float(defaults[j]),
                        step=1.0,
                        key=key,
                        format="%g",
                        label_visibility="collapsed",
                    )
                )
    return np.array(values)


def vectors():
    intro(
        "Operasi vektor",
        "Pilih operasi dan masukkan komponen vektor untuk melihat hasilnya.",
    )
    left, right = st.columns([0.385, 0.615], gap="medium")
    with left:
        with st.container(key="settings", border=True):
            heading("input", "Pengaturan")
            op = st.selectbox("Operasi", OPS, key=wid("v_op"), on_change=change_op)
            i = OPS.index(op)
            if i == 4 and S.get(wid("v_dim")) != "3D":
                S[wid("v_dim")] = "3D"
            dim = st.segmented_control(
                "Dimensi",
                ["2D", "3D"],
                key=wid("v_dim"),
                default="2D" if wid("v_dim") not in S else None,
                required=True,
                disabled=i == 4,
                width="stretch",
            )
            if i == 4:
                st.caption("Cross product selalu memakai tiga dimensi.")
            n = 3 if dim == "3D" else 2
            a = components("A", [4, 1, 2], n, BLUE)
            b = (
                components("B", [1, 3, 1], n, ORANGE)
                if i not in (2, 5)
                else np.zeros(n)
            )
            k = (
                st.number_input(
                    "Skalar k",
                    -100.0,
                    100.0,
                    2.0,
                    step=0.5,
                    key=wid("v_scale"),
                    format="%g",
                )
                if i == 2
                else 2.0
            )
        r = solve(i, a, b, k)
        value = (
            "Tidak terdefinisi"
            if r.value is None
            else vec(r.value)
            if r.is_vector
            else num(r.value) + ("°" if i == 6 else "")
        )
        with st.container(key="answer", border=True, gap="small"):
            st.html(
                f'<div class="answerlabel">{icon("result", 17)} Hasil perhitungan</div><div class="value">{SIGNS[i]} = {value}</div>'
            )
            if r.value is None:
                st.write(r.note)
            elif st.button(
                "Lihat langkah perhitungan",
                icon=":material/arrow_forward:",
                icon_position="right",
                key="steps",
                type="tertiary",
            ):
                explain(i, r, a, b, k)
    with right:
        with st.container(key="graph", border=True):
            with st.container(
                horizontal=True,
                horizontal_alignment="distribute",
                vertical_alignment="center",
            ):
                heading("graph", "Visualisasi")
                grid = st.toggle("Garis kisi", True, key=wid("v_grid"))
            fig, arrows = build(i, a, b, r, grid)
            st.plotly_chart(
                fig,
                theme=None,
                key=wid(f"plot_{n}_{i}"),
                config=dict(
                    displaylogo=False,
                    scrollZoom=False,
                    modeBarButtonsToRemove=["select2d", "lasso2d"],
                    toImageButtonOptions=dict(filename="Sumbu-vektor", scale=2),
                ),
            )
            legend = "".join(
                f'<span><i style="background:{color}"></i>{name} {vec(v)}</span>'
                for name, v, color in arrows
            )
            st.html(f'<div class="leg">{legend}</div>')
            if any(norm(v) == 0 for _, v, _ in arrows):
                hint("Vektor nol berada di titik asal dan tidak memiliki arah.")
            elif r.is_vector and any(
                abs(abs(float(v @ w)) - norm(v) * norm(w)) < 1e-10 and float(v @ w) > 0
                for j, (_, v, _) in enumerate(arrows)
                for _, w, _ in arrows[:j]
            ):
                hint(
                    "Vektor yang searah saling menutupi. Bandingkan nilai komponennya di legenda."
                )
            else:
                hint(
                    "Seret grafik untuk memutar tampilan 3D."
                    if n == 3
                    else "Seret untuk menggeser grafik. Klik dua kali untuk mengembalikan tampilan."
                )


def transformations():
    intro(
        "Transformasi geometri",
        "Lihat bagaimana matriks mengubah posisi, ukuran, dan bentuk gambar.",
    )
    left, right = st.columns([0.355, 0.645], gap="medium")
    with left:
        with st.container(key="settings", border=True):
            heading("input", "Pengaturan")
            file = st.file_uploader(
                "Unggah gambar",
                type=["png", "jpg", "jpeg", "webp"],
                key="file" + str(S.file_id),
            )
            if file is None:
                original = sample()
                st.caption("Contoh bawaan aktif. Unggah gambar untuk menggantinya.")
            else:
                try:
                    original, dims = read_photo(file.getvalue())
                except (ValueError, OSError, Image.DecompressionBombError, SyntaxError):
                    st.error(
                        "Gambar tidak terbaca atau terlalu besar. Gunakan PNG, JPG, atau WebP hingga 20 megapiksel."
                    )
                    return
                if dims != original.size:
                    st.caption(
                        "Gambar diperkecil secara proporsional. Satuan piksel mengikuti ukuran kerja."
                    )
            w, h = original.size
            choice = st.selectbox("Transformasi", TRANSFORMS, key=wid("t_op"))
            i = TRANSFORMS.index(choice)
            q = 0
            if i == 0:
                p = st.slider("Sudut rotasi (°)", -180, 180, 30, key=wid("t_angle"))
                desc = f"θ = {p}°"
                note = "Sudut positif memutar gambar berlawanan arah jarum jam."
            elif i == 1:
                p = st.slider("Faktor horizontal", 0.1, 3.0, 1.4, 0.1, key=wid("t_sx"))
                q = (
                    p
                    if st.checkbox("Kunci proporsi", True, key=wid("t_lock"))
                    else st.slider(
                        "Faktor vertikal", 0.1, 3.0, 0.8, 0.1, key=wid("t_sy")
                    )
                )
                desc = f"sₓ = {num(p)}, sᵧ = {num(q)}"
                note = "Faktor 1 mempertahankan ukuran awal. Faktor 2 menggandakan ukuran pada sumbu tersebut."
            elif i == 2:
                p = AXES.index(st.selectbox("Cermin terhadap", AXES, key=wid("t_axis")))
                desc = AXES[p]
                note = "Setiap titik berpindah ke sisi lain dengan jarak yang sama dari cermin."
            elif i == 3:
                along = st.radio(
                    "Arah kemiringan",
                    ["Horizontal", "Vertikal"],
                    horizontal=True,
                    key=wid("t_shear"),
                )
                f = st.slider("Faktor kemiringan", -2.0, 2.0, 0.5, 0.05, key=wid("t_k"))
                p, q = (f, 0) if along == "Horizontal" else (0, f)
                desc = f"kₓ = {num(p)}, kᵧ = {num(q)}"
                note = "Kemiringan horizontal mengubah x sesuai nilai y. Kemiringan vertikal mengubah y sesuai nilai x."
            else:
                p = st.slider("Geser x (px)", -w, w, w // 4, key=wid("t_tx"))
                q = st.slider("Geser y (px)", -h, h, h // 5, key=wid("t_ty"))
                desc = f"Δx = {p} px, Δy = {q} px"
                note = "Nilai positif menggeser gambar ke kanan pada sumbu x dan ke atas pada sumbu y."
            hint(note)
    M = matrix(i, p, q)
    before, after = compare(original, M)
    binary = png(after)
    with right:
        with st.container(key="graph", border=True):
            heading("image", "Perbandingan gambar")
            cells = st.columns(2)
            for cell, label, data in zip(
                cells, ["Gambar asli", "Hasil transformasi"], [png(before), binary]
            ):
                with cell:
                    txt = base64.b64encode(data).decode()
                    st.html(
                        f'<div class="photo"><div class="board"><img alt="{label}" src="data:image/png;base64,{txt}"></div><div class="piclabel">{label}</div></div>'
                    )
            st.caption(
                f"Gambar kerja {w} × {h} px · Kanvas bersama {after.width} × {after.height} px"
            )
            st.download_button(
                "Unduh hasil PNG",
                binary,
                "sumbu-" + choice.lower() + ".png",
                "image/png",
                icon=":material/download:",
                type="primary",
                on_click="ignore",
            )
        with st.container(key="matrix", border=True):
            heading("matrix", "Matriks transformasi")
            st.html(f'<div class="params">{choice} &nbsp;·&nbsp; {desc}</div>')
            rows = r" \\ ".join(" & ".join(num(x) for x in row) for row in M)
            st.latex(
                r"\begin{bmatrix} x' \\ y' \\ 1 \end{bmatrix} = \begin{bmatrix}"
                + rows
                + r"\end{bmatrix}\begin{bmatrix} x \\ y \\ 1 \end{bmatrix}"
            )
            hint(
                "Titik asal berada di pusat gambar. Arah positif x ke kanan dan y ke atas. Kedua panel memakai skala yang sama."
            )


if S.page == 2:
    home()
elif S.page == 0:
    vectors()
else:
    transformations()
