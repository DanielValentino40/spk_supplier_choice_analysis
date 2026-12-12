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
from engine.wp import hitung_wp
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
    "Perhitungan WP",
    "Weighted Product — mengalikan nilai dengan pangkat bobot, kriteria cost memakai pangkat negatif",
    "✖️",
)

kriteria = data_kriteria()
df = data_alternatif()
nama_kolom = {k["kolom"]: k["nama"] for k in kriteria}

sumber = st.radio(
    "Sumber bobot",
    ["Bobot AHP", "Bobot netral (sama rata)"],
    horizontal=True,
    key="sumber_bobot_wp",
)
bobot = ambil_bobot() if sumber == "Bobot AHP" else bobot_netral(len(kriteria))

hasil, detail = hitung_wp(df, kriteria, bobot)

# ------------------------------------------------------------------ 1. perbaikan bobot
st.markdown("### Langkah 1 — Perbaikan Bobot dan Penentuan Tanda Pangkat")
st.markdown(
    "Bobot dinormalisasi (`w / Σw`), lalu **kriteria cost diberi pangkat negatif**. "
    "Tanpa tanda negatif ini, hasil WP akan salah total — ini kesalahan paling sering "
    "terjadi pada tugas SPK."
)
tabel(
    pd.DataFrame(
        {
            "Kriteria": [k["nama"] for k in kriteria],
            "Arah": [k["arah"] for k in kriteria],
            "Bobot asli": np.round(bobot, 4),
            "Bobot perbaikan": np.round(detail["bobot_ternormalisasi"], 4),
            "Pangkat dipakai": np.round(detail["eksponen"], 4),
        }
    ),
    tinggi=290,
)

# ------------------------------------------------------------------ 2. vektor S
st.markdown("### Langkah 2 — Vektor S")
st.markdown("`S_i = ∏ ( x_ij ^ pangkat_j )` — semua kriteria dikalikan, bukan dijumlahkan.")
tabel(
    hasil.assign(nilai_s=np.round(hasil["nilai_s"], 6))
    .rename(columns={"nama_supplier": "Supplier", "nilai_s": "Vektor S"})[["Supplier", "Vektor S"]]
    .sort_values("Vektor S", ascending=False),
    tinggi=580,
)

# ------------------------------------------------------------------ 3. vektor V
st.markdown("### Langkah 3 — Vektor V (Normalisasi Akhir) dan Peringkat")
st.markdown("`V_i = S_i / Σ S_i` — hasilnya 0–1 sehingga bisa dibandingkan antar supplier.")
peringkat = hasil.sort_values("ranking").copy()
tabel(
    peringkat.assign(
        nilai_s=np.round(peringkat["nilai_s"], 6),
        nilai_v=np.round(peringkat["nilai_v"], 6),
    ).rename(
        columns={
            "nama_supplier": "Supplier",
            "nilai_s": "Vektor S",
            "nilai_v": "Vektor V",
            "ranking": "Peringkat",
        }
    ),
    tinggi=580,
)

kiri, kanan = st.columns([3, 2])
with kiri:
    tampil_grafik(bar_ranking(hasil, "nama_supplier", "nilai_v", "Nilai Vektor V (WP) — 10 Teratas", batas=10, warna="#1D4ED8"))
with kanan:
    terbaik = peringkat.iloc[0]
    st.metric("Supplier Terbaik (WP)", terbaik["nama_supplier"], f"V = {terbaik['nilai_v']:.4f}")
    st.markdown(
        """
**Catatan penting**

WP memakai **perkalian**, bukan penjumlahan. Akibatnya:

- Nilai yang sangat kecil pada satu kriteria akan **menekan** hasil secara eksponensial.
- Supplier yang "tanggung" di banyak kriteria bisa jatuh jauh.
- Supplier yang unggul merata akan melesat.

Karena sifat ini, WP sering menghasilkan urutan yang lebih tegas (jarak skor antar
supplier lebih lebar) dibanding SAW.
"""
    )

st.divider()

with st.expander("📘 Uji cepat: apa yang terjadi kalau pangkat negatif dilupakan?"):
    uji = np.prod(
        df[[k["kolom"] for k in kriteria]].astype(float).to_numpy()
        ** detail["bobot_ternormalisasi"],
        axis=1,
    )
    salah = pd.DataFrame(
        {
            "Supplier": df["nama_supplier"],
            "Peringkat benar (cost = pangkat negatif)": hasil["ranking"].to_numpy(),
            "Peringkat salah (semua pangkat positif)": pd.Series(uji)
            .rank(ascending=False, method="min")
            .astype(int)
            .to_numpy(),
        }
    ).sort_values("Peringkat benar (cost = pangkat negatif)")
    tabel(salah, tinggi=560)
    st.caption(
        "Kalau kedua kolom berbeda, itu bukti bahwa tanda pangkat untuk kriteria cost "
        "memang mengubah hasil. Perhatikan bahwa supplier termurah justru turun peringkat "
        "pada versi yang salah."
    )

st.divider()
unduh_csv(
    peringkat.rename(
        columns={"nama_supplier": "supplier", "nilai_s": "vektor_s", "nilai_v": "vektor_v", "ranking": "peringkat"}
    ),
    "hasil_wp.csv",
    "⬇️ Unduh hasil WP (CSV)",
    "unduh_wp",
)
