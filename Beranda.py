from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pandas as pd
import streamlit as st

from engine.perbandingan import spearman
from engine.rekap import hitung_semua, tabel_peringkat
from ui.chart import bar_bobot, grafik_perubahan_peringkat
from ui.komponen import (
    ambil_ahp,
    ambil_bobot,
    data_alternatif,
    data_kriteria,
    mulai_halaman,
    tabel,
    tabel_bobot,
    tampil_grafik,
)

mulai_halaman(
    "Sistem Pendukung Keputusan Pemilihan Supplier UMKM",
    "Studi kasus UMKM pengolahan bahan baku pangan — 15 supplier, 6 kriteria, 4 metode perhitungan",
    "📦",
)

kriteria = data_kriteria()
df = data_alternatif()
ahp = ambil_ahp()
bobot = ahp["bobot"]
hasil = hitung_semua(df, kriteria, bobot)
pivot = tabel_peringkat(hasil)

# ------------------------------------------------------------------ latar belakang
st.markdown("### Latar Belakang")
st.markdown(
    """
Seorang pemilik UMKM pengolahan bahan baku pangan mengandalkan **15 pemasok** bahan
mentah. Selama ini pemilihan supplier dilakukan berdasarkan kedekatan personal dan
kebiasaan, bukan data. Akibatnya sering muncul masalah: bahan datang terlambat,
kualitas tidak seragam, atau harga tiba-tiba naik tanpa pembanding.

Persoalannya bukan "tidak ada data" — data penilaian supplier sebenarnya ada, tetapi
**tidak ada cara mengolahnya menjadi keputusan yang bisa dipertanggungjawabkan**.
Enam kriteria yang dipakai saling bertentangan: supplier termurah biasanya paling jauh
dan paling kaku soal pembayaran, sedangkan supplier terbaik kualitasnya paling mahal.

Aplikasi ini menjawab pertanyaan tersebut dengan **empat metode SPK** yang dihitung
sekaligus, lalu **dibandingkan** untuk melihat seberapa jauh hasil tiap metode berbeda.
"""
)

st.markdown("### Ringkasan Sistem")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Alternatif (Supplier)", f"{len(df)}")
k2.metric("Kriteria Penilaian", f"{len(kriteria)}")
k3.metric("Consistency Ratio (AHP)", f"{ahp['cr']:.4f}", help="Harus < 0,10 agar bobot sah")
k4.metric(
    "Juara AHP-TOPSIS",
    pivot["AHP-TOPSIS"].idxmin(),
    help="Peringkat 1 menurut AHP-TOPSIS (lihat menu Kesimpulan untuk rekomendasi final)",
)

if ahp["konsisten"]:
    st.success(
        f"Bobot AHP **valid** — CR = {ahp['cr']:.4f} < 0,10. "
        f"Perbandingan berpasangan dinilai konsisten."
    )
else:
    st.warning(
        f"Bobot AHP **belum valid** — CR = {ahp['cr']:.4f} ≥ 0,10. "
        f"Perbaiki matriks di menu *Pembobotan AHP*."
    )

st.divider()

# ------------------------------------------------------------------ kriteria
kolom_kiri, kolom_kanan = st.columns([1, 1])
with kolom_kiri:
    st.markdown("### Kriteria & Bobot Prioritas")
    tabel(
        tabel_bobot(kriteria, bobot).drop(columns=["Bobot"]),
        tinggi=250,
    )
with kolom_kanan:
    tampil_grafik(bar_bobot(kriteria, bobot))

# ------------------------------------------------------------------ data mentah
st.markdown("### Cuplikan Data Alternatif")
kolom_tampil = ["id", "nama_supplier", "kota", "segmen"] + [k["kolom"] for k in kriteria]
tabel(df[kolom_tampil].head(6), tinggi=240)
st.caption(
    "Nilai mentah belum sebanding satuannya (Rupiah, km, ton/bulan, skor). "
    "Karena itu setiap metode melakukan normalisasi lebih dulu."
)

st.divider()

# ------------------------------------------------------------------ perbandingan
st.markdown("### Rekomendasi Sementara")
kiri, kanan = st.columns([3, 2])
with kiri:
    teratas = pivot.sort_values("AHP-TOPSIS").head(5)
    tampil = teratas.reset_index()
    tampil.insert(0, "Peringkat", range(1, len(tampil) + 1))
    tabel(tampil, judul="Lima supplier teratas menurut AHP-TOPSIS")
with kanan:
    st.markdown("**Tingkat kesamaan antar metode (Spearman)**")
    pasangan = []
    for a in pivot.columns:
        for b in pivot.columns:
            if a < b:
                pasangan.append({"Metode": f"{a} vs {b}", "Spearman": round(spearman(pivot[a], pivot[b]), 4)})
    tabel(pd.DataFrame(pasangan), tinggi=180)
    st.caption(
        "1,000 = urutan identik. Semakin jauh dari 1, semakin besar perbedaan hasil antar metode — "
        "itulah yang dibahas di menu *Perbandingan Hasil*."
    )

st.divider()

# ------------------------------------------------------------------ alur
st.markdown("### Alur Perhitungan di Aplikasi")
st.markdown(
    """
```
Data Kriteria + Data Alternatif  (15 supplier x 6 kriteria)
                |
                v
     [ AHP ]  matriks 6x6 -> bobot + uji CR (< 0,10)
                |
      +---------+---------+----------------+
      |         |         |                |
      v         v         v                v
     SAW       WP      TOPSIS         AHP-TOPSIS
   (bobot    (bobot    (bobot          (bobot
    AHP)      AHP)     netral)          AHP)
      |         |         |                |
      +---------+----+----+----------------+
                     |
                     v
        Perbandingan Hasil (Spearman, Top-3)
                     |
                     v
        Uji Sensitivitas Bobot +/- 20%
                     |
                     v
                Kesimpulan
```
"""
)

st.info(
    "**Catatan metodologis.** AHP dipakai hanya untuk membobot **kriteria**, bukan "
    "membandingkan 15 alternatif berpasangan. Perbandingan berpasangan antar alternatif "
    "akan menuntut 105 pasangan — tidak praktis dan bukan tujuan AHP di sini. "
    "Perbedaan TOPSIS dan AHP-TOPSIS murni terletak pada sumber bobotnya."
)

st.markdown(
    f'<p class="kaki">Mulai dari menu <b>Dashboard</b> di sidebar kiri, lalu ikuti urutan menu '
    f'sampai <b>Kesimpulan</b>. Total {len(df)} supplier x {len(kriteria)} kriteria = '
    f'{len(df) * len(kriteria)} sel data yang dihitung ulang setiap kali bobot berubah.</p>',
    unsafe_allow_html=True,
)
