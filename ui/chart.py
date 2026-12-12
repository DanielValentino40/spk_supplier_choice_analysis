"""Grafik Plotly yang dipakai berulang."""
from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

HIJAU = "#0F766E"
BIRU = "#1D4ED8"
ABU = "#94A3B8"


def bar_ranking(
    df: pd.DataFrame,
    kolom_nama: str,
    kolom_nilai: str,
    judul: str,
    desimal: int = 4,
    warna: str = HIJAU,
    batas: int | None = None,
):
    data = df.sort_values(kolom_nilai, ascending=True)
    if batas:
        data = data.tail(batas)
    fig = px.bar(
        data,
        x=kolom_nilai,
        y=kolom_nama,
        orientation="h",
        text=kolom_nilai,
        color_discrete_sequence=[warna],
    )
    fig.update_traces(
        texttemplate=f"%{{text:.{desimal}f}}",
        textposition="outside",
        cliponaxis=False,
    )
    fig.update_layout(
        title=judul,
        height=max(320, 34 * len(data) + 90),
        xaxis_title=kolom_nilai,
        yaxis_title="",
        margin=dict(l=10, r=30, t=50, b=10),
        showlegend=False,
    )
    fig.update_xaxes(rangemode="tozero")
    return fig


def bar_bobot(kriteria: list[dict], bobot, judul: str = "Bobot Prioritas Kriteria (AHP)"):
    data = pd.DataFrame(
        {
            "Kriteria": [k["nama"] for k in kriteria],
            "Bobot (%)": [float(b) * 100 for b in bobot],
            "Arah": [k["arah"] for k in kriteria],
        }
    )
    fig = px.bar(
        data,
        x="Kriteria",
        y="Bobot (%)",
        text="Bobot (%)",
        color="Arah",
        color_discrete_map={"benefit": HIJAU, "cost": "#F97316"},
    )
    fig.update_traces(texttemplate="%{text:.2f}%", textposition="outside")
    fig.update_layout(
        title=judul,
        height=400,
        margin=dict(l=10, r=10, t=50, b=10),
        yaxis_title="Bobot (%)",
        xaxis_title="",
        legend_title="Arah kriteria",
    )
    return fig


def grafik_perubahan_peringkat(pivot: pd.DataFrame, maksimal: int = 8):
    """Bump chart: bagaimana peringkat supplier bergerak antar metode."""
    kolom = pivot.columns.tolist()
    teratas = pivot.min(axis=1).nsmallest(maksimal).index
    data = pivot.loc[teratas].reset_index()
    panjang = data.melt(
        id_vars=data.columns[0], var_name="Metode", value_name="Peringkat"
    )
    nama_id = data.columns[0]

    fig = px.line(
        panjang,
        x="Metode",
        y="Peringkat",
        color=nama_id,
        markers=True,
        title=f"Perubahan Peringkat {len(teratas)} Supplier Teratas antar Metode",
    )
    fig.update_traces(line=dict(width=2.5), marker=dict(size=9))
    fig.update_yaxes(autorange="reversed", dtick=1, title="Peringkat (1 = terbaik)")
    fig.update_layout(
        height=460,
        margin=dict(l=10, r=10, t=55, b=10),
        xaxis_title="",
        legend_title="Supplier",
        legend=dict(orientation="v", x=1.02, y=1),
    )
    return fig


def radar_profil(df: pd.DataFrame, nama_kolom: str, nama_supplier: list[str], judul: str):
    """Radar perbandingan nilai mentah antar supplier (belum dinormalisasi)."""
    kolom = [c for c in df.columns if c != nama_kolom]
    fig = go.Figure()
    for nama in nama_supplier:
        baris = df[df[nama_kolom] == nama].iloc[0]
        fig.add_trace(
            go.Scatterpolar(
                r=[float(baris[c]) for c in kolom],
                theta=kolom,
                fill="toself",
                name=nama,
                opacity=0.45,
            )
        )
    fig.update_layout(
        title=judul,
        height=460,
        polar=dict(radialaxis=dict(visible=True)),
        margin=dict(l=40, r=40, t=60, b=40),
    )
    return fig
