# Pembagian Tugas & Rencana Kerja

Kelompok 4 orang. Deadline: **Jumat, 18 Desember 2026**.

---

## Aturan Dasar (tidak bisa dinegosiasikan)

1. **Satu file = satu pemilik.** Jangan menyentuh file milik orang lain.
2. **`git pull` sebelum mulai kerja, `git push` sebelum tidur.** Setiap hari, walau belum selesai.
3. **Rumus hanya diubah di folder `engine/`**, dan hanya oleh ketua.
4. **Code freeze Kamis 17 Desember pukul 20.00.** Setelah itu tidak ada perubahan kode.
5. Usulan fitur baru memakai format **FITUR / INPUT / OUTPUT**, dan hanya diterima sampai Rabu.

---

## Pembagian Kerja

### Ketua — Arsitek & Pemilik Engine

**File milik:** `Beranda.py`, `engine/*`, `pages/4_Pembobotan_AHP.py`, `pages/10_Kesimpulan.py`

| Tugas | Batas |
|---|---|
| Repo, struktur folder, tema, dari nol sampai jalan | H-6 |
| Engine: AHP, SAW, WP, TOPSIS, perbandingan, sensitivitas | H-5 |
| Kunci engine setelah diverifikasi | H-4 |
| Halaman Pembobotan AHP | H-4 |
| Integrasi + merge seluruh halaman | H-3 s/d H-1 |
| Halaman Kesimpulan | H-1 |
| Deploy ke Streamlit Cloud | H-1 |
| Penjaga code freeze | H-1 |

### Anggota 2 — Pembangun Halaman Metode

**File milik:** `pages/5_Perhitungan_SAW.py`, `6_WP`, `7_TOPSIS`, `8_AHP_TOPSIS`

| Tugas | Batas |
|---|---|
| Halaman SAW | H-3 |
| Halaman WP | H-3 |
| Halaman TOPSIS | H-3 |
| Halaman AHP-TOPSIS | H-2 |

**Aturan keras:** halaman ini **memanggil** fungsi dari `engine/`, tidak menulis rumus sendiri.
Kalau butuh rumus baru, minta ke ketua. Ini mencegah dua versi rumus yang berbeda di satu aplikasi.

### Anggota 3 — Data & Verifikasi Angka

**File milik:** `docs/DATA_DICTIONARY.md`, `pages/2_Data_Kriteria.py`, `pages/3_Data_Alternatif.py`

| Tugas | Batas |
|---|---|
| Lengkapi kamus data (arti kolom, satuan, arah, sumber) | H-4 |
| Hitung manual 3 supplier dengan kalkulator, bandingkan dengan hasil aplikasi | H-2 |
| Periksa 90 sel data: tidak ada kosong, tidak ada nilai mustahil | H-1 |
| Dokumentasikan bukti verifikasi (foto/screenshot hitungan tangan) untuk lampiran laporan | H-1 |

**Kenapa verifikasi manual penting:** kalau dosen menanyakan "angka ini dari mana", bukti
perhitungan tangan dua orang yang berbeda adalah jawaban paling kuat. Excel tidak dipakai,
jadi jalurnya adalah hitungan manual + aplikasi.

### Anggota 4 — Narasi & Pengujian

**File milik:** teks penjelasan tiap halaman, `docs/`, checklist QA

| Tugas | Batas |
|---|---|
| Tulis teks penjelasan metode (10–15 baris per halaman, 4 metode) | H-2 |
| Draf narasi halaman Kesimpulan (ketua yang memfinalkan) | H-1 |
| Checklist QA 25 poin, lalu uji satu per satu | H-1 |
| Susun bahan presentasi / daftar pertanyaan yang mungkin ditanya dosen | H-1 |

---

## Format Usulan Fitur

Kirim ke grup dengan format persis ini. Tanpa format ini, usulan tidak diproses.

```
FITUR  : Perbandingan Hasil
INPUT  : bobot AHP
PROSES : hitung peringkat keempat metode, lalu korelasi antar peringkat
OUTPUT : tabel peringkat + angka Spearman + kalimat kesimpulan
```

Ketua menjawab dengan salah satu status: **DITERIMA** / **DITUNDA (P2)** / **DITOLAK**.
Yang DITUNDA masuk daftar "pengembangan selanjutnya", tidak dikerjakan sekarang.

---

## Checklist QA (diisi Anggota 4)

Uji setiap poin, beri tanda ✓ atau ✗ beserta catatan.

**Bagian A — Data**
1. Tabel Data Kriteria menampilkan 6 kriteria dengan satuan dan arah yang benar.
2. Tabel Data Alternatif menampilkan 15 supplier tanpa sel kosong.
3. Tombol unduh CSV menghasilkan berkas yang bisa dibuka.

**Bagian B — AHP**
4. CR yang tampil di Pembobotan AHP = 0,0117.
5. Total bobot = 100,00%.
6. Mengubah satu nilai matriks mengubah CR.
7. Tombol "Kembalikan ke matriks awal" mengembalikan nilai semula.
8. Kalau CR dipaksa di atas 0,10, muncul peringatan merah.

**Bagian C — Metode**
9. Halaman SAW menampilkan matriks normalisasi, terbobot, dan skor.
10. Skor SAW tertinggi = PT Prima Kualitas.
11. Halaman WP menampilkan pangkat negatif untuk Harga dan Jarak.
12. Uji pembanding WP (pangkat positif) menghasilkan urutan berbeda dari yang benar.
13. Halaman TOPSIS menampilkan D+, D−, dan nilai preferensi.
14. Nilai preferensi TOPSIS selalu antara 0 dan 1.
15. Halaman AHP-TOPSIS menampilkan perbandingan bobot netral vs bobot AHP.
16. Ketiga halaman metode bisa mengganti sumber bobot tanpa error.

**Bagian D — Perbandingan**
17. Tabel peringkat gabungan memuat 4 kolom metode.
18. Matriks Spearman simetris dan diagonalnya 1,0000.
19. Slider jumlah iterasi mengubah hasil sensitivitas.
20. Tabel "peluang masuk Top-3" muncul dan totalnya masuk akal.

**Bagian E — Kesimpulan & Umum**
21. Halaman Kesimpulan menyebut supplier, peringkat rata-rata, dan alasan.
22. Mengubah bobot AHP mengubah isi halaman Kesimpulan.
23. Semua menu di sidebar bisa dibuka tanpa error.
24. Tidak ada tulisan "Traceback" atau kotak merah di halaman mana pun.
25. Aplikasi bisa dibuka dari HP (uji versi online setelah deploy).

---

## Jadwal

| Tanggal | Hari | Target | PIC |
|---|---|---|---|
| Sab 12 Des | H-6 | Repo jalan, dataset selesai, matriks AHP valid | Ketua |
| Sun 13 Des | H-5 | Engine lengkap, terverifikasi lewat `scripts/verifikasi.py` | Ketua |
| Mon 14 Des | H-4 | **Engine dikunci.** Data Kriteria + Data Alternatif jadi | Ketua, A3 |
| Tue 15 Des | H-3 | SAW, WP, TOPSIS, AHP-TOPSIS selesai | A2 |
| Wed 16 Des | H-2 | Perbandingan + Sensitivitas + teks penjelasan + verifikasi manual | Ketua, A2, A4 |
| Thu 17 Des | H-1 | Integrasi, Kesimpulan, QA, deploy, **FREEZE 20.00** | Semua |
| Fri 18 Des | H-0 | Kumpul pagi, gladi resik. Tidak menyentuh kode. | Semua |
