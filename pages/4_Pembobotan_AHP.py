from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import streamlit as st

from engine.ahp import bobot_ahp, matriks_simetris
from ui.chart import bar_bobot
from ui.komponen import (
    data_ahp,
    data_kriteria,
    mulai_halaman,
    tabel,
    tampil_grafik,
    unduh_csv,
)

mulai_halaman(
    "Pembobotan AHP",
    "Menentukan bobot prioritas enam kriteria dengan perbandingan berpasangan + uji konsistensi",
    "⚖️",
)

kriteria = data_kriteria()
label = [k["nama"] for k in kriteria]
matriks_awal = np.array(data_ahp()["matriks"], dtype=float)

matriks_aktif = st.session_state.get("ahp_matriks")
if matriks_aktif is None:
    matriks_aktif = matriks_awal
matriks_aktif = np.array(matriks_aktif, dtype=float)

st.markdown("### Matriks Perbandingan Berpasangan")
st.markdown(
    """
Isi **segitiga atas** saja (sel yang boleh diedit). Sel di bawah diagonal akan otomatis
menjadi kebalikannya (`1/nilai`). Skala Saaty: **1** = sama penting, **3** = sedikit lebih
penting, **5** = cukup lebih penting, **7** = jauh lebih penting, **9** = mutlak lebih penting.
Nilai 2, 4, 6, 8 berarti di antaranya.
"""
)

kerangka = pd.DataFrame(
    np.round(matriks_aktif, 4), index=label, columns=label
).reset_index().rename(columns={"index": "Kriteria"})

edit = st.data_editor(
    kerangka,
    key="editor_ahp",
    hide_index=True,
    num_rows="fixed",
    column_config={"Kriteria": st.column_config.TextColumn(disabled=True)},
)

matriks_baru = matriks_simetris(edit[label].to_numpy(dtype=float))
st.session_state["ahp_matriks"] = matriks_baru.tolist()

kolom_reset, kolom_info = st.columns([1, 3])
with kolom_reset:
    if st.button("↩️ Kembalikan ke matriks awal", key="reset_ahp"):
        st.session_state.pop("editor_ahp", None)
        st.session_state.pop("ahp_matriks", None)
        st.rerun()
with kolom_info:
    if np.allclose(matriks_baru, matriks_awal):
        st.caption("Matriks yang dipakai: **matriks default dari berkas data**.")
    else:
        st.caption(
            "Matriks yang dipakai: **versi hasil edit sesi ini**. "
            "Bobot ini juga dipakai di halaman lain selama sesi berjalan."
        )

st.divider()

# ------------------------------------------------------------------ perhitungan
ahp = bobot_ahp(matriks_baru)
bobot = ahp["bobot"]

st.markdown("### Hasil Perhitungan Bobot")
m1, m2, m3, m4 = st.columns(4)
m1.metric("λ maksimum", f"{ahp['lambda_max']:.4f}")
m2.metric("CI", f"{ahp['ci']:.4f}")
m3.metric("RI (n=6)", f"{ahp['ri']:.2f}")
m4.metric("CR", f"{ahp['cr']:.4f}", delta="valid" if ahp["konsisten"] else "tidak valid",
          delta_color="normal" if ahp["konsisten"] else "inverse")

if ahp["konsisten"]:
    st.success(
        f"CR = {ahp['cr']:.4f} < 0,10 → **konsisten**. Bobot sah dipakai sebagai input "
        f"SAW, WP, dan AHP-TOPSIS."
    )
else:
    st.error(
        f"CR = {ahp['cr']:.4f} ≥ 0,10 → **tidak konsisten**. Perbaiki nilai perbandingan "
        f"sampai CR turun di bawah 0,10. Selama belum, seluruh hasil metode tidak valid."
    )

tabel(
    pd.DataFrame(
        {
            "Kriteria": label,
            "Arah": [k["arah"] for k in kriteria],
            "Akar Geometrik": np.round(ahp["akar_geometrik"], 4),
            "Bobot (eigenvector)": np.round(bobot, 4),
            "Bobot (%)": np.round(bobot * 100, 2),
            "A x w": np.round(ahp["aw"], 4),
            "λ per baris (Aw/w)": np.round(ahp["aw"] / bobot, 4),
        }
    ),
    judul="Perhitungan bobot dengan rata-rata geometrik baris",
    tinggi=260,
)

tampil_grafik(bar_bobot(kriteria, bobot))

st.divider()

# ------------------------------------------------------------------ penjelasan
with st.expander("📘 Bagaimana angka ini diperoleh? (langkah per langkah)"):
    st.markdown(
        f"""
**1. Akar geometrik tiap baris.**
Untuk setiap baris matriks, semua nilai dikalikan lalu diakarkan pangkat n (di sini n = 6).
Contoh baris pertama: `(1 x 1 x 2 x 2 x 3 x 3)^(1/6) = {ahp['akar_geometrik'][0]:.4f}`

**2. Normalisasi.**
Setiap akar geometrik dibagi jumlah seluruhnya, sehingga total bobot = 1,000.
Baris pertama: `{ahp['akar_geometrik'][0]:.4f} / {ahp['akar_geometrik'].sum():.4f} = {bobot[0]:.4f}`

**3. λ maksimum.**
Kalikan matriks A dengan vektor bobot (A x w), lalu bagi tiap hasil dengan bobotnya
(lihat kolom terakhir tabel di atas). λ maksimum adalah **rata-rata** nilai tersebut.

**4. Consistency Index.**
`CI = (λmax - n) / (n - 1) = ({ahp['lambda_max']:.4f} - 6) / 5 = {ahp['ci']:.4f}`

**5. Consistency Ratio.**
`CR = CI / RI`, dengan RI untuk n = 6 adalah 1,24.
`CR = {ahp['ci']:.4f} / 1,24 = {ahp['cr']:.4f}`

**6. Kesimpulan.** CR {"di bawah" if ahp["konsisten"] else "di atas"} 0,10 berarti penilaian
{"dinilai konsisten" if ahp["konsisten"] else "dinilai belum konsisten"}.
"""
    )

st.divider()
unduh_csv(
    pd.DataFrame({"Kriteria": label, "Bobot": np.round(bobot, 6)}),
    "bobot_ahp.csv",
    "⬇️ Unduh bobot AHP (CSV)",
    "unduh_bobot",
)
