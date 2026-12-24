"""Read the two archived workbooks offline with openpyxl. No macros are run."""
import argparse
import json
from pathlib import Path

import openpyxl

TAG = ("https://webarchive.nationalarchives.gov.uk/ukgwa/20261105184802id_/"
       "https://assets.publishing.service.gov.uk/media/6a576e102f6185941a9a6569/tag-data-book-v2-03.xlsm")
DESNZ = ("https://assets.publishing.service.gov.uk/media/6ae35a4b83b993d8d93eb791/"
         "data_tables_1-18-oct-2026.xlsx")


def extract(tag_path, energy_path):
    book = openpyxl.load_workbook(tag_path, read_only=True, data_only=True)
    edition = book["Cover"]["A4"].value
    if "2.03" not in edition:
        raise ValueError(f"Need the archived May 2026 data book. Found {edition}.")
    times = book["A1.3.1"]
    values = {purpose: {"value": times[cell].value, "value_year": 2023, "cell": cell}
              for purpose, cell in (("commuting", "F47"), ("other_non_work", "F48"))}
    annual = list(book["Annual Parameters"].iter_rows(
        min_row=78, max_row=96, max_col=27, values_only=True))
    indices = [{"year": row[1], "index": row[26]} for row in annual]
    deflator = annual[2][3]
    tax = times["C16"].value
    book.close()
    book = openpyxl.load_workbook(energy_path, read_only=True, data_only=True)
    series = [{"year": r[0], "low_pence_per_kwh": r[2], "central_pence_per_kwh": r[5],
               "high_pence_per_kwh": r[8]} for r in book["Table 9"].iter_rows(
                   min_row=24, max_row=39, max_col=9, values_only=True)]
    book.close()
    if [r["year"] for r in indices] != list(range(2023, 2042)) or (
            [r["year"] for r in series] != list(range(2026, 2042))):
        raise ValueError("The workbook years do not match the study.")
    return {"sources": {"tag": TAG, "edition": edition, "energy": DESNZ,
                        "energy_cells": "Table 9, C/F/I, rows 24–39, p/kWh in 2025 prices"},
            "time_values": values, "time_value_growth": {"rows": indices, "cells": "Annual Parameters AA78:AA96"},
            "price_conversion": {"gdp_deflator_2025": {"value": deflator, "cell": "Annual Parameters D80"}},
            "unit_of_account": {"market_price_conversion_factor": {"value": tax, "cell": "A1.3.1 C16"}},
            "resource_energy_projection": series}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag", type=Path)
    parser.add_argument("energy", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = extract(args.tag, args.energy)
    with args.output.open("x", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=True)
        f.write("\n")
