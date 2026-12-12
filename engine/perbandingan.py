"""Alat bantu analisis perbandingan hasil antar metode.

Spearman rank correlation dipakai karena tujuannya membandingkan URUTAN,
bukan nilai absolut skor (skala tiap metode berbeda: SAW 0-1, WP 0-1,
TOPSIS 0-1, tapi sebarannya tidak sebanding).
"""
from __future__ import annotations

import itertools

import numpy as np
import pandas as pd


def spearman(rank_a, rank_b) -> float:
    """Korelasi peringkat Spearman: 1.0 = urutan identik, -1.0 = kebalikan."""
    a = np.asarray(rank_a, dtype=float)
    b = np.asarray(rank_b, dtype=float)
    n = a.size
    if n < 2:
        return 1.0
    d2 = float(((a - b) ** 2).sum())
    return 1.0 - (6.0 * d2) / (n * (n * n - 1))


def matriks_spearman(tabel_peringkat: pd.DataFrame) -> pd.DataFrame:
    kolom = tabel_peringkat.columns.tolist()
    data = [
        [spearman(tabel_peringkat[a], tabel_peringkat[b]) for b in kolom]
        for a in kolom
    ]
    return pd.DataFrame(data, index=kolom, columns=kolom)


def ringkasan_kesepakatan(
    tabel_peringkat: pd.DataFrame, acuan: str = "AHP-TOPSIS", k: int = 3
) -> pd.DataFrame:
    """Bandingkan Top-K tiap metode terhadap metode acuan."""
    top_acuan = set(tabel_peringkat.nsmallest(k, acuan).index)
    baris = []
    for metode in tabel_peringkat.columns:
        kolom = tabel_peringkat[metode]
        top = set(kolom.nsmallest(k).index)
        baris.append(
            {
                "Metode": metode,
                "Peringkat 1": kolom.idxmin(),
                f"Irisan Top-{k}": len(top & top_acuan),
                f"Kesamaan Top-{k} (%)": round(100.0 * len(top & top_acuan) / k, 2),
                "Spearman vs acuan": round(spearman(kolom, tabel_peringkat[acuan]), 4),
            }
        )
    return pd.DataFrame(baris)


def pasangan_paling_berbeda(tabel_peringkat: pd.DataFrame) -> list[dict]:
    """Cari pasangan metode yang paling tidak sepakat (rho terkecil)."""
    hasil = []
    for a, b in itertools.combinations(tabel_peringkat.columns, 2):
        hasil.append(
            {
                "Metode A": a,
                "Metode B": b,
                "Spearman": spearman(tabel_peringkat[a], tabel_peringkat[b]),
            }
        )
    return sorted(hasil, key=lambda x: x["Spearman"])


def supplier_paling_tidak_stabil(tabel_peringkat: pd.DataFrame) -> pd.DataFrame:
    """Supplier yang peringkatnya paling berubah antar metode."""
    spread = tabel_peringkat.max(axis=1) - tabel_peringkat.min(axis=1)
    out = tabel_peringkat.assign(selisih=spread).sort_values("selisih", ascending=False)
    return out.reset_index()
