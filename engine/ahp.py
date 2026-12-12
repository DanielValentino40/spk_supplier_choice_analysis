"""Perhitungan bobot kriteria dengan Analytical Hierarchy Process (AHP).

Metode yang dipakai: rata-rata geometrik baris (Row Geometric Mean) untuk
mendekati eigenvector utama, lalu Consistency Ratio (CR) dihitung dari
lambda_max. Ini cara standar dan hasilnya identik dengan eigenvector penuh
untuk matriks yang konsisten.
"""
from __future__ import annotations

import numpy as np

# Random Index Saaty (n = 1..15)
RI = {
    1: 0.00, 2: 0.00, 3: 0.58, 4: 0.90, 5: 1.12,
    6: 1.24, 7: 1.32, 8: 1.41, 9: 1.45, 10: 1.49,
    11: 1.51, 12: 1.48, 13: 1.56, 14: 1.57, 15: 1.59,
}

AMBANG_CR = 0.10


def matriks_simetris(matriks) -> np.ndarray:
    """Ambil segitiga atas sebagai acuan, lalu cerminkan ke segitiga bawah.

    Dengan begitu pengguna cukup mengisi setengah matriks saja; sisanya
    dihitung otomatis sebagai kebalikan (1/nilai).
    """
    A = np.array(matriks, dtype=float, copy=True)
    n = A.shape[0]
    A = np.where(A <= 0, 1.0, A)          # jaga-jaga kalau ada input 0 / negatif
    for i in range(n):
        A[i, i] = 1.0
        for j in range(i + 1, n):
            A[j, i] = 1.0 / A[i, j]
    return A


def bobot_ahp(matriks) -> dict:
    """Hitung bobot prioritas, lambda_max, CI, RI, dan CR."""
    A = matriks_simetris(matriks)
    n = A.shape[0]

    akar_geometrik = np.exp(np.log(A).mean(axis=1))
    bobot = akar_geometrik / akar_geometrik.sum()

    aw = A @ bobot
    lambda_max = float(np.mean(aw / bobot))

    ci = (lambda_max - n) / (n - 1) if n > 1 else 0.0
    ri = RI.get(n, 1.59)
    cr = ci / ri if ri else 0.0

    return {
        "matriks": A,
        "akar_geometrik": akar_geometrik,
        "bobot": bobot,
        "aw": aw,
        "lambda_max": lambda_max,
        "ci": ci,
        "ri": ri,
        "cr": cr,
        "konsisten": cr < AMBANG_CR,
        "n": n,
    }
