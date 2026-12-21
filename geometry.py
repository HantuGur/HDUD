"""Konvensi Kartesius, pusat gambar sebagai titik asal. Titik adalah vektor kolom."""

from io import BytesIO
import math
import numpy as np
from PIL import Image, ImageDraw, ImageOps

TRANSFORMS = ("Rotasi", "Skala", "Refleksi", "Shearing", "Translasi")
AXES = ("Sumbu x", "Sumbu y", "Garis y = x", "Garis y = −x", "Titik asal")


def matrix(i, p, q=0):
    M = np.eye(3)
    if i == 0:
        a = math.radians(p)
        c, s = math.cos(a), math.sin(a)
        M[:2, :2] = [[c, -s], [s, c]]
    elif i == 1:
        M[0, 0], M[1, 1] = p, q
    elif i == 2:
        M[:2, :2] = (
            [[1, 0], [0, -1]],
            [[-1, 0], [0, 1]],
            [[0, 1], [1, 0]],
            [[0, -1], [-1, 0]],
            [[-1, 0], [0, -1]],
        )[p]
    elif i == 3:
        M[:2, :2] = [[1, p], [q, 1]]
    elif i == 4:
        M[0, 2], M[1, 2] = p, q
    else:
        raise ValueError("Transformasi tidak dikenal")
    M[np.abs(M) < 1e-12] = 0
    return M


def sample():
    # Poster uji geometris asimetris, agar perubahan arah mudah dilihat.
    img = Image.new("RGB", (960, 720), "#fff1d5")
    d = ImageDraw.Draw(img)
    ink, blue, red, gold, green, cream = (
        "#15283d",
        "#504ae2",
        "#f76644",
        "#ffbf35",
        "#00897c",
        "#fff1d5",
    )
    d.rectangle((0, 0, 319, 359), blue)
    d.ellipse((38, 58, 282, 302), gold)
    d.pieslice((370, 40, 650, 320), 90, 270, fill=red)
    d.rectangle((510, 40, 639, 319), red)
    d.rectangle((640, 0, 959, 359), ink)
    for x in range(640, 960, 64):
        d.polygon([(x, 359), (x + 64, 359), (x + 64, 0)], fill=green)
    d.rectangle((0, 360, 319, 719), gold)
    for r in range(316, 0, -50):
        d.pieslice(
            (-r, 720 - r, r, 720 + r),
            270,
            360,
            fill=ink if (316 - r) // 50 % 2 == 0 else gold,
        )
    d.rectangle((320, 360, 639, 719), green)
    d.polygon([(320, 720), (640, 360), (640, 720)], fill=blue)
    d.polygon(
        [
            (380, 550),
            (480, 437),
            (580, 550),
            (521, 550),
            (521, 647),
            (439, 647),
            (439, 550),
        ],
        fill=cream,
    )
    d.rectangle((640, 360, 959, 719), red)
    for x in [720, 880]:
        for y in [450, 630]:
            d.ellipse((x - 60, y - 60, x + 60, y + 60), fill=cream)
    return img.convert("RGBA")


def read_photo(data):
    with Image.open(BytesIO(data), formats=["PNG", "JPEG", "WEBP"]) as im:
        if im.width * im.height > 20_000_000:
            raise ValueError("Ukuran maksimum 20 megapiksel.")
        out = ImageOps.exif_transpose(im).convert("RGBA")
        original = out.size
        out.thumbnail((1600, 1600), Image.Resampling.LANCZOS)
        return out, original


def compare(im, M):
    # Kedua panel menggunakan kanvas dengan batas yang sama, termasuk perpindahan.
    w, h = im.size
    base = np.array([[1, 0, -w / 2], [0, -1, h / 2], [0, 0, 1.0]])
    corners = base @ np.array([[0, w, w, 0], [0, 0, h, h], [1, 1, 1, 1]])
    both = np.hstack((corners, M @ corners))
    left, bottom = both[:2].min(axis=1)
    right, top = both[:2].max(axis=1)
    scale = min(1.0, 2400 / max(right - left, top - bottom))
    canvas = tuple(
        max(1, math.ceil(round(v * scale, 9))) for v in (right - left, top - bottom)
    )
    screen = np.array(
        [[scale, 0, -left * scale], [0, -scale, top * scale], [0, 0, 1.0]]
    )

    def render(m):
        inverse = np.linalg.inv(screen @ m @ base)
        return im.transform(
            canvas,
            Image.Transform.AFFINE,
            tuple(inverse[:2].flatten()),
            resample=Image.Resampling.BICUBIC,
        )

    return render(np.eye(3)), render(M)


def png(im):
    data = BytesIO()
    im.save(data, "PNG")
    return data.getvalue()
