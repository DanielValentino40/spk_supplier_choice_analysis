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
from engine.topsis import hitung_topsis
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
    "Perhitungan TOPSIS",
    "Technique for Order Preference by Similarity to Ideal Solution — memilih yang paling dekat ke solusi ideal",
    "🎯",
)

kriteria = data_kriteria()
df = data_alternatif()
nama_kolom = {k["kolom"]: k["nama"] for k in kriteria}

sumber = st.radio(
    "Sumber bobot",
    ["Bobot netral (sama rata)", "Bobot AHP"],
    horizontal=True,
    key="sumber_bobot_topsis",
    help="Halaman ini default memakai bobot netral. Versi dengan bobot AHP ada di menu AHP-TOPSIS.",
)
bobot = ambil_bobot() if sumber == "Bobot AHP" else bobot_netral(len(kriteria))

hasil, detail = hitung_topsis(df, kriteria, bobot)

st.info(
    "Halaman TOPSIS memakai **bobot netral (1/6)** secara default, supaya terlihat hasil murni "
    "metode tanpa pengaruh preferensi pengambil keputusan. Versi yang memakai bobot AHP "
    "ada di menu **AHP-TOPSIS** — di sanalah pengaruh preferensi diukur."
)

# ------------------------------------------------------------------ 1. normalisasi
st.markdown("### Langkah 1 — Matriks Ternormalisasi (Vektor)")
st.markdown(
    "`r_ij = x_ij / √(Σ x_ij²)` — normalisasi **vektor**, berbeda dari min-max milik SAW. "
    "Pembagi tiap kriteria ditampilkan di bawah tabel."
)
tabel_R = detail["R"].rename(columns=nama_kolom).round(4)
tabel_R.insert(0, "Supplier", df["nama_supplier"])
tabel(tabel_R, tinggi=560)
tabel(
    pd.DataFrame(
        {
            "Kriteria": [k["nama"] for k in kriteria],
            "Pembagi √(Σx²)": np.round(detail["pembagi"], 4),
        }
    ),
    tinggi=260,
)

# ------------------------------------------------------------------ 2. terbobot
st.markdown("### Langkah 2 — Matriks Terbobot")
st.markdown("`v_ij = w_j × r_ij`")
tabel_V = detail["V"].rename(columns=nama_kolom).round(4)
tabel_V.insert(0, "Supplier", df["nama_supplier"])
tabel(tabel_V, tinggi=460)

# ------------------------------------------------------------------ 3. ideal
st.markdown("### Langkah 3 — Solusi Ideal Positif (A+) dan Negatif (A−)")
st.markdown(
    "A+ diambil dari nilai **terbaik** tiap kriteria (benefit: maksimum, cost: minimum). "
    "A− diambil dari nilai **terburuk**."
)
tabel(
    pd.DataFrame(
        {
            "Kriteria": [k["nama"] for k in kriteria],
            "Arah": [k["arah"] for k in kriteria],
            "A+ (ideal positif)": np.round(detail["ideal_pos"], 4),
            "A− (ideal negatif)": np.round(detail["ideal_neg"], 4),
        }
    ),
    tinggi=290,
)

# ------------------------------------------------------------------ 4. jarak
st.markdown("### Langkah 4 — Jarak ke A+ dan A−, lalu Nilai Preferensi")
st.markdown(
    "`D+ = √Σ(v − A+)²`   |   `D− = √Σ(v − A−)²`   |   **`C = D− / (D+ + D−)`**  → "
    "makin dekat 1, makin baik."
)
peringkat = hasil.sort_values("ranking").copy()
rincian = pd.DataFrame(
    {
        "Supplier": hasil["nama_supplier"],
        "D+ (jarak ke ideal)": np.round(detail["d_pos"], 4),
        "D− (jarak ke anti-ideal)": np.round(detail["d_neg"], 4),
        "Nilai Preferensi C": np.round(hasil["skor"], 4),
        "Peringkat": hasil["ranking"],
    }
).sort_values("Peringkat").reset_index(drop=True)
tabel(rincian, tinggi=580)

kiri, kanan = st.columns([3, 2])
with kiri:
    tampil_grafik(bar_ranking(hasil, "nama_supplier", "skor", "Nilai Preferensi TOPSIS — 10 Teratas", batas=10, warna="#7C3AED"))
with kanan:
    terbaik = peringkat.iloc[0]
    st.metric("Supplier Terbaik (TOPSIS)", terbaik["nama_supplier"], f"C = {terbaik['skor']:.4f}")
    sebaran = pd.DataFrame(
        {
            "Statistik C": ["Minimum", "Maksimum", "Rata-rata", "Selisih terbaik-kedua"],
            "Nilai": [
                round(float(hasil["skor"].min()), 4),
                round(float(hasil["skor"].max()), 4),
                round(float(hasil["skor"].mean()), 4),
                round(float(peringkat["skor"].iloc[0] - peringkat["skor"].iloc[1]), 4),
            ],
        }
    )
    tabel(sebaran, judul="Sebaran nilai preferensi", tinggi=200)
    st.caption(
        "Selisih kecil antara peringkat 1 dan 2 berarti keputusan ini sensitif — "
        "sedikit perubahan bobot bisa membalik urutan. Hal ini diuji di menu *Perbandingan Hasil*."
    )

st.divider()

with st.expander("📘 Kenapa TOPSIS sering berbeda dari SAW? (penjelasan mekanis)"):
    st.markdown(
        """
Bayangkan setiap supplier sebagai **titik di ruang 6 dimensi** (satu sumbu per kriteria).
A+ adalah titik paling ideal, A− titik paling buruk. TOPSIS mengukur **jarak lurus**
dari setiap supplier ke kedua titik itu.

Konsekuensinya berbeda dari SAW yang hanya menjumlahkan skor:

1. **Kelemahan tidak bisa ditutupi.** Supplier unggul di 5 kriteria tapi paling buruk di 1
   kriteria tetap menyimpan jarak besar ke A+.
2. **Supplier "penengah" bisa menang.** Yang menang adalah yang paling dekat ke ideal
   *sekaligus* paling jauh dari terburuk — bukan yang paling ekstrem di satu kriteria.
3. **Sensitif terhadap sebaran data.** Normalisasi vektor membagi dengan akar jumlah
   kuadrat. Kriteria dengan sebaran relatif lebar akan mendominasi jarak. Karena itu
   kualitas dataset sangat menentukan hasil TOPSIS.

Poin 3 inilah alasan analisis sensitivitas bobot penting dilakukan, bukan opsional.
"""
    )

st.divider()
unduh_csv(
    peringkat.rename(columns={"nama_supplier": "supplier", "skor": "nilai_preferensi_c", "ranking": "peringkat"}),
    "hasil_topsis.csv",
    "⬇️ Unduh hasil TOPSIS (CSV)",
    "unduh_topsis",
)
