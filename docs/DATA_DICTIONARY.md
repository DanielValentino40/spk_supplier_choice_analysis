# Kamus Data (Data Dictionary)

Dokumen ini menjelaskan **arti setiap kolom** pada dataset. Wajib dilampirkan di laporan —
inilah yang membedakan dataset yang terdokumentasi dari dataset yang asal jadi.

---

## 1. Berkas `data/alternatif.csv`

Berisi 15 baris (15 supplier) dan 10 kolom.

| Kolom | Tipe | Satuan | Rentang | Arah | Keterangan |
|---|---|---|---|---|---|
| `id` | teks | — | S-01 … S-15 | — | Kode unik supplier |
| `nama_supplier` | teks | — | — | — | Nama badan usaha / toko |
| `kota` | teks | — | — | — | Kota asal supplier |
| `segmen` | teks | — | Ekonomis, Lokal, Premium, Volume Besar | — | Segmen bisnis supplier, dipakai hanya untuk analisis deskriptif — **tidak masuk perhitungan** |
| `harga` | bilangan bulat | Rp/kg | 8.600 – 16.500 | **cost** | Harga beli bahan per kilogram |
| `kualitas` | bilangan bulat | skor 1–100 | 64 – 94 | **benefit** | Skor mutu bahan (kadar air, kebersihan, keseragaman) |
| `ketepatan_pengiriman` | bilangan bulat | % | 78 – 97 | **benefit** | Persentase pengiriman tepat jadwal dalam 12 bulan terakhir |
| `kapasitas_pasokan` | bilangan bulat | ton/bulan | 8 – 45 | **benefit** | Kemampuan maksimum memasok per bulan |
| `jarak` | bilangan bulat | km | 3 – 45 | **cost** | Jarak gudang supplier ke gudang UMKM |
| `fleksibilitas_pembayaran` | bilangan bulat | skor 1–5 | 1 – 5 | **benefit** | 1 = wajib tunai, 5 = tempo lebih dari 30 hari |

**Arah kriteria** menentukan cara normalisasi:

- `benefit` → makin **besar** makin baik → `r = x / max(x)`
- `cost` → makin **kecil** makin baik → `r = min(x) / x`

---

## 2. Berkas `data/kriteria.json`

Mendefinisikan 6 kriteria. Dipakai aplikasi untuk mengetahui nama, satuan, arah, dan
kolom mana di CSV yang dirujuk.

| Field | Arti |
|---|---|
| `kode` | C1 … C6 |
| `nama` | Nama tampilan kriteria |
| `kolom` | Nama kolom di `alternatif.csv` |
| `satuan` | Satuan pengukuran |
| `arah` | `benefit` atau `cost` |
| `deskripsi` | Penjelasan cara pengukuran |

---

## 3. Berkas `data/ahp_matriks.json`

Matriks perbandingan berpasangan 6×6 skala Saaty.

| Field | Arti |
|---|---|
| `urutan` | Urutan kriteria C1…C6 (harus sama dengan urutan baris matriks) |
| `matriks` | Matriks 6×6 berisi nilai 1–9 dan kebalikannya |
| `skala` | Arti nilai skala Saaty |
| `catatan_hasil` | Hasil uji konsistensi matriks default |

Hasil uji matriks default: λmax = 6,0725 · CI = 0,0145 · RI = 1,24 · **CR = 0,0117 (valid)**

---

## 4. Asal-Usul Data

Dataset ini **disintesis** (dibuat) dengan karakteristik sebagai berikut:

1. **Rentang nilai** disesuaikan dengan skala UMKM pengolahan bahan baku pangan berskala
   kecil–menengah: kebutuhan sekitar 10–15 ton per bulan, wilayah pengiriman Jawa Timur.
2. **Empat segmen sengaja dirancang saling bertentangan**, meniru kondisi nyata:

| Segmen | Karakter | Jumlah |
|---|---|---|
| Ekonomis | Harga rendah, kualitas rendah, jarak jauh, pembayaran kaku | 4 |
| Premium | Harga tinggi, kualitas tinggi, jarak dekat, pembayaran longgar | 3 |
| Lokal | Harga sedang, kapasitas kecil, jarak sangat dekat, pembayaran paling longgar | 4 |
| Volume Besar | Kapasitas sangat besar, harga sedang–tinggi, jarak jauh | 4 |

3. **Tujuan perancangan konflik ini:** kalau semua supplier hanya berbeda pada satu kriteria,
   keempat metode akan menghasilkan urutan identik dan analisis perbandingan menjadi kosong.
   Dengan konflik antar kriteria, perbedaan hasil antar metode muncul secara alami dan bisa
   dianalisis.

**Batas kejujuran yang harus ditulis di laporan:** data ini bukan hasil survei lapangan.
Angka absolutnya tidak boleh dikutip sebagai fakta tentang supplier nyata. Yang bisa
diklaim adalah **logika pengambilan keputusannya** bekerja dengan benar dan dapat direplikasi
pada data nyata.

---

## 5. Cara Mengganti dengan Data Nyata

Kalau nanti kelompok mendapat data UMKM sungguhan, yang perlu diubah hanya dua berkas:

1. `data/alternatif.csv` — ganti 15 baris dengan data nyata. **Nama kolom jangan diubah.**
2. `data/ahp_matriks.json` — ganti matriks dengan hasil wawancara pakar.
   **Wajib cek CR tetap < 0,10 di menu Pembobotan AHP.**

Tidak ada kode yang perlu disentuh. Seluruh halaman akan otomatis memakai data baru.
