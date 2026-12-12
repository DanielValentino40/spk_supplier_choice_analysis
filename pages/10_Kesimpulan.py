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
from engine.rekap import URUTAN_METODE, hitung_semua, tabel_peringkat
from engine.sensitivitas import jalankan_sensitivitas
from ui.komponen import (
    ambil_ahp,
    ambil_bobot,
    data_alternatif,
    data_kriteria,
    mulai_halaman,
    tabel,
    unduh_csv,
)

mulai_halaman(
    "Kesimpulan",
    "Rekomendasi akhir, pilihan berdasarkan prioritas, tingkat keyakinan, keterbatasan, dan saran pengembangan",
    "✅",
)

kriteria = data_kriteria()
df = data_alternatif()
ahp = ambil_ahp()
bobot = ambil_bobot()
hasil = hitung_semua(df, kriteria, bobot)
pivot = tabel_peringkat(hasil)


@st.cache_data(show_spinner=False)
def simulasi(data: pd.DataFrame, kr: list, w, n_iter: int = 200, noise: float = 0.20) -> dict:
    return jalankan_sensitivitas(data, kr, w, n_iter=n_iter, noise=noise, seed=42)


sens = simulasi(df, kriteria, bobot)
ringkasan_sens = sens["ringkasan"]
terstabil = ringkasan_sens.iloc[0]
terlemah = ringkasan_sens.iloc[-1]

juara = {m: pivot[m].idxmin() for m in URUTAN_METODE}
pemenang = pd.Series(juara).value_counts()

rata = pivot[URUTAN_METODE].mean(axis=1)
konsensus = rata.idxmin()
juara_preferensi = juara["AHP-TOPSIS"]


def profil(nama: str) -> pd.Series:
    return df[df["nama_supplier"] == nama].iloc[0]


# ------------------------------------------------------------------ 1. rekomendasi
st.markdown("## 1. Rekomendasi Utama")

baris = profil(konsensus)
k1, k2, k3, k4 = st.columns(4)
k1.metric("Supplier Utama", konsensus, baris["kota"])
k2.metric("Peringkat Rata-rata", f"{rata[konsensus]:.2f}", "dari 15 supplier")
k3.metric("Metode yang Memilih", f"{int(pemenang.get(konsensus, 0))} dari 4")
k4.metric("CR AHP", f"{ahp['cr']:.4f}", delta="valid" if ahp["konsisten"] else "tidak valid",
          delta_color="normal" if ahp["konsisten"] else "inverse")

if pemenang.get(konsensus, 0) >= 3:
    st.success(
        f"**{konsensus}** dipilih sebagai peringkat 1 oleh {int(pemenang.iloc[0])} dari 4 metode, "
        f"dengan peringkat rata-rata {rata[konsensus]:.2f}. Rekomendasi ini tidak bergantung "
        f"pada satu metode saja."
    )
else:
    st.info(
        f"Metode tidak sepakat penuh. **{konsensus}** tetap dipilih karena peringkat "
        f"rata-ratanya paling baik ({rata[konsensus]:.2f}) meskipun hanya menjadi peringkat 1 "
        f"di {int(pemenang.get(konsensus, 0))} metode. Supplier yang secara konsisten berada "
        f"di papan atas lebih aman dipilih daripada yang unggul hanya di satu metode."
    )

st.markdown(
    f"""
**Profil {konsensus} dibanding seluruh kandidat**

| Kriteria | Nilai | Terbaik di dataset | Terburuk di dataset | Arah |
|---|---|---|---|---|
| Harga | Rp {int(baris['harga']):,} | Rp {int(df['harga'].min()):,} | Rp {int(df['harga'].max()):,} | cost |
| Kualitas | {baris['kualitas']} | {df['kualitas'].max()} | {df['kualitas'].min()} | benefit |
| Ketepatan pengiriman | {baris['ketepatan_pengiriman']}% | {df['ketepatan_pengiriman'].max()}% | {df['ketepatan_pengiriman'].min()}% | benefit |
| Kapasitas pasokan | {baris['kapasitas_pasokan']} ton/bln | {df['kapasitas_pasokan'].max()} | {df['kapasitas_pasokan'].min()} | benefit |
| Jarak | {baris['jarak']} km | {df['jarak'].min()} km | {df['jarak'].max()} km | cost |
| Fleksibilitas pembayaran | {baris['fleksibilitas_pembayaran']} | {df['fleksibilitas_pembayaran'].max()} | {df['fleksibilitas_pembayaran'].min()} | benefit |

**Alasan pemilihan.** {konsensus} unggul pada empat kriteria benefit sekaligus
(kualitas {baris['kualitas']}, ketepatan {baris['ketepatan_pengiriman']}%,
kapasitas {baris['kapasitas_pasokan']} ton, fleksibilitas {baris['fleksibilitas_pembayaran']})
serta berjarak dekat ({baris['jarak']} km). Satu-satunya kelemahan adalah harga
Rp {int(baris['harga']):,}/kg yang berada di sisi atas. Karena keunggulannya merata di banyak
kriteria, metode apa pun akan menempatkannya di papan atas — inilah yang membuat
rekomendasinya kokoh.
"""
)

st.divider()

# ------------------------------------------------------------------ 2. preferensi
st.markdown("## 2. Pilihan Alternatif Berdasarkan Prioritas")
st.markdown(
    f"""
Rekomendasi di atas adalah pilihan **paling aman secara umum**. Tetapi keputusan bisnis
bergantung pada prioritas pemilik usaha. Kalau prioritasnya berbeda, jawabannya juga berbeda —
dan itu bukan kontradiksi, melainkan konsekuensi wajar dari preferensi yang berbeda.
"""
)

b = profil(juara_preferensi)
st.markdown(
    f"""
**Kalau prioritas utama adalah menekan biaya**, AHP-TOPSIS menunjuk
**{juara_preferensi}** (harga Rp {int(b['harga']):,}/kg, peringkat rata-rata {rata[juara_preferensi]:.2f}).
Bobot AHP memberi porsi terbesar pada kualitas dan harga, sehingga supplier dengan harga
lebih rendah namun kualitas masih tinggi naik ke puncak. Inilah bedanya TOPSIS netral
(menunjuk **{juara['TOPSIS']}**) dengan AHP-TOPSIS (menunjuk **{juara_preferensi}**):
preferensi pemilik usaha benar-benar mengubah hasil.
"""
)

lima_teratas = rata.nsmallest(5).index.tolist()
rekomendasi_kriteria = []
for k in kriteria:
    nilai = df[df["nama_supplier"].isin(lima_teratas)]
    if k["arah"] == "benefit":
        pilih = nilai.loc[nilai[k["kolom"]].idxmax(), "nama_supplier"]
        nilai_tampil = nilai[k["kolom"]].max()
    else:
        pilih = nilai.loc[nilai[k["kolom"]].idxmin(), "nama_supplier"]
        nilai_tampil = nilai[k["kolom"]].min()
    rekomendasi_kriteria.append(
        {
            "Kalau prioritasnya": k["nama"],
            "Pilih": pilih,
            "Nilainya": f"{int(nilai_tampil):,}".replace(",", ".") + f" {k['satuan']}",
            "Catatan": "nilai terbaik di antara 5 supplier teratas",
        }
    )
tabel(pd.DataFrame(rekomendasi_kriteria), judul="Panduan cepat: pilih siapa kalau prioritasnya apa", tinggi=290)
st.caption(
    "Tabel ini hanya mempertimbangkan 5 supplier teratas secara keseluruhan, supaya "
    "pilihannya tetap masuk akal secara bisnis — bukan supplier termurah yang kualitasnya buruk."
)

st.divider()

# ------------------------------------------------------------------ 3. ringkasan metode
st.markdown("## 3. Ringkasan Tiap Metode")
baris_metode = []
for m in URUTAN_METODE:
    baris_metode.append(
        {
            "Metode": m,
            "Bobot": "AHP" if m != "TOPSIS" else "Netral",
            "Peringkat 1": juara[m],
            "Peringkat 2": pivot[m].nsmallest(2).index[-1],
            "Spearman vs SAW": round(spearman(pivot[m], pivot["SAW"]), 4),
            "Indeks Stabilitas": round(
                float(ringkasan_sens.loc[ringkasan_sens["Metode"] == m, "Indeks Stabilitas"].iloc[0]), 4
            ),
        }
    )
tabel(pd.DataFrame(baris_metode), tinggi=200)

st.markdown(
    """
**Mengapa hasil tiap metode berbeda — penjelasan mekanis**

1. **SAW (aditif)** menjumlahkan skor terbobot. Keunggulan besar di satu kriteria bisa
   menutupi kelemahan di kriteria lain. Supplier berkinerja merata jadi diuntungkan.
2. **WP (perkalian)** memangkatkan nilai dengan bobot. Nilai kecil menghukum secara
   eksponensial, sehingga jarak skor antar supplier melebar dan yang unggul merata melesat.
3. **TOPSIS (jarak)** memilih yang paling dekat ke titik ideal sekaligus paling jauh dari
   titik terburuk. Kelemahan tidak bisa ditutupi; supplier "penengah" sering naik.
4. **AHP-TOPSIS** adalah TOPSIS dengan preferensi pemilik UMKM dimasukkan lewat bobot.
   Metodenya tetap netral secara matematis, tetapi prioritas usaha diakui eksplisit.

Perbedaan peringkat 1 antar metode **bukan tanda ada yang salah**. Itu konsekuensi logis
dari asumsi matematis yang berbeda — dan justru itulah alasan tidak boleh memakai satu
metode saja.
"""
)

st.divider()

# ------------------------------------------------------------------ 4. stabilitas
st.markdown("## 4. Metode Paling Stabil terhadap Perubahan Bobot")
tabel(ringkasan_sens, tinggi=200)
st.markdown(
    f"""
Hasil 200 simulasi dengan gangguan bobot ±20%:

- Paling stabil: **{terstabil['Metode']}** (indeks {terstabil['Indeks Stabilitas']:.4f}).
- Paling sensitif: **{terlemah['Metode']}** (indeks {terlemah['Indeks Stabilitas']:.4f},
  skenario terburuk ρ = {terlemah['Spearman Minimum']:.4f}).

**Maknanya bagi UMKM:** kalau pemilik usaha belum yakin dengan penilaian bobotnya, pakai
**{terstabil['Metode']}** karena hasilnya paling tahan gangguan. Kalau bobot sudah disepakati
dengan mantap, **{terlemah['Metode']}** memberi respons paling jelas terhadap prioritas itu —
kepekaan tersebut adalah kelebihan sekaligus risiko yang harus disadari.
"""
)

st.divider()

# ------------------------------------------------------------------ 5. keterbatasan
st.markdown("## 5. Keterbatasan")
st.markdown(
    """
| Keterbatasan | Dampak | Rencana perbaikan |
|---|---|---|
| Bobot AHP berasal dari **satu penilai** | Bobot mewakili satu persepsi, rawan bias | Gabungkan beberapa pakar dengan rata-rata geometrik |
| Dataset **disintesis** menyerupai profil UMKM, bukan survei lapangan | Angka absolut tidak boleh dikutip sebagai fakta | Wawancara dan observasi langsung ke UMKM |
| Harga dipakai sebagai **satu angka** | Tidak membedakan eceran, grosir, dan potongan volume | Pecah menjadi sub-kriteria atau tambah kriteria diskon |
| Sensitivitas memakai **gangguan seragam** | Belum tentu menyerupai ketidakpastian nyata | Gunakan distribusi berbeda per kriteria sesuai keyakinan penilai |
| Faktor **kualitatif** (reputasi, sengketa) belum masuk | Faktor non-angka tidak terhitung | Tambahkan kriteria reputasi dengan skor terukur |
| AHP hanya membobot kriteria, bukan alternatif | Tidak menangkap preferensi antar supplier | Wajar untuk 15 alternatif; dicatat eksplisit agar tidak disalahpahami |
"""
)

st.divider()

# ------------------------------------------------------------------ 6. saran
st.markdown("## 6. Saran Pengembangan")
st.markdown(
    """
1. **AHP kelompok** — tiga pakar dengan matriks terpisah, digabung dengan rata-rata geometrik.
2. **Uji peringkat balik (rank reversal)** — buktikan apakah menambah atau menghapus satu
   supplier mengubah urutan yang lain. Ini kelemahan klasik SAW dan TOPSIS yang jarang diuji.
3. **Pembobotan entropi** — bandingkan bobot subjektif AHP dengan bobot objektif dari
   sebaran data, lalu lihat mana yang lebih masuk akal.
4. **Input data langsung dari antarmuka** — penilaian supplier baru dimasukkan lewat form,
   bukan mengedit berkas CSV.
5. **Rekomendasi pasangan supplier** — praktik UMKM biasanya memakai dua pemasok
   (utama dan cadangan). Tampilkan dua teratas sebagai satu paket rekomendasi.
"""
)

st.divider()

# ------------------------------------------------------------------ 7. tabel akhir
st.markdown("## 7. Tabel Akhir Seluruh Supplier")
rekap = pd.DataFrame(
    {
        "Supplier": pivot.index,
        "SAW": pivot["SAW"].to_numpy(),
        "WP": pivot["WP"].to_numpy(),
        "TOPSIS": pivot["TOPSIS"].to_numpy(),
        "AHP-TOPSIS": pivot["AHP-TOPSIS"].to_numpy(),
        "Peringkat Rata-rata": np.round(rata.to_numpy(), 2),
    }
).sort_values("Peringkat Rata-rata")
tabel(rekap, tinggi=580)

unduh_csv(rekap, "kesimpulan_ranking.csv", "⬇️ Unduh tabel akhir (CSV)", "unduh_kesimpulan")

st.caption(
    "Seluruh angka di halaman ini dihitung ulang setiap kali bobot AHP diubah di menu "
    "*Pembobotan AHP*, sehingga kesimpulan selalu sinkron dengan data terbaru."
)
