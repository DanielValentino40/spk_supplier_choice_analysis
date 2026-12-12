from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd
import streamlit as st

from engine.perbandingan import (
    matriks_spearman,
    pasangan_paling_berbeda,
    ringkasan_kesepakatan,
    spearman,
    supplier_paling_tidak_stabil,
)
from engine.rekap import URUTAN_METODE, hitung_semua, tabel_peringkat
from engine.sensitivitas import jalankan_sensitivitas
from ui.chart import grafik_perubahan_peringkat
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
    "Perbandingan Hasil",
    "Apakah keempat metode sepakat? Di mana mereka berbeda, dan metode mana yang paling stabil?",
    "🔀",
)

kriteria = data_kriteria()
df = data_alternatif()
bobot = ambil_bobot()

hasil = hitung_semua(df, kriteria, bobot)
pivot = tabel_peringkat(hasil)


@st.cache_data(show_spinner="Menjalankan simulasi sensitivitas...")
def hitung_sensitivitas(data: pd.DataFrame, kr: list, w, n_iter: int, noise: float) -> dict:
    return jalankan_sensitivitas(data, kr, w, n_iter=n_iter, noise=noise, seed=42)


# ------------------------------------------------------------------ 1. tabel
st.markdown("### 1. Tabel Peringkat Gabungan")
gabung = pivot.reset_index().sort_values("AHP-TOPSIS").reset_index(drop=True)
tabel(gabung, tinggi=580)
st.caption(
    "Peringkat 1 = terbaik. Kolom bobot: SAW/WP/AHP-TOPSIS memakai bobot AHP, "
    "TOPSIS memakai bobot netral (1/6)."
)

st.divider()

# ------------------------------------------------------------------ 2. spearman
st.markdown("### 2. Korelasi Peringkat Spearman")
kiri, kanan = st.columns([2, 3])
with kiri:
    tabel(matriks_spearman(pivot).round(4).reset_index().rename(columns={"index": "Metode"}), tinggi=220)
with kanan:
    pasangan = pd.DataFrame(pasangan_paling_berbeda(pivot)).round(4)
    tabel(pasangan, judul="Pasangan metode dari paling mirip ke paling berbeda", tinggi=220)

rho_min = pasangan.iloc[-1]
rho_maks = pasangan.iloc[0]
st.markdown(
    f"""
**Cara membaca.** Spearman mengukur kemiripan **urutan**, bukan nilai skor
(skala tiap metode berbeda, jadi membandingkan skor mentah tidak adil).

- Paling mirip: **{rho_maks['Metode A']} vs {rho_maks['Metode B']}** (ρ = {rho_maks['Spearman']:.4f})
- Paling berbeda: **{rho_min['Metode A']} vs {rho_min['Metode B']}** (ρ = {rho_min['Spearman']:.4f})
"""
)

st.divider()

# ------------------------------------------------------------------ 3. top-k
st.markdown("### 3. Kesamaan Susunan Puncak (Top-3)")
tabel(ringkasan_kesepakatan(pivot, acuan="AHP-TOPSIS", k=3), tinggi=190)
st.caption(
    "Top-3 inilah yang biasanya langsung dipakai pemilik UMKM (misalnya memilih 2 supplier "
    "utama). Karena itu kesamaan di puncak lebih penting daripada kesamaan di peringkat bawah."
)

tampil_grafik(grafik_perubahan_peringkat(pivot, maksimal=8))

st.divider()

# ------------------------------------------------------------------ 4. tidak stabil
st.markdown("### 4. Supplier yang Paling Sensitif terhadap Pilihan Metode")
tidak_stabil = supplier_paling_tidak_stabil(pivot)
tabel(tidak_stabil.head(8).round(4), tinggi=340)
st.caption(
    "Kolom *selisih* = peringkat terburuk − peringkat terbaik. Nilai besar berarti "
    "supplier tersebut naik-turun tergantung metode. Untuk supplier seperti ini, "
    "keputusan sebaiknya tidak diambil berdasarkan satu metode saja."
)

st.divider()

# ------------------------------------------------------------------ 5. sensitivitas
st.markdown("### 5. Uji Sensitivitas Bobot (pertanyaan: metode mana yang paling stabil?)")
st.markdown(
    """
Caranya: bobot diganggu secara acak pada rentang ±X% dari nilai aslinya, lalu seluruh
perhitungan diulang ratusan kali. Untuk setiap metode diukur seberapa sering hasilnya
bertahan. Metode yang **paling sering bertahan** adalah yang paling stabil — artinya
keputusannya tidak bergantung pada ketepatan penilaian bobot.
"""
)

k1, k2 = st.columns(2)
n_iter = k1.slider("Jumlah iterasi simulasi", 100, 1000, 300, step=100, key="sens_n")
noise = k2.slider("Besar gangguan bobot (±%)", 5, 40, 20, step=5, key="sens_noise") / 100.0

sens = hitung_sensitivitas(df, kriteria, bobot, n_iter, noise)
ringkasan = sens["ringkasan"]

tabel(ringkasan, tinggi=200)

terstabil = ringkasan.iloc[0]
terlemah = ringkasan.iloc[-1]

s1, s2, s3 = st.columns(3)
s1.metric("Metode Paling Stabil", terstabil["Metode"], f"indeks {terstabil['Indeks Stabilitas']:.4f}")
s2.metric("Metode Paling Tidak Stabil", terlemah["Metode"], f"indeks {terlemah['Indeks Stabilitas']:.4f}")
s3.metric("Gangguan Bobot Diuji", f"±{int(noise*100)}%", f"{n_iter} iterasi")

st.markdown(
    f"""
**Kesimpulan uji sensitivitas.**

Pada gangguan bobot ±{int(noise * 100)}% sebanyak {n_iter} kali:

- **{terstabil['Metode']}** paling stabil: peringkat 1 hanya berubah
  {100 - terstabil['Top-1 Tetap (%)']:.1f}% dari simulasi, dan kemiripan urutan rata-rata
  ρ = {terstabil['Spearman Rata-rata']:.4f}.
- **{terlemah['Metode']}** paling rapuh: peringkat 1 berubah
  {100 - terlemah['Top-1 Tetap (%)']:.1f}% dari simulasi, dengan skenario terburuk
  ρ = {terlemah['Spearman Minimum']:.4f}.
- Artinya, kalau bobot AHP diragukan, metode **{terstabil['Metode']}** adalah yang paling
  layak dipercaya. Kalau bobot AHP sangat dipercaya, **{terlemah['Metode']}** justru
  paling peka terhadap preferensi tersebut — kepekaan itu bisa jadi kelebihan sekaligus
  risiko.
"""
)

with st.expander("Lihat peluang tiap supplier masuk Top-3 pada seluruh simulasi"):
    frek = sens["frekuensi_top3"].reset_index()
    tabel(frek, tinggi=560)
    st.caption(
        "Angka = persentase simulasi di mana supplier tersebut masuk 3 besar. "
        "Supplier dengan angka tinggi di banyak metode adalah pilihan yang aman. "
        "Supplier dengan angka tinggi di satu metode saja adalah pilihan yang bergantung metode."
    )

st.divider()

# ------------------------------------------------------------------ 6. jawaban
st.markdown("### 6. Jawaban Ringkas atas Pertanyaan Analisis")
aman = pivot.loc[pivot[URUTAN_METODE].mean(axis=1).nsmallest(3).index]

st.markdown(
    f"""
| Pertanyaan | Jawaban berdasarkan data |
|---|---|
| Apakah TOPSIS menghasilkan ranking yang sama dengan SAW? | **Tidak sepenuhnya.** ρ = {spearman(pivot['TOPSIS'], pivot['SAW']):.4f}; peringkat 1 {'sama' if pivot['TOPSIS'].idxmin() == pivot['SAW'].idxmin() else 'berbeda'} ({pivot['TOPSIS'].idxmin()} vs {pivot['SAW'].idxmin()}). |
| Mengapa WP menghasilkan urutan berbeda? | Karena WP **mengalikan** bukan menjumlahkan. Nilai kecil pada satu kriteria menghukum secara eksponensial, sehingga supplier yang unggul merata lebih diuntungkan. ρ(WP,SAW) = {spearman(pivot['WP'], pivot['SAW']):.4f}. |
| Metode mana paling stabil terhadap perubahan bobot? | **{terstabil['Metode']}** (indeks stabilitas {terstabil['Indeks Stabilitas']:.4f} pada gangguan ±{int(noise*100)}%). |
| Supplier mana yang aman dipilih? | **{', '.join(aman.index.tolist())}** — ketiganya konsisten berada di puncak di semua metode. |
"""
)

st.divider()
unduh_csv(gabung, "perbandingan_hasil.csv", "⬇️ Unduh tabel perbandingan (CSV)", "unduh_banding")
