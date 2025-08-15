from __future__ import annotations

from typing import Sequence

import numpy as np
import plotly.graph_objects as go


def plot_bases_grid(alice_bases: Sequence[str], bob_bases: Sequence[str]) -> go.Figure:
    n = len(alice_bases)
    z = np.zeros((1, n))
    colors = {"Z": 0, "X": 1}
    for i, (a, b) in enumerate(zip(alice_bases, bob_bases)):
        z[0, i] = 1 if a == b else 0.2

    fig = go.Figure(
        data=go.Heatmap(
            z=z,
            colorscale=[
                [0.0, "#FDE68A"],
                [0.2, "#FDE68A"],
                [0.21, "#86EFAC"],
                [1.0, "#86EFAC"],
            ],
            showscale=False,
        )
    )
    fig.update_layout(title="Basis match (green) vs mismatch (yellow)", height=140, margin=dict(l=20, r=20, t=40, b=10))
    return fig


def plot_measurement_compare(alice_bits: Sequence[int], bob_results: Sequence[int], same_basis_mask: Sequence[bool]) -> go.Figure:
    n = len(alice_bits)
    x = list(range(n))
    colors = ["#10B981" if same_basis_mask[i] and alice_bits[i] == bob_results[i] else "#EF4444" for i in range(n)]
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x, y=[int(b) for b in alice_bits], name="Alice", marker_color="#3B82F6", opacity=0.6))
    fig.add_trace(go.Bar(x=x, y=[int(b) for b in bob_results], name="Bob", marker_color=colors, opacity=0.7))
    fig.update_layout(barmode="group", title="Measurement comparison", height=260, margin=dict(l=20, r=20, t=40, b=30))
    return fig


def plot_qber_gauge(qber: float, threshold: float) -> go.Figure:
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=float(qber),
        number={'suffix': ''},
        delta={'reference': float(threshold), 'increasing': {'color': '#EF4444'}, 'decreasing': {'color': '#10B981'}},
        gauge={
            'axis': {'range': [0, max(0.2, float(threshold) * 1.8)]},
            'bar': {'color': '#0EA5E9'},
            'steps': [
                {'range': [0, float(threshold)], 'color': '#A7F3D0'},
                {'range': [float(threshold), max(0.2, float(threshold) * 1.8)], 'color': '#FCA5A5'}
            ],
            'threshold': {'line': {'color': '#EF4444', 'width': 4}, 'thickness': 0.75, 'value': float(threshold)}
        }
    ))
    fig.update_layout(title="QBER vs Threshold", height=280, margin=dict(l=20, r=20, t=40, b=10))
    return fig


def plot_key_length(key_len: int) -> go.Figure:
    fig = go.Figure(go.Indicator(mode="number", value=float(key_len)))
    fig.update_layout(title="Sifted key length", height=140, margin=dict(l=20, r=20, t=40, b=10))
    return fig


def plot_sifting_highlight(same_basis_mask: Sequence[bool]) -> go.Figure:
    x = list(range(len(same_basis_mask)))
    y = [1] * len(same_basis_mask)
    colors = ["#86EFAC" if keep else "#FDE68A" for keep in same_basis_mask]
    fig = go.Figure(go.Bar(x=x, y=y, marker_color=colors))
    fig.update_layout(
        title="Sifting: keep (green) vs discard (yellow)",
        height=160,
        margin=dict(l=20, r=20, t=40, b=10),
        xaxis_title="Index",
        yaxis=dict(visible=False),
    )
    return fig


