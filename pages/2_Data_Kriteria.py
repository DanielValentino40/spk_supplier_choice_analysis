from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from ui.chart import bar_bobot
from ui.komponen import (
    ambil_ahp,
    data_kriteria,
    mulai_halaman,
    tabel,
    tabel_bobot,
    tampil_grafik,
    unduh_csv,
)

mulai_halaman(
    "Data Kriteria",
    "Enam kriteria penilaian supplier beserta satuan, arah, dan bobot hasil AHP",
    "📋",
)

kriteria = data_kriteria()
ahp = ambil_ahp()

tabel(tabel_bobot(kriteria, ahp["bobot"]).drop(columns=["Bobot"]), tinggi=280)

st.divider()

st.markdown("### Arah Kriteria: benefit vs cost")
st.markdown(
    """
Arah kriteria menentukan **cara normalisasi**. Ini kesalahan paling sering terjadi
di tugas SPK, jadi dipisahkan secara eksplisit:

| Arah | Arti | Contoh di studi kasus ini | Rumus normalisasi |
|---|---|---|---|
| **benefit** | makin **besar** makin baik | Kualitas, Ketepatan, Kapasitas, Fleksibilitas | `r = x / max(x)` |
| **cost** | makin **kecil** makin baik | Harga, Jarak | `r = min(x) / x` |

Pada metode **WP**, arah ini berubah menjadi **tanda pangkat**: kriteria cost
memakai pangkat negatif. Pada **TOPSIS**, arah ini menentukan mana yang masuk
solusi ideal positif dan mana yang masuk solusi ideal negatif.
"""
)

tampil_grafik(bar_bobot(kriteria, ahp["bobot"]))

st.divider()

st.markdown("### Keterangan Setiap Kriteria")
for k in kriteria:
    with st.expander(f"{k['kode']} — {k['nama']}  ({k['arah']}, {k['satuan']})"):
        st.write(k["deskripsi"])

st.divider()

kolom1, kolom2 = st.columns([1, 1])
with kolom1:
    st.markdown("**Uji Konsistensi AHP**")
    tabel(
        pd.DataFrame(
            [
                {"Ukuran": "λ maksimum", "Nilai": round(ahp["lambda_max"], 4)},
                {"Ukuran": "CI = (λmax - n) / (n - 1)", "Nilai": round(ahp["ci"], 4)},
                {"Ukuran": "RI (n = 6)", "Nilai": ahp["ri"]},
                {"Ukuran": "CR = CI / RI", "Nilai": round(ahp["cr"], 4)},
                {"Ukuran": "Ambang batas", "Nilai": 0.10},
            ]
        ),
        tinggi=210,
    )
with kolom2:
    if ahp["konsisten"]:
        st.success(
            f"**CR = {ahp['cr']:.4f}** → perbandingan berpasangan konsisten. "
            f"Bobot di halaman ini sah dipakai."
        )
    else:
        st.error(
            f"**CR = {ahp['cr']:.4f}** → belum konsisten. Bobot belum sah. "
            f"Perbaiki matriks di menu *Pembobotan AHP*."
        )
    st.caption(
        "Aturan Saaty: CR < 0,10 berarti penilaian pakar dianggap konsisten. "
        "Kalau CR ≥ 0,10, seluruh hasil metode di bawahnya tidak bisa dipertanggungjawabkan."
    )

st.divider()
unduh_csv(
    pd.DataFrame(kriteria),
    "data_kriteria.csv",
    "⬇️ Unduh data kriteria (CSV)",
    "unduh_kriteria",
)
