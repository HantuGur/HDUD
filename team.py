"""Identitas tim, tersimpan hanya ketika aplikasi terikat ke localhost."""

from pathlib import Path
from tempfile import NamedTemporaryFile
import json
from html import escape
import base64
import streamlit as st

ROOT = Path(__file__).resolve().parent
PRIVATE = ROOT / ".streamlit" / "tim.json"
PUBLIC = ROOT / "tim-publik.json"


def editable():
    return st.get_option("server.address") in ("127.0.0.1", "::1", "localhost")


def clean(data):
    members = data.get("members", []) if isinstance(data, dict) else []

    def field(obj, key):
        return str(obj.get(key, "") or "").strip()[:80] if isinstance(obj, dict) else ""

    return dict(
        group=field(data, "group"),
        kelas=field(data, "kelas"),
        members=[
            {
                k: field(members[i], k)
                if isinstance(members, list) and i < len(members)
                else ""
                for k in ["name", "id"]
            }
            for i in range(3)
        ],
    )


def load():
    path = PRIVATE if editable() and PRIVATE.exists() else PUBLIC
    if path.exists():
        try:
            return clean(json.loads(path.read_text(encoding="utf-8-sig")))
        except (OSError, ValueError):
            st.warning(
                "File identitas tim tidak terbaca. Periksa salinan profil sebelum menyimpan data baru."
            )
    return clean({})


def store(data):
    if not editable():
        raise PermissionError("Hanya bisa diedit di komputer lokal.")
    PRIVATE.parent.mkdir(exist_ok=True)
    with NamedTemporaryFile(
        mode="w", encoding="utf-8", dir=PRIVATE.parent, delete=False
    ) as tmp:
        json.dump(clean(data), tmp, ensure_ascii=False, indent=2)
    Path(tmp.name).replace(PRIVATE)


@st.dialog("Edit tim", width="medium")
def edit(data):
    if not editable():
        return
    st.caption(
        "Semua kolom boleh dikosongkan. Perubahan tersimpan di folder proyek ini."
    )
    with st.form("team_form", enter_to_submit=False):
        a, b = st.columns(2)
        out = {
            "group": a.text_input(
                "Nomor kelompok", data["group"], max_chars=16, placeholder="Misal 05"
            ),
            "kelas": b.text_input(
                "Kelas", data["kelas"], max_chars=45, placeholder="Misal IE Class 2"
            ),
            "members": [],
        }
        for i, m in enumerate(data["members"]):
            a, b = st.columns([0.59, 0.41])
            who = ["ketua", "anggota 1", "anggota 2"][i]
            out["members"].append(
                {
                    "name": a.text_input(
                        f"Nama {who}",
                        m["name"],
                        max_chars=72,
                        placeholder="Nama lengkap",
                    ),
                    "id": b.text_input(
                        f"Student ID {who}",
                        m["id"],
                        max_chars=30,
                        placeholder="Nomor mahasiswa",
                    ),
                }
            )
        if st.form_submit_button("Simpan perubahan", type="primary", width="stretch"):
            try:
                store(out)
            except OSError:
                st.error(
                    "Folder ini tidak bisa ditulis. Ekstrak ZIP ke Documents lalu coba lagi."
                )
            else:
                st.rerun()


def emblem(i):
    # Tiga gambar geometri dibentuk dari elips dan garis.
    if i == 0:
        shapes = "".join(
            f'<ellipse cx="36" cy="36" rx="13" ry="32" transform="rotate({r} 36 36)"/>'
            for r in range(0, 180, 12)
        )
    elif i == 1:
        shapes = "".join(
            f'<rect x="13" y="13" width="46" height="46" transform="rotate({4 * r} 36 36)"/>'
            for r in range(15)
        )
    else:
        shapes = "".join(
            f'<ellipse cx="{23 + r * 1.75}" cy="36" rx="14" ry="27"/>'
            for r in range(16)
        )
        shapes = f'<g transform="rotate(-38 36 36)">{shapes}</g>'
    color = ["#d74416", "#284daa", "#12735d"][i]
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" fill="none" stroke="{color}" stroke-width="1.35">{shapes}</svg>'
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


def roster():
    data = load()
    group = " · ".join(
        filter(
            None,
            [
                "Kelompok " + escape(data["group"]) if data["group"] else "",
                escape(data["kelas"]),
            ],
        )
    )
    with st.container(key="roster", gap="small"):
        with st.container(
            key="rosterhead",
            horizontal=True,
            horizontal_alignment="distribute",
            vertical_alignment="center",
        ):
            st.html(
                f'<div class="byline"><h2>Tim penyusun</h2><span>{group}</span></div>',
                width="content",
            )
            if editable() and st.button(
                "Edit tim", key="editteam", icon=":material/edit:", type="tertiary"
            ):
                edit(data)
        people = []
        for i, member in enumerate(data["members"]):
            role = ["Ketua", "Anggota 1", "Anggota 2"][i]
            nm = escape(member["name"])
            sid = escape(member["id"]) or "—"
            title = f"<small>{role}</small>" if nm else ""
            people.append(
                f'<div class="member"><img src="{emblem(i)}" alt=""><div>{title}<strong>{nm or role}</strong><span>Student ID &nbsp; {sid}</span></div></div>'
            )
        st.html('<div class="people">' + "".join(people) + "</div>")
