"""Perhitungan seluruh metode sekaligus + tabel peringkat gabungan."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .saw import hitung_saw
from .topsis import hitung_topsis
from .wp import hitung_wp

# Definisi konfigurasi tiap metode. Kolom "bobot" inilah yang membuat
# TOPSIS dan AHP-TOPSIS tidak menjadi duplikat:
#   - TOPSIS      -> bobot netral 1/n (tanpa preferensi pengambil keputusan)
#   - AHP-TOPSIS  -> bobot hasil AHP (dengan preferensi)
METODE = {
    "SAW": {"label": "SAW", "bobot": "AHP", "skor": "skor"},
    "WP": {"label": "WP", "bobot": "AHP", "skor": "nilai_v"},
    "TOPSIS": {"label": "TOPSIS", "bobot": "Netral", "skor": "skor"},
    "AHP-TOPSIS": {"label": "AHP-TOPSIS", "bobot": "AHP", "skor": "skor"},
}

URUTAN_METODE = ["SAW", "WP", "TOPSIS", "AHP-TOPSIS"]


def bobot_netral(jumlah_kriteria: int) -> np.ndarray:
    return np.repeat(1.0 / jumlah_kriteria, jumlah_kriteria)


def hitung_semua(
    df: pd.DataFrame,
    kriteria: list[dict],
    bobot_prioritas,
    kolom_nama: str = "nama_supplier",
) -> dict:
    """Kembalikan {nama_metode: tabel_skor} untuk keempat konfigurasi."""
    hasil = {}
    hasil["SAW"] = hitung_saw(df, kriteria, bobot_prioritas, kolom_nama)[0]
    hasil["WP"] = hitung_wp(df, kriteria, bobot_prioritas, kolom_nama)[0]
    hasil["TOPSIS"] = hitung_topsis(
        df, kriteria, bobot_netral(len(kriteria)), kolom_nama
    )[0]
    hasil["AHP-TOPSIS"] = hitung_topsis(
        df, kriteria, bobot_prioritas, kolom_nama
    )[0]
    return hasil


def tabel_peringkat(hasil: dict, kolom_nama: str = "nama_supplier") -> pd.DataFrame:
    """Tabel pivot: index = nama supplier, kolom = peringkat tiap metode.

    Peringkat 1 = terbaik. Index dipertahankan berupa nama supplier supaya
    fungsi Spearman & Top-K bisa langsung memakainya.
    """
    seri = []
    for nama in URUTAN_METODE:
        if nama not in hasil:
            continue
        s = hasil[nama].set_index(kolom_nama)["ranking"].rename(nama)
        seri.append(s)
    tabel = pd.concat(seri, axis=1)
    tabel.index.name = kolom_nama
    return tabel


def tabel_skor(hasil: dict, kolom: str, kolom_nama: str = "nama_supplier") -> pd.DataFrame:
    """Gabungkan nilai skor antar metode (opsional, untuk dashboard)."""
    seri = []
    for nama in URUTAN_METODE:
        if nama not in hasil:
            continue
        seri.append(hasil[nama].set_index(kolom_nama)[kolom].rename(nama))
    return pd.concat(seri, axis=1)
