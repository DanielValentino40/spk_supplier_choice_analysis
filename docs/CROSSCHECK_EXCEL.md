# Lembar Crosscheck: Hasil Aplikasi vs Hasil Excel

Dokumen ini dipakai untuk memverifikasi secara independen bahwa perhitungan di dalam
aplikasi (`engine/`) benar. Caranya: hasilkan ulang angka yang sama memakai Excel,
lalu cocokkan dengan angka di aplikasi.

> **Fakta pengisi:** 2 anggota non-coder.
> **Lokasi file Excel:** folder terpisah di luar proyek, misal
> `...\Kelompok SPK\Verifikasi Excel\crosscheck.xlsx`.
> **JANGAN** menaruh file `.xlsx` di dalam folder `spk_supplier_choice_analysis` —
> proyek ini tidak memakai Excel sebagai bagian dari aplikasi.

---

## Aturan Main

1. **Hitung dulu SEMUA di Excel sampai selesai**, baru lihat kolom "Hasil Aplikasi".
   Kalau melihat jawaban lebih dulu, pengecekan menjadi tidak bermakna.
2. **Kalau ada yang BEDA, jangan diperbaiki sendiri.** Catat angkanya, laporkan ke ketua.
   Tugas kalian memeriksa, bukan memperbaiki.
3. Isi kolom **Status**: tulis `COCOK` atau `BEDA`.
4. Isi kolom **Nilai Excel** dengan angka yang kalian dapat (4 angka di belakang koma).

### Skor acuan yang dilaporkan

Cukup **urutan peringkat 1–15** untuk tiap metode + **skor acuan** berikut:

| Metode | Skor acuan | Nilai aplikasi |
|---|---|---|
| SAW | skor peringkat 1 | 0,8061 |
| SAW | skor peringkat 2 | 0,7799 |
| WP | V peringkat 1 | 0,0767 |
| WP | V peringkat 2 | 0,0724 |
| TOPSIS (netral) | C peringkat 1 | 0,7482 |
| TOPSIS (netral) | C peringkat 2 | 0,6756 |
| AHP-TOPSIS | C peringkat 1 | 0,6202 |
| AHP-TOPSIS | C peringkat 2 | 0,6040 |

Kalau urutan sudah cocok semua, engine sudah terbukti benar. Angka skor acuan dipakai
untuk memastikan selisihnya hanya pembulatan.

---

## Sheet 1 — AHP

Isi 6 kriteria: Harga, Kualitas, Ketepatan, Kapasitas, Jarak, Fleksibilitas.
Matriks 6×6 diambil dari `data/ahp_matriks.json` (pola simetris: `a_ji = 1 / a_ij`).

Rumus kunci:

| Bagian | Rumus Excel |
|---|---|
| Akar geometrik baris | `=PRODUCT(B2:G2)^(1/6)` |
| Bobot (eigenvector) | `=akar_geometrik / SUM(kolom akar geometrik)` |
| Total bobot | `=SUM(kolom bobot)` → harus **1,0000** |
| λmax | `=AVERAGE(Aw / w)` — dihitung dari matriks × bobot |
| CI | `=(λmax - 6) / 5` |
| CR | `=CI / 1,24` |

| Ukuran | Hasil Aplikasi | Hasil Excel | Status |
|---|---|---|---|
| Bobot Harga | 26,68% | | |
| Bobot Kualitas | 27,99% | | |
| Bobot Ketepatan | 16,48% | | |
| Bobot Kapasitas | 13,08% | | |
| Bobot Jarak | 8,08% | | |
| Bobot Fleksibilitas | 7,70% | | |
| Total bobot | 100,00% | | |
| λmax | 6,0725 | | |
| CI | 0,0145 | | |
| RI (n = 6) | 1,24 | | |
| CR | 0,0117 | | |

---

## Sheet 2 — SAW

Bobot memakai **bobot AHP** (hasil Sheet 1). Normalisasi:

- Kriteria **benefit** (Kualitas, Ketepatan, Kapasitas, Fleksibilitas): `=x / MAX(kolom)`
- Kriteria **cost** (Harga, Jarak): `=MIN(kolom) / x`
- Skor: `=SUMPRODUCT(bobot, baris normalisasi supplier)`

**Urutan peringkat (peringkat 1 = skor terbesar)**

| Peringkat | Supplier (Hasil Aplikasi) | Supplier (Hasil Excel) | Status |
|---|---|---|---|
| 1 | PT Prima Kualitas | | |
| 2 | PT Nusantara Supply | | |
| 3 | CV Global Bahan | | |
| 4 | UD Makmur Lokal | | |
| 5 | PT Sentra Bahan Besar | | |
| 6 | PT Andalan Pasokan | | |
| 7 | UD Sido Makmur | | |
| 8 | CV Pabrik Sejahtera | | |
| 9 | CV Mitra Produksi | | |
| 10 | Toko Bahanku | | |
| 11 | CV Tetangga Jaya | | |
| 12 | UD Sinar Abadi | | |
| 13 | CV Berkah Jaya | | |
| 14 | Toko Grosir Pak Slamet | | |
| 15 | PT Sumber Makmur | | |

| Skor acuan | Hasil Aplikasi | Hasil Excel | Selisih |
|---|---|---|---|
| SAW peringkat 1 | 0,8061 | | |
| SAW peringkat 2 | 0,7799 | | |

---

## Sheet 3 — WP

Bobot memakai **bobot AHP**. Langkah:

1. Perbaikan bobot: `=w / SUM(w)`
2. Pangkat: **benefit → positif** `+w`, **cost (Harga, Jarak) → negatif** `-w`
3. Vektor S: `=PRODUCT(baris nilai berpangkat)` — atau langsung
   `=PRODUCT(B2^bobotB, C2^bobotC, ...)` dengan tanda minus untuk cost
4. Vektor V: `=S / SUM(kolom S)`

> ⚠️ **Kesalahan paling sering:** lupa memberi pangkat negatif pada Harga dan Jarak.
> Kalau urutan WP kalian berbeda jauh dari tabel di bawah, cek ini dulu sebelum melapor.

**Urutan peringkat (peringkat 1 = V terbesar)**

| Peringkat | Supplier (Hasil Aplikasi) | Supplier (Hasil Excel) | Status |
|---|---|---|---|
| 1 | PT Prima Kualitas | | |
| 2 | UD Makmur Lokal | | |
| 3 | PT Andalan Pasokan | | |
| 4 | PT Nusantara Supply | | |
| 5 | UD Sido Makmur | | |
| 6 | PT Sentra Bahan Besar | | |
| 7 | Toko Bahanku | | |
| 8 | CV Global Bahan | | |
| 9 | CV Tetangga Jaya | | |
| 10 | CV Mitra Produksi | | |
| 11 | CV Pabrik Sejahtera | | |
| 12 | UD Sinar Abadi | | |
| 13 | PT Sumber Makmur | | |
| 14 | CV Berkah Jaya | | |
| 15 | Toko Grosir Pak Slamet | | |

| Skor acuan | Hasil Aplikasi | Hasil Excel | Selisih |
|---|---|---|---|
| V peringkat 1 | 0,0767 | | |
| V peringkat 2 | 0,0724 | | |

---

## Sheet 4 — TOPSIS (bobot netral)

> Halaman TOPSIS di aplikasi memakai **bobot netral = 1/6 = 0,1667** untuk tiap kriteria.
> Bukan bobot AHP. Kalau memakai bobot AHP, hasilnya adalah AHP-TOPSIS (Sheet 5).

Langkah:

| Bagian | Rumus Excel |
|---|---|
| Pembagi tiap kolom | `=SQRT(SUMSQ(kolom))` |
| Normalisasi R | `=nilai / pembagi` |
| Matriks terbobot V | `=bobot × R` |
| A+ | benefit `=MAX(kolom V)` · cost `=MIN(kolom V)` |
| A− | benefit `=MIN(kolom V)` · cost `=MAX(kolom V)` |
| D+ | `=SQRT(SUMSQ(V - A+))` per baris supplier |
| D− | `=SQRT(SUMSQ(V - A−))` per baris supplier |
| Nilai preferensi C | `=D− / (D+ + D−)` |

**Urutan peringkat (peringkat 1 = C terbesar)**

| Peringkat | Supplier (Hasil Aplikasi) | Supplier (Hasil Excel) | Status |
|---|---|---|---|
| 1 | PT Prima Kualitas | | |
| 2 | PT Andalan Pasokan | | |
| 3 | UD Makmur Lokal | | |
| 4 | UD Sido Makmur | | |
| 5 | Toko Bahanku | | |
| 6 | PT Sentra Bahan Besar | | |
| 7 | PT Nusantara Supply | | |
| 8 | CV Tetangga Jaya | | |
| 9 | CV Mitra Produksi | | |
| 10 | CV Global Bahan | | |
| 11 | CV Pabrik Sejahtera | | |
| 12 | UD Sinar Abadi | | |
| 13 | CV Berkah Jaya | | |
| 14 | PT Sumber Makmur | | |
| 15 | Toko Grosir Pak Slamet | | |

| Skor acuan | Hasil Aplikasi | Hasil Excel | Selisih |
|---|---|---|---|
| C peringkat 1 | 0,7482 | | |
| C peringkat 2 | 0,6756 | | |

---

## Sheet 5 — AHP-TOPSIS

**Rumus sama persis dengan Sheet 4.** Yang berbeda hanya bobot:
pakai **bobot AHP** dari Sheet 1, bukan 1/6.

Paling praktis: duplikat Sheet 4, lalu ganti baris bobot dengan hasil Sheet 1
(26,68% ; 27,99% ; 16,48% ; 13,08% ; 8,08% ; 7,70%). Semua rumus lain ikut menyesuaikan.

**Urutan peringkat (peringkat 1 = C terbesar)**

| Peringkat | Supplier (Hasil Aplikasi) | Supplier (Hasil Excel) | Status |
|---|---|---|---|
| 1 | PT Andalan Pasokan | | |
| 2 | PT Sentra Bahan Besar | | |
| 3 | PT Prima Kualitas | | |
| 4 | PT Nusantara Supply | | |
| 5 | CV Mitra Produksi | | |
| 6 | CV Pabrik Sejahtera | | |
| 7 | UD Makmur Lokal | | |
| 8 | UD Sido Makmur | | |
| 9 | Toko Bahanku | | |
| 10 | UD Sinar Abadi | | |
| 11 | CV Tetangga Jaya | | |
| 12 | CV Global Bahan | | |
| 13 | CV Berkah Jaya | | |
| 14 | PT Sumber Makmur | | |
| 15 | Toko Grosir Pak Slamet | | |

| Skor acuan | Hasil Aplikasi | Hasil Excel | Selisih |
|---|---|---|---|
| C peringkat 1 | 0,6202 | | |
| C peringkat 2 | 0,6040 | | |

---

## Empat Jebakan yang Menyebabkan "BEDA PALSU"

Kalau hasil kalian berbeda, periksa empat ini dulu **sebelum** melapor ke ketua —
hampir semua ketidakcocokan berasal dari sini:

| Jebakan | Gejala | Pencegahan |
|---|---|---|
| Pangkat negatif WP lupa untuk Harga & Jarak | Urutan WP berbeda jauh | Pastikan cost memakai `^(-w)` |
| TOPSIS memakai bobot AHP | Sheet 4 hasilnya sama dengan Sheet 5 | Sheet 4 = netral 1/6; Sheet 5 = bobot AHP |
| Desimal koma vs titik tidak konsisten | `#VALUE!` atau angka aneh | Pilih satu gaya di seluruh workbook |
| Arah benefit/cost tertukar | Harga/Jarak dinilai makin tinggi makin baik | Harga & Jarak = **cost** |

---

## Ringkasan Akhir

Diisi setelah kelima sheet selesai. Ini yang dilaporkan ke ketua.

| Metode | Semua 15 peringkat cocok? | Selisih skor terbesar | Catatan |
|---|---|---|---|
| AHP | | | |
| SAW | | | |
| WP | | | |
| TOPSIS | | | |
| AHP-TOPSIS | | | |

**Kesimpulan:** *(tulis "engine terverifikasi" bila semua COCOK, atau "ada selisih pada ..." bila ada yang BEDA)*

**Diisi oleh:** ______________________  **Tanggal:** ____________
