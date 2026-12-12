"""Uji semua halaman dengan AppTest (headless). Tidak membuka browser.

Jalankan dari folder proyek:
    python scripts/uji_tampilan.py
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from streamlit.testing.v1 import AppTest

BERKAS = [ROOT / "Beranda.py"] + sorted((ROOT / "pages").glob("*.py"))


def main() -> int:
    print(f"Streamlit uji: {len(BERKAS)} halaman\n")
    gagal = 0
    for berkas in BERKAS:
        at = AppTest.from_file(str(berkas), default_timeout=180)
        try:
            at.run()
        except Exception as exc:  # noqa: BLE001
            print(f"[GAGAL-RUN] {berkas.name}: {exc}")
            gagal += 1
            continue

        if at.exception:
            gagal += 1
            print(f"[EXCEPTION] {berkas.name}")
            for e in at.exception:
                print(f"   {e.type}: {e.message}")
        else:
            print(f"[OK] {berkas.name}  (markdown={len(at.markdown)}, tabel={len(at.dataframe)})")

    print("\n" + ("SEMUA HALAMAN LOLOS" if gagal == 0 else f"{gagal} HALAMAN BERMASALAH"))
    return 1 if gagal else 0


if __name__ == "__main__":
    raise SystemExit(main())
