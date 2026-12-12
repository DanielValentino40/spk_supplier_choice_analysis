"""Uji angka lewat terminal (tanpa Streamlit).

Jalankan dari folder proyek:
    python scripts/verifikasi.py

Tujuan: memastikan engine menghasilkan angka yang wajar SEBELUM masuk ke UI,
sekaligus menjadi bukti verifikasi untuk laporan.
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import numpy as np
import pandas as pd

from engine.ahp import bobot_ahp
from engine.data import kolom_kriteria, muat_ahp, muat_alternatif, muat_kriteria
from engine.perbandingan import matriks_spearman, ringkasan_kesepakatan
from engine.rekap import URUTAN_METODE, hitung_semua, tabel_peringkat
from engine.sensitivitas import jalankan_sensitivitas

pd.set_option("display.width", 200)
pd.set_option("display.max_columns", 50)


def garis(judul: str) -> None:
    print("\n" + "=" * 78)
    print(judul)
    print("=" * 78)


def main() -> None:
    kriteria = muat_kriteria()
    df = muat_alternatif()
    matriks = muat_ahp()["matriks"]

    garis("1. DATA")
    print(f"Jumlah alternatif : {len(df)}")
    print(f"Jumlah kriteria   : {len(kriteria)}")
    print(f"Kolom kriteria    : {kolom_kriteria(kriteria)}")
    print(df.head(3).to_string(index=False))

    garis("2. BOBOT AHP")
    ahp = bobot_ahp(matriks)
    for k, w in zip(kriteria, ahp["bobot"]):
        print(f"  {k['kode']} {k['nama']:<24} {w*100:6.2f}%")
    print(f"  {'TOTAL':<27} {ahp['bobot'].sum()*100:6.2f}%")
    print(f"  lambda_max = {ahp['lambda_max']:.4f}")
    print(f"  CI         = {ahp['ci']:.4f}")
    print(f"  RI (n=6)   = {ahp['ri']:.2f}")
    print(f"  CR         = {ahp['cr']:.4f}  -> {'VALID (< 0.1)' if ahp['konsisten'] else 'TIDAK VALID'}")

    garis("3. PERINGKAT TIAP METODE")
    hasil = hitung_semua(df, kriteria, ahp["bobot"])
    for metode in URUTAN_METODE:
        tabel = hasil[metode].sort_values("ranking")
        kolom_skor = "nilai_v" if metode == "WP" else "skor"
        print(f"\n-- {metode} --")
        print(tabel.head(6).to_string(index=False, float_format=lambda x: f"{x:.4f}"))

    garis("4. TABEL PERINGKAT GABUNGAN")
    pivot = tabel_peringkat(hasil)
    print(pivot.sort_values("AHP-TOPSIS").to_string())

    garis("5. KORELASI SPEARMAN ANTAR METODE")
    print(matriks_spearman(pivot).round(4).to_string())

    garis("6. KESEPAKATAN TOP-3 (acuan: AHP-TOPSIS)")
    print(ringkasan_kesepakatan(pivot).to_string(index=False))

    garis("7. ANALISIS SENSITIVITAS BOBOT (+/- 20%, 300 iterasi)")
    sens = jalankan_sensitivitas(df, kriteria, ahp["bobot"], n_iter=300)
    print(sens["ringkasan"].to_string(index=False))

    garis("SELESAI - semua angka di atas yang dipakai di aplikasi")


if __name__ == "__main__":
    main()
