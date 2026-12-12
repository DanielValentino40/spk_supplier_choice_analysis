"""Simple Additive Weighting (SAW).

Normalisasi:
  - benefit : r_ij = x_ij / max(x_j)
  - cost    : r_ij = min(x_j) / x_ij
Skor akhir:
  S_i = sum_j (w_j * r_ij)
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def normalisasi_saw(df: pd.DataFrame, kriteria: list[dict]) -> pd.DataFrame:
    hasil = {}
    for k in kriteria:
        x = df[k["kolom"]].astype(float)
        if k["arah"] == "benefit":
            hasil[k["kolom"]] = x / x.max()
        else:
            hasil[k["kolom"]] = x.min() / x
    return pd.DataFrame(hasil, index=df.index)


def hitung_saw(
    df: pd.DataFrame,
    kriteria: list[dict],
    bobot,
    kolom_nama: str = "nama_supplier",
):
    """Kembalikan (tabel_skor, detail). Urutan baris tetap seperti df asli."""
    w = np.asarray(bobot, dtype=float)
    w = w / w.sum()

    R = normalisasi_saw(df, kriteria)
    skor = R.to_numpy() @ w

    out = df[[kolom_nama]].copy()
    out["skor"] = skor
    out["ranking"] = (
        pd.Series(skor).rank(ascending=False, method="min").astype(int).to_numpy()
    )

    detail = {"normalisasi": R, "bobot_ternormalisasi": w}
    return out, detail
