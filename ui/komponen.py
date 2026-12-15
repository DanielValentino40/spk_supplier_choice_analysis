"""Komponen tampilan yang dipakai bersama oleh semua halaman."""
from __future__ import annotations

import numpy as np
import pandas as pd
import streamlit as st

from engine.ahp import bobot_ahp
from engine.data import muat_ahp, muat_alternatif, muat_kriteria


# ---------------------------------------------------------------- CSS & header
CSS = """
<style>
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
.block-container {padding-top: 1.6rem; padding-bottom: 2.5rem; max-width: 1350px;}
.judul-halaman {
    font-size: 1.55rem; font-weight: 700; letter-spacing: -0.02em;
    color: #0F172A; border-left: 5px solid #0F766E;
    padding-left: 0.65rem; line-height: 1.25;
}
.kartu {
    background: #F8FAFC; border: 1px solid #E2E8F0; border-radius: 10px;
    padding: 0.75rem 0.9rem; font-size: 0.86rem; color: #334155;
}
.kaki { color: #64748B; font-size: 0.78rem; }
</style>
"""


def mulai_halaman(judul: str, subjudul: str = "", ikon: str = "📦") -> None:
    """WAJIB dipanggil paling awal di setiap halaman."""
    st.set_page_config(
        page_title=f"{judul} | SPK Supplier UMKM",
        page_icon=ikon,
        layout="wide",
    )
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f'<div class="judul-halaman">{judul}</div>', unsafe_allow_html=True)
    if subjudul:
        st.caption(subjudul)
    st.divider()


# ------------------------------------------------------------------- pemuatan
@st.cache_data(show_spinner=False, ttl=60)
def data_kriteria() -> list[dict]:
    return muat_kriteria()


@st.cache_data(show_spinner=False, ttl=60)
def data_alternatif() -> pd.DataFrame:
    return muat_alternatif()


@st.cache_data(show_spinner=False, ttl=60)
def data_ahp() -> dict:
    return muat_ahp()


def ambil_matriks():
    """Matriks AHP aktif. Halaman Pembobotan AHP bisa mengubahnya."""
    matriks = st.session_state.get("ahp_matriks")
    if matriks is None:
        matriks = data_ahp()["matriks"]
    return matriks


def ambil_bobot() -> np.ndarray:
    return bobot_ahp(ambil_matriks())["bobot"]


def ambil_ahp() -> dict:
    return bobot_ahp(ambil_matriks())


# ------------------------------------------------------------------ penampil
def tabel(df: pd.DataFrame, judul: str | None = None, tinggi: int | None = None) -> None:
    if judul:
        st.markdown(f"**{judul}**")
    kwargs = {"hide_index": True}
    if tinggi:
        kwargs["height"] = tinggi
    _tampil_dataframe(df, **kwargs)


def _tampil_dataframe(df: pd.DataFrame, **kwargs) -> None:
    """Kompatibel dengan Streamlit lama (use_container_width) dan baru (width)."""
    try:
        st.dataframe(df, width="stretch", **kwargs)
    except Exception:
        st.dataframe(df, use_container_width=True, **kwargs)


def tampil_grafik(fig) -> None:
    try:
        st.plotly_chart(fig, width="stretch")
    except Exception:
        st.plotly_chart(fig, use_container_width=True)


def unduh_csv(df: pd.DataFrame, nama_berkas: str, label: str, kunci: str) -> None:
    st.download_button(
        label=label,
        data=df.to_csv(index=False).encode("utf-8"),
        file_name=nama_berkas,
        mime="text/csv",
        key=kunci,
    )


def tabel_bobot(kriteria: list[dict], bobot) -> pd.DataFrame:
    return pd.DataFrame(
        {
            "Kode": [k["kode"] for k in kriteria],
            "Kriteria": [k["nama"] for k in kriteria],
            "Arah": [k["arah"] for k in kriteria],
            "Satuan": [k["satuan"] for k in kriteria],
            "Bobot": np.round(np.asarray(bobot, dtype=float), 4),
            "Bobot (%)": np.round(np.asarray(bobot, dtype=float) * 100, 2),
        }
    )
