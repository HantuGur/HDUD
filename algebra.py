"""Rumus dan langkah perhitungan. Modul ini tidak bergantung pada tampilan."""

import math
from dataclasses import dataclass
import numpy as np

OPS = (
    "Penjumlahan",
    "Pengurangan",
    "Perkalian skalar",
    "Dot product",
    "Cross product",
    "Panjang vektor",
    "Sudut antarvektor",
    "Proyeksi A pada B",
)
SIGNS = ("A + B", "A − B", "k × A", "A · B", "A × B", "‖A‖", "∠(A, B)", "proj B (A)")


def num(x):
    if x == 0:
        return "0"
    return f"{x:.5g}"


def vec(v):
    return "(" + ", ".join(map(num, v)) + ")"


def norm(v):
    return float(np.linalg.norm(v))


def squared(v):
    return " + ".join(f"({num(x)})²" for x in v)


def products(a, b):
    return " + ".join(f"({num(x)} × {num(y)})" for x, y in zip(a, b))


@dataclass
class Result:
    value: object
    steps: list
    note: str

    @property
    def is_vector(self):
        return isinstance(self.value, np.ndarray)


def solve(i, a, b, k=2.0):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ab = float(a @ b)
    la, lb = norm(a), norm(b)
    if i in (0, 1):
        s = "+" if i == 0 else "−"
        r = a + b if i == 0 else a - b
        work = ", ".join(f"{num(x)} {s} ({num(y)})" for x, y in zip(a, b))
        return Result(
            r,
            [f"{vec(a)} {s} {vec(b)}", f"({work})", vec(r)],
            "Jumlahkan komponen yang searah sumbu. Garis putus-putus membantu melihat jajargenjang."
            if i == 0
            else "Kurangi komponen A dengan komponen B. Panah dari ujung B ke ujung A punya arah dan panjang yang sama dengan hasilnya.",
        )
    if i == 2:
        r = k * a
        return Result(
            r,
            [
                f"{num(k)} × {vec(a)}",
                "(" + ", ".join(f"{num(k)} × ({num(v)})" for v in a) + ")",
                vec(r),
            ],
            "Kalikan setiap komponen A dengan k. Nilai negatif membalik arah, dan k = 0 menghasilkan vektor nol.",
        )
    if i == 3:
        return Result(
            ab,
            [products(a, b), num(ab)],
            "Kalikan komponen yang bersesuaian, lalu jumlahkan. Hasilnya berupa angka. Untuk dua vektor tak nol, hasil nol berarti keduanya tegak lurus.",
        )
    if i == 4:
        if len(a) != 3:
            raise ValueError("Cross product memerlukan tiga komponen.")
        r = np.cross(a, b)
        lines = [
            f"{'xyz'[j]} = ({num(a[u])} × {num(b[v])}) − ({num(a[v])} × {num(b[u])}) = {num(r[j])}"
            for j, (u, v) in enumerate(((1, 2), (2, 0), (0, 1)))
        ]
        return Result(
            r,
            lines + [vec(r)],
            "Gunakan kaidah tangan kanan. Hasil tak nol tegak lurus terhadap A dan B. Luas jajargenjang sama dengan panjang hasilnya.",
        )
    if i == 5:
        return Result(
            la,
            [f"√({squared(a)})", f"√({num(a @ a)})", num(la)],
            "Panjang vektor adalah jarak dari titik asal ke ujung panah. Jumlahkan kuadrat semua komponen lalu tarik akar.",
        )
    if i == 6:
        if not la or not lb:
            return Result(
                None,
                [],
                "Sudut tidak terdefinisi untuk vektor nol. Isi minimal satu komponen bukan nol pada setiap vektor.",
            )
        # atan2(sin, cos) tetap akurat saat kedua vektor hampir sejajar.
        sina = norm(np.cross(a, b)) if len(a) == 3 else abs(a[0] * b[1] - a[1] * b[0])
        angle = math.degrees(math.atan2(sina, ab))
        return Result(
            angle,
            [
                f"A · B = {products(a, b)} = {num(ab)}",
                f"‖A‖ = {num(la)}   dan   ‖B‖ = {num(lb)}",
                f"θ = arccos({num(ab)} / ({num(la)} × {num(lb)}))",
                num(angle) + "°",
            ],
            "Sudut terkecil antara A dan B berada dalam rentang 0° sampai 180°.",
        )
    if i == 7:
        if not lb:
            return Result(
                None,
                [],
                "Proyeksi membutuhkan arah B. Ubah salah satu komponen B agar nilainya bukan nol.",
            )
        r = (ab / (b @ b)) * b
        return Result(
            r,
            [
                f"A · B = {products(a, b)} = {num(ab)}",
                f"B · B = {squared(b)} = {num(b @ b)}",
                f"({num(ab)} / {num(b @ b)}) × {vec(b)}",
                vec(r),
            ],
            "Proyeksi menunjukkan bagian A yang searah sumbu B. Selisih A dan proyeksinya tegak lurus terhadap B.",
        )
    raise ValueError("Operasi tidak dikenal.")
