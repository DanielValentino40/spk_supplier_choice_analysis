# SPK Pemilihan Supplier UMKM

Aplikasi web Sistem Pendukung Keputusan untuk memilih supplier bahan baku pada UMKM.
Membandingkan **empat metode** sekaligus: SAW, WP, TOPSIS, dan AHP-TOPSIS.

| Item | Keterangan |
|---|---|
| Studi kasus | UMKM pengolahan bahan baku pangan |
| Alternatif | 15 supplier |
| Kriteria | 6 (Harga, Kualitas, Ketepatan Pengiriman, Kapasitas Pasokan, Jarak, Fleksibilitas Pembayaran) |
| Metode | AHP (bobot) + SAW, WP, TOPSIS, AHP-TOPSIS (perankingan) |
| Stack | Python + Streamlit + pandas + Plotly |
| Basis data | Tidak ada — dataset berupa berkas `data/*.csv` dan `data/*.json` |

Tidak menggunakan Excel sama sekali. Semua perhitungan dilakukan di dalam aplikasi.

---

## 1. Cara Menjalankan di Komputer Sendiri

Prasyarat: **Python 3.10 atau lebih baru** (sudah terpasang di laptop ini).

```bash
# 1. masuk ke folder proyek
cd "D:\Daniel\UDINUS\Semester 5 (2026-2027)\Mata Kuliah\Sistem Pendukung Keputusan\Tugas\Kelompok SPK\spk-supplier"

# 2. buat virtual environment (sekali saja)
python -m venv .venv

# 3. aktifkan (PowerShell)
.\.venv\Scripts\Activate.ps1

# 4. pasang dependensi (sekali saja)
pip install -r requirements.txt

# 5. jalankan
streamlit run Beranda.py
```

Browser akan terbuka otomatis di `http://localhost:8501`.

> Kalau PowerShell menolak aktivasi venv dengan pesan *running scripts is disabled*, jalankan
> `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` lalu ulangi langkah 3.
>
> Langkah 2–3 sebenarnya opsional. Kalau malas, cukup `pip install -r requirements.txt`
> lalu `streamlit run Beranda.py`.

### Uji angka tanpa membuka aplikasi

```bash
python scripts/verifikasi.py
```

Skrip ini mencetak bobot AHP, CR, peringkat keempat metode, matriks Spearman, dan hasil
uji sensitivitas ke terminal. Gunakan ini untuk **memverifikasi angka sebelum presentasi** —
kalau angka di aplikasi berbeda dengan skrip ini, ada yang salah.

---

## 2. Struktur Folder

```
spk-supplier/
├── Beranda.py                  # halaman utama (file yang dijalankan)
├── pages/                      # 10 menu, otomatis muncul di sidebar
│   ├── 1_Dashboard.py
│   ├── 2_Data_Kriteria.py
│   ├── 3_Data_Alternatif.py
│   ├── 4_Pembobotan_AHP.py
│   ├── 5_Perhitungan_SAW.py
│   ├── 6_Perhitungan_WP.py
│   ├── 7_Perhitungan_TOPSIS.py
│   ├── 8_Perhitungan_AHP_TOPSIS.py
│   ├── 9_Perbandingan_Hasil.py
│   └── 10_Kesimpulan.py
├── engine/                     # SELURUH rumus ada di sini (tanpa Streamlit)
│   ├── data.py                 # pemuat dataset
│   ├── ahp.py                  # bobot + lambda_max + CI + CR
│   ├── saw.py
│   ├── wp.py
│   ├── topsis.py
│   ├── rekap.py                # jalankan semua metode sekaligus
│   ├── perbandingan.py         # Spearman, Top-K, selisih peringkat
│   └── sensitivitas.py         # simulasi Monte Carlo bobot
├── ui/                         # komponen tampilan
│   ├── komponen.py             # header, tabel, unduh CSV
│   └── chart.py                # grafik Plotly
├── data/                       # DATASET
│   ├── alternatif.csv          # 15 supplier x 6 kriteria
│   ├── kriteria.json           # definisi kriteria + arah benefit/cost
│   └── ahp_matriks.json        # matriks perbandingan berpasangan 6x6
├── docs/
│   ├── DATA_DICTIONARY.md      # kamus data (untuk laporan)
│   └── PEMBAGIAN_TUGAS.md      # pembagian kerja kelompok
├── scripts/
│   └── verifikasi.py           # uji angka lewat terminal
├── requirements.txt
└── .streamlit/config.toml      # tema warna
```

**Aturan pemeliharaan:** semua rumus **hanya** boleh diubah di folder `engine/`.
File di `pages/` hanya memanggil fungsi dari `engine/`. Ini mencegah dua orang menulis
rumus berbeda untuk metode yang sama.

---

## 3. Keputusan Metodologis (penting untuk sidang)

**A. AHP hanya untuk membobot kriteria.**
Membandingkan 15 alternatif secara berpasangan menuntut 105 pasangan — tidak praktis dan
bukan maksud AHP di sini. Alternatif dinilai langsung dengan skor terukur.

**B. TOPSIS dan AHP-TOPSIS bukan duplikat.**
Rumusnya sama; yang berbeda sumber bobot:

| Menu | Bobot | Arti |
|---|---|---|
| TOPSIS | netral 1/6 | metode murni tanpa preferensi |
| AHP-TOPSIS | hasil AHP | metode + preferensi pemilik UMKM |

Dengan pembedaan ini, halaman AHP-TOPSIS menjawab pertanyaan yang berbeda: *seberapa besar
preferensi mengubah keputusan?*

**C. WP wajib memberi pangkat negatif pada kriteria cost** (Harga dan Jarak).
Sudah diterapkan di `engine/wp.py` baris `eksponen`. Ada uji pembanding di menu
*Perhitungan WP* yang menunjukkan apa yang terjadi kalau ini dilupakan.

**D. Bobot AHP divalidasi dengan CR.**
CR = 0,0117 (< 0,10) pada matriks default. Kalau matriks diedit dan CR naik di atas 0,10,
aplikasi menampilkan peringatan merah dan bobot dinyatakan tidak sah.

---

## 4. Deploy Online (gratis)

1. Push folder ini ke repo GitHub **public**.
2. Buka <https://share.streamlit.io> → **New app**.
3. Pilih repo, branch `main`, main file path: `Beranda.py`.
4. Deploy. Sekitar 2 menit.

**Catatan saat demo:** aplikasi Streamlit Cloud akan tidur setelah lama tidak dikunjungi.
Buka URL-nya **10 menit sebelum presentasi** supaya sudah bangun (butuh 30–60 detik
untuk bangun dari tidur).

---

## 5. Alur Git Harian (untuk 4 orang)

```bash
git pull origin main                    # WAJIB sebelum mulai kerja
# ... kerja di file milik sendiri ...
git add .
git commit -m "halaman SAW: tabel normalisasi + grafik"
git push origin main
```

Aturan yang tidak boleh dilanggar:

1. **Satu file = satu pemilik.** Jangan menyentuh file orang lain.
2. **Push setiap hari**, walau pekerjaan belum selesai.
3. **Code freeze** H-1 pukul 20.00.
4. Perubahan pada `engine/` hanya lewat ketua kelompok.

---

## 6. Angka Acuan (hasil verifikasi)

Dengan matriks AHP default:

| Kriteria | Bobot |
|---|---|
| Kualitas Bahan | 27,99% |
| Harga | 26,68% |
| Ketepatan Pengiriman | 16,48% |
| Kapasitas Pasokan | 13,08% |
| Jarak | 8,08% |
| Fleksibilitas Pembayaran | 7,70% |

λmax = 6,0725 · CI = 0,0145 · RI = 1,24 · **CR = 0,0117 (valid)**

Peringkat 1 tiap metode:

| Metode | Peringkat 1 |
|---|---|
| SAW | PT Prima Kualitas |
| WP | PT Prima Kualitas |
| TOPSIS | PT Prima Kualitas |
| AHP-TOPSIS | PT Andalan Pasokan |

Perbedaan ini **bukan bug** — penjelasannya ada di menu *Perbandingan Hasil* dan
*Kesimpulan*. Jalankan `python scripts/verifikasi.py` untuk melihat seluruh angka.
