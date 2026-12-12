from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import streamlit as st

from engine.perbandingan import spearman
from engine.rekap import bobot_netral
from engine.topsis import hitung_topsis
from ui.chart import bar_ranking, grafik_perubahan_peringkat
from ui.komponen import (
    ambil_ahp,
    ambil_bobot,
    data_alternatif,
    data_kriteria,
    mulai_halaman,
    tabel,
    tampil_grafik,
    unduh_csv,
)

mulai_halaman(
    "Perhitungan AHP-TOPSIS",
    "TOPSIS dengan bobot hasil AHP — mengukur seberapa besar preferensi pengambil keputusan mengubah hasil",
    "🧩",
)

kriteria = data_kriteria()
df = data_alternatif()
nama_kolom = {k["kolom"]: k["nama"] for k in kriteria}

ahp = ambil_ahp()
bobot_ahp_vektor = ambil_bobot()
bobot_nol = bobot_netral(len(kriteria))

hasil, detail = hitung_topsis(df, kriteria, bobot_ahp_vektor)
hasil_netral, _ = hitung_topsis(df, kriteria, bobot_nol)

st.markdown("### Apa bedanya dengan halaman TOPSIS?")
st.markdown(
    """
Rumusnya **identik**. Yang berbeda hanya **sumber bobot**:

| Halaman | Bobot yang dipakai | Arti |
|---|---|---|
| TOPSIS | netral, 1/6 tiap kriteria | metode murni, tanpa preferensi |
| **AHP-TOPSIS** | hasil AHP | metode + preferensi pengambil keputusan |

Karena itu halaman ini bukan duplikat: ia mengukur **pengaruh preferensi**. Kalau urutan
hanya berubah sedikit, berarti keputusan stabil terhadap preferensi. Kalau berubah banyak,
berarti bobot AHP adalah penentu utama — dan itu harus disadari pemilik UMKM.
"""
)

banding = pd.DataFrame(
    {
        "Kriteria": [k["nama"] for k in kriteria],
        "Bobot netral": np.round(bobot_nol, 4),
        "Bobot AHP": np.round(bobot_ahp_vektor, 4),
        "Selisih": np.round(bobot_ahp_vektor - bobot_nol, 4),
    }
)
tabel(banding, judul="Perbandingan bobot", tinggi=290)

st.divider()

# ------------------------------------------------------------------ langkah
st.markdown("### Langkah Perhitungan (bobot AHP)")
st.markdown(
    f"Dengan bobot AHP, matriks terbobot berubah. Nilai λ AHP yang aktif: "
    f"CR = **{ahp['cr']:.4f}** ({'valid' if ahp['konsisten'] else 'TIDAK VALID'})."
)

with st.expander("Lihat matriks normalisasi vektor (R)", expanded=False):
    tabel_R = detail["R"].rename(columns=nama_kolom).round(4)
    tabel_R.insert(0, "Supplier", df["nama_supplier"])
    tabel(tabel_R, tinggi=560)

with st.expander("Lihat matriks terbobot (V)", expanded=False):
    tabel_V = detail["V"].rename(columns=nama_kolom).round(4)
    tabel_V.insert(0, "Supplier", df["nama_supplier"])
    tabel(tabel_V, tinggi=460)

st.markdown("#### Solusi ideal, jarak, dan nilai preferensi")
tabel(
    pd.DataFrame(
        {
            "Kriteria": [k["nama"] for k in kriteria],
            "Arah": [k["arah"] for k in kriteria],
            "A+": np.round(detail["ideal_pos"], 4),
            "A−": np.round(detail["ideal_neg"], 4),
        }
    ),
    tinggi=290,
)

rincian = pd.DataFrame(
    {
        "Supplier": hasil["nama_supplier"],
        "D+": np.round(detail["d_pos"], 4),
        "D−": np.round(detail["d_neg"], 4),
        "Nilai Preferensi C": np.round(hasil["skor"], 4),
        "Peringkat AHP-TOPSIS": hasil["ranking"],
    }
).sort_values("Peringkat AHP-TOPSIS").reset_index(drop=True)
tabel(rincian, tinggi=580)

tampil_grafik(bar_ranking(hasil, "nama_supplier", "skor", "Nilai Preferensi AHP-TOPSIS — 10 Teratas", batas=10, warna="#B45309"))

st.divider()

# ------------------------------------------------------------------ pengaruh preferensi
st.markdown("### Pengaruh Preferensi: TOPSIS Netral vs AHP-TOPSIS")
gabung = pd.DataFrame(
    {
        "Supplier": hasil["nama_supplier"],
        "Peringkat TOPSIS (netral)": hasil_netral["ranking"],
        "C (netral)": np.round(hasil_netral["skor"], 4),
        "Peringkat AHP-TOPSIS": hasil["ranking"],
        "C (AHP)": np.round(hasil["skor"], 4),
    }
)
gabung["Perubahan"] = gabung["Peringkat TOPSIS (netral)"] - gabung["Peringkat AHP-TOPSIS"]
gabung = gabung.sort_values("Peringkat AHP-TOPSIS").reset_index(drop=True)
tabel(gabung, tinggi=580)

rho = spearman(hasil_netral["ranking"], hasil["ranking"])
berubah = int((gabung["Perubahan"] != 0).sum())
terbesar = gabung.reindex(gabung["Perubahan"].abs().sort_values(ascending=False).index).iloc[0]

k1, k2, k3 = st.columns(3)
k1.metric("Spearman (netral vs AHP)", f"{rho:.4f}")
k2.metric("Supplier yang peringkatnya berubah", f"{berubah} dari {len(df)}")
k3.metric(
    "Peringkat 1 berubah?",
    "Ya"
    if hasil.loc[hasil["ranking"].idxmin(), "nama_supplier"]
    != hasil_netral.loc[hasil_netral["ranking"].idxmin(), "nama_supplier"]
    else "Tidak",
)

st.markdown(
    f"""
**Interpretasi angka di atas**

- Korelasi peringkat **{rho:.4f}** berarti kedua versi {'sangat mirip' if rho > 0.9 else 'cukup mirip' if rho > 0.7 else 'cukup berbeda' if rho > 0.4 else 'sangat berbeda'}.
- **{berubah} dari {len(df)} supplier** berpindah peringkat ketika bobot diubah dari netral ke AHP.
- Pergeseran terbesar dialami **{terbesar['Supplier']}** ({int(terbesar['Perubahan']):+d} peringkat).
- Artinya: preferensi pemilik UMKM {'tidak banyak' if rho > 0.9 else 'cukup banyak' if rho > 0.7 else 'sangat'} mengubah keputusan.
"""
)

pivot_kecil = gabung.set_index("Supplier")[
    ["Peringkat TOPSIS (netral)", "Peringkat AHP-TOPSIS"]
].rename(columns={"Peringkat TOPSIS (netral)": "TOPSIS", "Peringkat AHP-TOPSIS": "AHP-TOPSIS"})
tampil_grafik(grafik_perubahan_peringkat(pivot_kecil, maksimal=8))

st.divider()
unduh_csv(
    gabung,
    "hasil_ahp_topsis.csv",
    "⬇️ Unduh hasil AHP-TOPSIS (CSV)",
    "unduh_ahp_topsis",
)
