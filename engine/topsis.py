"""Technique for Order Preference by Similarity to Ideal Solution (TOPSIS).

Langkah:
  1. Normalisasi vektor: r_ij = x_ij / sqrt(sum_i x_ij^2)
  2. Matriks terbobot: v_ij = w_j * r_ij
  3. Solusi ideal positif A+ :
       benefit -> max(v_j) ; cost -> min(v_j)
     Solusi ideal negatif A- :
       benefit -> min(v_j) ; cost -> max(v_j)
  4. Jarak Euclidean D+ dan D-
  5. Nilai preferensi: C_i = D-_i / (D+_i + D-_i)  -> makin besar makin baik
"""
from __future__ import annotations

import numpy as np
import pandas as pd


def hitung_topsis(
    df: pd.DataFrame,
    kriteria: list[dict],
    bobot,
    kolom_nama: str = "nama_supplier",
):
    w = np.asarray(bobot, dtype=float)
    w = w / w.sum()

    kolom = [k["kolom"] for k in kriteria]
    X = df[kolom].astype(float).to_numpy()

    pembagi = np.sqrt((X ** 2).sum(axis=0))
    pembagi = np.where(pembagi == 0, 1.0, pembagi)
    R = X / pembagi
    V = R * w

    arah = np.array([k["arah"] for k in kriteria])
    ideal_pos = np.where(arah == "benefit", V.max(axis=0), V.min(axis=0))
    ideal_neg = np.where(arah == "benefit", V.min(axis=0), V.max(axis=0))

    d_pos = np.sqrt(((V - ideal_pos) ** 2).sum(axis=1))
    d_neg = np.sqrt(((V - ideal_neg) ** 2).sum(axis=1))
    C = d_neg / (d_pos + d_neg)

    out = df[[kolom_nama]].copy()
    out["skor"] = C
    out["ranking"] = (
        pd.Series(C).rank(ascending=False, method="min").astype(int).to_numpy()
    )

    detail = {
        "pembagi": pembagi,
        "R": pd.DataFrame(R, columns=kolom, index=df.index),
        "V": pd.DataFrame(V, columns=kolom, index=df.index),
        "ideal_pos": ideal_pos,
        "ideal_neg": ideal_neg,
        "d_pos": d_pos,
        "d_neg": d_neg,
        "bobot_ternormalisasi": w,
    }
    return out, detail
