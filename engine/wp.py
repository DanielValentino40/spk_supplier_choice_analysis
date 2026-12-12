"""Weighted Product (WP).

Langkah:
  1. Perbaikan bobot: w_j = w_j / sum(w)
  2. Vektor S: S_i = produk_j ( x_ij ^ e_j )
     e_j = +w_j untuk kriteria benefit
     e_j = -w_j untuk kriteria cost      <-- INI YANG SERING LUPA
  3. Vektor V: V_i = S_i / sum(S)
  4. Ranking menurun berdasarkan V_i
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def hitung_wp(
    df: pd.DataFrame,
    kriteria: list[dict],
    bobot,
    kolom_nama: str = "nama_supplier",
):
    w = np.asarray(bobot, dtype=float)
    w = w / w.sum()

    eksponen = np.array(
        [wi if k["arah"] == "benefit" else -wi for wi, k in zip(w, kriteria)],
        dtype=float,
    )

    kolom = [k["kolom"] for k in kriteria]
    X = df[kolom].astype(float).to_numpy()

    S = np.prod(X ** eksponen, axis=1)
    V = S / S.sum()

    out = df[[kolom_nama]].copy()
    out["nilai_s"] = S
    out["nilai_v"] = V
    out["ranking"] = (
        pd.Series(V).rank(ascending=False, method="min").astype(int).to_numpy()
    )

    detail = {
        "bobot_ternormalisasi": w,
        "eksponen": eksponen,
        "matriks_x": df[kolom].astype(float),
    }
    return out, detail
