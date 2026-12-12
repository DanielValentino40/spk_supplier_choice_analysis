from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from ui.chart import radar_profil
from ui.komponen import (
    data_alternatif,
    data_kriteria,
    mulai_halaman,
    tabel,
    tampil_grafik,
    unduh_csv,
)

mulai_halaman(
    "Data Alternatif",
    "15 supplier beserta nilai mentah pada enam kriteria penilaian",
    "🏭",
)

kriteria = data_kriteria()
df = data_alternatif()
kolom = [k["kolom"] for k in kriteria]

st.markdown("### Tabel Data Alternatif")
tabel(df, tinggi=580)

st.caption(
    f"Total {len(df)} supplier x {len(kolom)} kriteria = **{len(df) * len(kolom)} sel data**. "
    f"Semua nilai adalah data mentah (belum dinormalisasi)."
)

st.divider()

st.markdown("### Statistik Deskriptif")
ringkas = pd.DataFrame(
    {
        "Kriteria": [k["nama"] for k in kriteria],
        "Arah": [k["arah"] for k in kriteria],
        "Satuan": [k["satuan"] for k in kriteria],
        "Minimum": [df[c].min() for c in kolom],
        "Maksimum": [df[c].max() for c in kolom],
        "Rata-rata": [round(df[c].mean(), 2) for c in kolom],
        "Rentang": [df[c].max() - df[c].min() for c in kolom],
    }
)
tabel(ringkas, tinggi=260)

st.info(
    "Perhatikan kolom **Rentang**. Kriteria dengan rentang relatif besar (misalnya Harga "
    "dalam Rupiah) akan mendominasi perhitungan kalau tidak dinormalisasi lebih dulu. "
    "Inilah alasan normalisasi wajib dilakukan sebelum pembobotan."
)

st.divider()

st.markdown("### Profil Perbandingan Supplier")
pilihan = st.multiselect(
    "Pilih supplier yang ingin dibandingkan (2–4 supplier)",
    options=df["nama_supplier"].tolist(),
    default=df["nama_supplier"].tolist()[:3],
    max_selections=4,
    key="radar_supplier",
)

if len(pilihan) >= 2:
    tampil_grafik(
        radar_profil(
            df[["nama_supplier"] + kolom],
            "nama_supplier",
            pilihan,
            "Profil Nilai Mentah (sebelum normalisasi)",
        )
    )
    st.caption(
        "Radar ini memakai nilai mentah, jadi skalanya tidak sebanding antar sumbu — "
        "tujuannya hanya melihat pola, bukan membandingkan besaran. "
        "Perbandingan yang adil ada di halaman tiap metode (setelah normalisasi)."
    )
else:
    st.warning("Pilih minimal 2 supplier.")

st.divider()

kiri, kanan = st.columns([1, 1])
with kiri:
    st.markdown("**Sebaran segmen**")
    segmen = df["segmen"].value_counts().rename_axis("Segmen").reset_index(name="Jumlah")
    tabel(segmen, tinggi=200)
with kanan:
    st.markdown("**Sebaran kota asal**")
    kota = df["kota"].value_counts().rename_axis("Kota").reset_index(name="Jumlah")
    tabel(kota, tinggi=200)

st.divider()
unduh_csv(df, "dataset_supplier.csv", "⬇️ Unduh dataset (CSV)", "unduh_alternatif")
st.caption(
    "Dataset ini adalah luaran wajib proyek. Tombol di atas menggantikan file Excel — "
    "data bisa diunduh langsung dari aplikasi."
)
