"""
Utility script untuk mengkonversi kamus kata baku dari format Excel ke JSON.
Jalankan script ini jika Anda memiliki file kamuskatabaku.xlsx.

Penggunaan:
    python convert_kamus.py path/to/kamuskatabaku.xlsx

Output:
    kamus/kamuskatabaku.json
"""

import sys
import os
import json

def convert_kamus(xlsx_path):
    try:
        import pandas as pd
    except ImportError:
        print("Error: pandas dan openpyxl diperlukan.")
        print("Install: pip install pandas openpyxl")
        sys.exit(1)

    if not os.path.exists(xlsx_path):
        print(f"Error: File tidak ditemukan: {xlsx_path}")
        sys.exit(1)

    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base_dir, "kamus")
    os.makedirs(output_dir, exist_ok=True)

    kamus_data = pd.read_excel(xlsx_path)
    kamus_dict = dict(zip(
        kamus_data["tidak_baku"].astype(str),
        kamus_data["kata_baku"].astype(str),
    ))

    output_path = os.path.join(output_dir, "kamuskatabaku.json")
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(kamus_dict, f, ensure_ascii=False, indent=2)

    print(f"Berhasil mengkonversi {len(kamus_dict)} kata ke: {output_path}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Penggunaan: python convert_kamus.py path/to/kamuskatabaku.xlsx")
        sys.exit(1)
    convert_kamus(sys.argv[1])
