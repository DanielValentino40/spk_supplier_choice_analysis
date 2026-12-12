from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from engine.perbandingan import spearman
from engine.rekap import URUTAN_METODE, hitung_semua, tabel_peringkat
from ui.chart import bar_bobot, bar_ranking, grafik_perubahan_peringkat
from ui.komponen import (
    ambil_ahp,
    ambil_bobot,
    data_alternatif,
    data_kriteria,
    mulai_halaman,
    tabel,
    tampil_grafik,
)

mulai_halaman(
    "Dashboard",
    "Ringkasan kondisi data, bobot prioritas, dan hasil keempat metode dalam satu tampilan",
    "📊",
)

kriteria = data_kriteria()
df = data_alternatif()
ahp = ambil_ahp()
bobot = ahp["bobot"]
hasil = hitung_semua(df, kriteria, bobot)
pivot = tabel_peringkat(hasil)

# ------------------------------------------------------------------- KPI
terbaik_ahp_topsis = pivot["AHP-TOPSIS"].idxmin()
terbaik_saw = pivot["SAW"].idxmin()
sepakat = terbaik_ahp_topsis == terbaik_saw

c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Supplier", len(df))
c2.metric("Total Kriteria", len(kriteria))
c3.metric("CR AHP", f"{ahp['cr']:.4f}", delta="valid" if ahp["konsisten"] else "tidak valid",
          delta_color="normal" if ahp["konsisten"] else "inverse")
c4.metric("Supplier Terbaik (AHP-TOPSIS)", terbaik_ahp_topsis)

if sepakat:
    st.success(
        f"SAW dan AHP-TOPSIS menunjuk supplier terbaik yang **sama** ({terbaik_saw}). "
        f"Tingkat kesamaan urutan keduanya: Spearman = "
        f"{spearman(pivot['SAW'], pivot['AHP-TOPSIS']):.4f}."
    )
else:
    st.warning(
        f"Terjadi **perbedaan kesimpulan**: SAW memilih **{terbaik_saw}**, "
        f"AHP-TOPSIS memilih **{terbaik_ahp_topsis}**. "
        f"Spearman = {spearman(pivot['SAW'], pivot['AHP-TOPSIS']):.4f}. "
        f"Perbedaan ini dibahas di menu *Perbandingan Hasil*."
    )

st.divider()

# ------------------------------------------------------------------- grafik
kiri, kanan = st.columns([1, 1])
with kiri:
    tampil_grafik(bar_bobot(kriteria, bobot))
with kanan:
    tabel_skor = hasil["AHP-TOPSIS"].sort_values("ranking")
    tampil_grafik(
        bar_ranking(
            tabel_skor,
            "nama_supplier",
            "skor",
            "Nilai Preferensi AHP-TOPSIS (10 teratas)",
            batas=10,
        )
    )

st.divider()

# ------------------------------------------------------------------- peringkat
st.markdown("### Peringkat Gabungan Keempat Metode")
gabung = pivot.reset_index().sort_values("AHP-TOPSIS")
tabel(gabung, tinggi=560)

st.markdown("### Pergerakan Peringkat")
tampil_grafik(grafik_perubahan_peringkat(pivot, maksimal=8))
st.caption(
    "Garis yang menyilang tajam menandakan supplier yang posisinya sensitif terhadap pilihan metode — "
    "artinya rekomendasinya tidak boleh diambil hanya dari satu metode."
)

st.divider()

# ------------------------------------------------------------------- bawah
kiri, kanan = st.columns([1, 1])
with kiri:
    st.markdown("**Sebaran segmen supplier**")
    segmen = (
        df["segmen"].value_counts().rename_axis("Segmen").reset_index(name="Jumlah")
    )
    tabel(segmen, tinggi=180)
with kanan:
    st.markdown("**Konsistensi antar metode**")
    baris = []
    for m in URUTAN_METODE:
        baris.append(
            {
                "Metode": m,
                "Peringkat 1": pivot[m].idxmin(),
                "Spearman vs SAW": round(spearman(pivot[m], pivot["SAW"]), 4),
            }
        )
    tabel(pd.DataFrame(baris), tinggi=180)

st.info(
    "Dashboard ini membaca bobot AHP yang sedang aktif. Kalau bobot diubah di menu "
    "*Pembobotan AHP*, semua angka di halaman ini ikut berubah."
)
