from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import streamlit as st

from engine.rekap import bobot_netral
from engine.saw import hitung_saw
from ui.chart import bar_ranking
from ui.komponen import (
    ambil_bobot,
    data_alternatif,
    data_kriteria,
    mulai_halaman,
    tabel,
    tampil_grafik,
    unduh_csv,
)

mulai_halaman(
    "Perhitungan SAW",
    "Simple Additive Weighting — menjumlahkan skor terbobot setelah normalisasi min-max",
    "➕",
)

kriteria = data_kriteria()
df = data_alternatif()
nama_kolom = {k["kolom"]: k["nama"] for k in kriteria}

sumber = st.radio(
    "Sumber bobot",
    ["Bobot AHP", "Bobot netral (sama rata)"],
    horizontal=True,
    key="sumber_bobot_saw",
    help="Bobot netral dipakai untuk melihat hasil murni metode tanpa pengaruh preferensi.",
)
bobot = ambil_bobot() if sumber == "Bobot AHP" else bobot_netral(len(kriteria))

hasil, detail = hitung_saw(df, kriteria, bobot)
R = detail["normalisasi"]
V = R.mul(bobot, axis=1)

# ------------------------------------------------------------------ 1. normalisasi
st.markdown("### Langkah 1 — Matriks Ternormalisasi")
st.markdown(
    "Benefit: `r = x / max(x)`  |  Cost: `r = min(x) / x`  → semua nilai jadi 0–1, "
    "arah seragam: **makin besar makin baik**."
)
tabel_R = R.rename(columns=nama_kolom).round(4)
tabel_R.insert(0, "Supplier", df["nama_supplier"])
tabel(tabel_R, tinggi=560)

# ------------------------------------------------------------------ 2. terbobot
st.markdown("### Langkah 2 — Matriks Terbobot")
st.markdown("Setiap sel dikalikan bobot kriterianya: `v = w x r`.")
tabel_V = V.rename(columns=nama_kolom).round(4)
tabel_V.insert(0, "Supplier", df["nama_supplier"])
tabel(tabel_V, tinggi=460)

# ------------------------------------------------------------------ 3. skor
st.markdown("### Langkah 3 — Skor Akhir dan Peringkat")
st.markdown("Skor = jumlah seluruh kolom matriks terbobot: `S = Σ v`.")
peringkat = hasil.sort_values("ranking").copy()
tabel(
    peringkat.rename(columns={"nama_supplier": "Supplier", "skor": "Skor SAW", "ranking": "Peringkat"}).round(4),
    tinggi=580,
)

kiri, kanan = st.columns([3, 2])
with kiri:
    tampil_grafik(bar_ranking(hasil, "nama_supplier", "skor", "Skor SAW — 15 Supplier", batas=10))
with kanan:
    terbaik = peringkat.iloc[0]
    st.metric("Supplier Terbaik (SAW)", terbaik["nama_supplier"], f"skor {terbaik['skor']:.4f}")
    tabel(
        pd.DataFrame(
            {
                "Kriteria": [k["nama"] for k in kriteria],
                "Arah": [k["arah"] for k in kriteria],
                "Bobot": np.round(bobot, 4),
            }
        ),
        judul="Bobot yang dipakai",
        tinggi=260,
    )

st.divider()

with st.expander("📘 Kenapa SAW bisa menghasilkan urutan berbeda dari metode lain?"):
    st.markdown(
        """
SAW bersifat **compensatory aditif**: skor dijumlahkan. Artinya, keunggulan sangat besar
pada satu kriteria **bisa menutupi** kelemahan besar pada kriteria lain.

Contoh: supplier premium yang paling bagus di kualitas, ketepatan, kapasitas, dan
fleksibilitas tetap bisa menang di SAW walaupun harganya paling mahal — karena
keunggulannya di empat kriteria lain "membayar" harga mahalnya.

Metode berbasis **jarak** (TOPSIS) tidak bisa melakukan itu: jauh dari titik ideal pada
satu kriteria tetap dihitung sebagai jarak, tidak bisa ditutupi kriteria lain.
Inilah akar perbedaan hasil antar metode, dan inilah yang dibahas di menu
*Perbandingan Hasil*.
"""
    )

st.divider()
unduh_csv(
    peringkat.rename(columns={"nama_supplier": "supplier", "skor": "skor_saw", "ranking": "peringkat"}),
    "hasil_saw.csv",
    "⬇️ Unduh hasil SAW (CSV)",
    "unduh_saw",
)
