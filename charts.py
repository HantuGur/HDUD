"""Grafik Plotly 2D dan 3D untuk setiap operasi."""

import math
import numpy as np
import plotly.graph_objects as go
from algebra import vec, norm, SIGNS

BLUE, ORANGE, GREEN = "#2851B4", "#D5461C", "#09795D"


def build(i, a, b, r, grid=True):
    n = len(a)
    O = np.zeros(n)
    arrows = [("A", a, BLUE)]
    if i not in (2, 5):
        arrows.append(("B", b, ORANGE))
    if r.is_vector:
        arrows.append(("P" if i == 7 else SIGNS[i], r.value, GREEN))
    lines = []
    if i == 0:
        lines = [(a, r.value), (b, r.value)]
    if i == 1:
        lines = [(b, a)]
    if i == 7 and r.is_vector:
        lines = [(a, r.value), (b, r.value)]
    if i == 3 and norm(b):
        lines = [(a, b * (a @ b) / (b @ b)), (O, b * (a @ b) / (b @ b))]
    if i == 5:
        lines = [
            (O, np.array([a[0], 0.0] if n == 2 else [a[0], 0.0, 0.0])),
            (np.array([a[0], 0.0] if n == 2 else [a[0], 0.0, 0.0]), a),
        ]
    arc = []
    if i in (3, 6) and norm(a) and norm(b):
        u = a / norm(a)
        v = b / norm(b)
        t = v - u * (v @ u)
        if norm(t) < 1e-12:
            t = np.eye(n)[np.argmin(abs(u))]
            t = t - u * (t @ u)
        t = t / norm(t)
        angle = np.arccos(np.clip(u @ v, -1, 1))
        arc = [
            min(norm(a), norm(b)) * 0.35 * (np.cos(f) * u + np.sin(f) * t)
            for f in np.linspace(0, angle, 60)
        ]
    pts = np.array(
        [O] + [v for _, v, _ in arrows] + [v for line in lines for v in line] + arc
    )
    fig = go.Figure()

    def trace(points, **kwargs):
        coords = {k: list(vals) for k, vals in zip("xyz", zip(*points))}
        fig.add_trace((go.Scatter if n == 2 else go.Scatter3d)(**coords, **kwargs))

    if i == 0 and n == 2:
        trace(
            [O, a, r.value, b, O],
            mode="lines",
            fill="toself",
            fillcolor="rgba(64,75,112,0.045)",
            line=dict(width=0),
            hoverinfo="skip",
        )
    if i == 4 and norm(r.value):
        fig.add_trace(
            go.Mesh3d(
                **{k: list(vals) for k, vals in zip("xyz", zip(O, a, a + b, b))},
                i=[0, 0],
                j=[1, 2],
                k=[2, 3],
                opacity=0.14,
                color=BLUE,
                hoverinfo="skip",
            )
        )
        lines = [(a, a + b), (b, a + b)]
        pts = np.vstack([pts, a + b])
    for p, q in lines:
        trace(
            [p, q],
            mode="lines",
            line=dict(color="#A7B0C9", dash="dash", width=1.7 if n == 2 else 4),
            hoverinfo="skip",
        )
    if arc:
        trace(
            arc,
            mode="lines",
            line=dict(color=GREEN, width=3 if n == 2 else 6),
            hoverinfo="skip",
        )
    low, high = pts.min(axis=0), pts.max(axis=0)
    span = max(high - low) or 4
    pad = span * 0.20
    ranges = [[float(l - pad), float(h + pad)] for l, h in zip(low, high)]
    if n == 2:
        # Skala sumbu x dan y sama. Tampilkan konteks di sekitar titik nol.
        tick = 10 ** math.floor(math.log10(span / 5))
        tick = next(
            a * tick for a in (1, 2, 2.5, 5, 10) if a * tick >= span / 5 - 1e-12
        )
        axis = dict(
            showgrid=grid,
            gridcolor="#E2E6F0",
            gridwidth=1,
            zeroline=True,
            zerolinewidth=1.6,
            zerolinecolor="#8591AC",
            dtick=tick,
            tickfont=dict(color="#6A7690", size=12),
            ticks="",
            showline=False,
            fixedrange=False,
        )
        fig.update_xaxes(**axis, range=ranges[0], scaleanchor="y", scaleratio=1)
        fig.update_yaxes(**axis, range=ranges[1])
        for x, y, s in [(1, 0, "x"), (0, 1, "y")]:
            fig.add_annotation(
                x=x,
                y=y,
                xref="paper" if x else "x",
                yref="paper" if y else "y",
                text=f"<b>{s}</b>",
                font=dict(color="#495471", size=14),
                showarrow=False,
                xshift=-10 if x else 14,
                yshift=14 if x else -10,
            )
    else:
        axes = {
            k + "axis": dict(
                title=k,
                showgrid=grid,
                gridcolor="#D3DAEB",
                backgroundcolor="#F8F9FD",
                showbackground=True,
                zerolinecolor="#75809A",
                range=rg,
            )
            for k, rg in zip("xyz", ranges)
        }
        fig.update_layout(
            scene=dict(
                **axes,
                aspectmode="data",
                camera=dict(eye=dict(x=1.58, y=-1.68, z=1.52)),
                dragmode="orbit",
            )
        )
    for index, (label, v, col) in enumerate(arrows):
        if norm(v) == 0:
            continue
        tip = f"{label} = {vec(v)}"
        trace(
            [O, v],
            mode="lines",
            line=dict(color=col, width=3.6 if n == 2 else 8),
            hovertemplate=tip + "<extra></extra>",
            name=label,
        )
        if n == 2:
            fig.add_annotation(
                x=v[0],
                y=v[1],
                ax=0,
                ay=0,
                axref="x",
                ayref="y",
                arrowhead=3,
                arrowsize=1.25,
                arrowwidth=3.5,
                arrowcolor=col,
                text="",
                showarrow=True,
            )
            offset = -20 if index == 1 else 20
            fig.add_annotation(
                x=v[0],
                y=v[1],
                xshift=offset
                if abs(v[0]) < norm(v) * 0.4
                else (16 if v[0] > 0 else -16),
                yshift=(16 if v[1] >= 0 else -16) if index != 1 else -7,
                text=f"<b>{label}</b>",
                font=dict(color=col, size=15),
                showarrow=False,
            )
        else:
            fig.add_trace(
                go.Cone(
                    x=[v[0]],
                    y=[v[1]],
                    z=[v[2]],
                    u=[v[0]],
                    v=[v[1]],
                    w=[v[2]],
                    colorscale=[[0, col], [1, col]],
                    showscale=False,
                    sizemode="absolute",
                    sizeref=min(0.13 * span, 0.45 * norm(v)),
                    anchor="tip",
                    hovertemplate=tip + "<extra></extra>",
                )
            )
            trace(
                [v * 1.11],
                mode="text",
                text=[label],
                textfont=dict(color=col, size=15),
                hoverinfo="skip",
            )
    trace(
        [O],
        mode="markers",
        marker=dict(color="#253253", size=7 if n == 2 else 4),
        hoverinfo="skip",
    )
    fig.update_layout(
        height=399,
        margin=dict(t=10, b=28 if n == 2 else 0, l=35 if n == 2 else 0, r=15),
        paper_bgcolor="white",
        plot_bgcolor="white",
        showlegend=False,
        font=dict(family="Arial, sans-serif", color="#465374"),
        template="none",
        dragmode="pan" if n == 2 else "orbit",
    )
    return fig, arrows
