"""Analisis sensitivitas bobot (Monte Carlo).

Pertanyaan yang dijawab: "metode mana yang paling stabil kalau bobotnya
digeser?" Caranya: bobot dasar diganggu (perturbasi) secara acak pada
rentang +/- noise, lalu dihitung ulang peringkatnya berkali-kali.

Ukuran stabilitas:
  - Top-1 tetap (%)      : seberapa sering supplier terbaik tidak berubah
  - Top-3 tetap (%)      : seberapa sering susunan 3 besar tidak berubah
  - Spearman rata-rata   : kemiripan urutan terhadap peringkat dasar
  - Spearman minimum     : skenario terburuk
Indeks stabilitas = Spearman rata-rata (makin dekat 1.0 makin stabil).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .perbandingan import spearman
from .rekap import bobot_netral
from .saw import hitung_saw
from .topsis import hitung_topsis
from .wp import hitung_wp


def _peringkat(df, kriteria, bobot, metode: str) -> np.ndarray:
    """Hitung peringkat untuk SATU metode saja (hemat waktu di dalam loop)."""
    if metode == "SAW":
        return hitung_saw(df, kriteria, bobot)[0]["ranking"].to_numpy()
    if metode == "WP":
        return hitung_wp(df, kriteria, bobot)[0]["ranking"].to_numpy()
    return hitung_topsis(df, kriteria, bobot)[0]["ranking"].to_numpy()


def jalankan_sensitivitas(
    df: pd.DataFrame,
    kriteria: list[dict],
    bobot_prioritas,
    n_iter: int = 300,
    noise: float = 0.20,
    seed: int = 42,
    kolom_nama: str = "nama_supplier",
) -> dict:
    rng = np.random.default_rng(seed)
    jumlah_kriteria = len(kriteria)

    bobot_dasar = {
        "SAW": np.asarray(bobot_prioritas, dtype=float),
        "WP": np.asarray(bobot_prioritas, dtype=float),
        "TOPSIS": bobot_netral(jumlah_kriteria),
        "AHP-TOPSIS": np.asarray(bobot_prioritas, dtype=float),
    }

    dasar = {m: _peringkat(df, kriteria, w, m) for m, w in bobot_dasar.items()}

    metode = list(dasar)
    top1_tetap = {m: 0 for m in metode}
    top3_tetap = {m: 0 for m in metode}
    rho = {m: [] for m in metode}
    frekuensi_top3 = {m: np.zeros(len(df), dtype=int) for m in metode}

    idx_top1 = {m: int(np.argmin(dasar[m])) for m in metode}
    idx_top3 = {m: set(np.argsort(dasar[m])[:3].tolist()) for m in metode}

    for _ in range(n_iter):
        ganggu = rng.uniform(1.0 - noise, 1.0 + noise, size=(len(metode), jumlah_kriteria))
        for pos, m in enumerate(metode):
            w = bobot_dasar[m] * ganggu[pos]
            w = w / w.sum()
            r = _peringkat(df, kriteria, w, m)
            if int(np.argmin(r)) == idx_top1[m]:
                top1_tetap[m] += 1
            if set(np.argsort(r)[:3].tolist()) == idx_top3[m]:
                top3_tetap[m] += 1
            rho[m].append(spearman(dasar[m], r))
            frekuensi_top3[m][np.argsort(r)[:3]] += 1

    baris = []
    for m in metode:
        baris.append(
            {
                "Metode": m,
                "Top-1 Tetap (%)": round(100.0 * top1_tetap[m] / n_iter, 2),
                "Top-3 Tetap (%)": round(100.0 * top3_tetap[m] / n_iter, 2),
                "Spearman Rata-rata": round(float(np.mean(rho[m])), 4),
                "Spearman Minimum": round(float(np.min(rho[m])), 4),
                "Indeks Stabilitas": round(float(np.mean(rho[m])), 4),
            }
        )

    ringkasan = pd.DataFrame(baris).sort_values("Indeks Stabilitas", ascending=False)
    ringkasan = ringkasan.reset_index(drop=True)
    ringkasan.insert(0, "Peringkat Stabilitas", ringkasan.index + 1)

    nama = df[kolom_nama].tolist()
    tabel_frekuensi = pd.DataFrame(
        {m: 100.0 * frekuensi_top3[m] / n_iter for m in metode}, index=nama
    ).round(2)
    tabel_frekuensi.index.name = kolom_nama

    return {
        "ringkasan": ringkasan,
        "frekuensi_top3": tabel_frekuensi,
        "n_iter": n_iter,
        "noise": noise,
        "seed": seed,
    }
