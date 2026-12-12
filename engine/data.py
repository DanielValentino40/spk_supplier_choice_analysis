"""Pemuatan dataset dari folder data/.

Modul ini sengaja TIDAK mengimpor Streamlit, supaya bisa dipakai juga oleh
scripts/verifikasi.py (uji angka lewat terminal).
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FOLDER_DATA = ROOT / "data"


def muat_kriteria() -> list[dict]:
    """Daftar 6 kriteria beserta satuan dan arah (benefit/cost)."""
    with open(FOLDER_DATA / "kriteria.json", encoding="utf-8") as berkas:
        return json.load(berkas)


def muat_alternatif() -> pd.DataFrame:
    """Tabel 15 supplier x 6 kriteria."""
    return pd.read_csv(FOLDER_DATA / "alternatif.csv")


def muat_ahp() -> dict:
    """Matriks perbandingan berpasangan antar kriteria (6x6)."""
    with open(FOLDER_DATA / "ahp_matriks.json", encoding="utf-8") as berkas:
        return json.load(berkas)


def kolom_kriteria(kriteria: list[dict]) -> list[str]:
    return [k["kolom"] for k in kriteria]


def label_kriteria(kriteria: list[dict]) -> list[str]:
    return [f'{k["kode"]} - {k["nama"]}' for k in kriteria]


def nama_kriteria(kriteria: list[dict]) -> list[str]:
    return [k["nama"] for k in kriteria]


def arah_kriteria(kriteria: list[dict]) -> list[str]:
    return [k["arah"] for k in kriteria]
