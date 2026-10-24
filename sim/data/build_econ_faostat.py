"""FAOSTAT crops/livestock production and producer prices (Asia bulk files) -> tidy CSVs.

    .venv/Scripts/python.exe -I sim/data/build_econ_faostat.py

Inputs (https://bulks-faostat.fao.org/production/, downloaded 2026-10-21; licence CC BY 4.0):
  ``raw/econ/faostat/Production_Crops_Livestock_E_Asia.zip`` (QCL, 1961-2024, file dated 2025-12-23)
  ``raw/econ/faostat/Prices_E_Asia.zip`` (PP, producer prices 1991-2025, file dated 2026-10-09)
Outputs
  ``processed/econ/faostat_crops.csv``: area harvested (ha), production (t), yield (kg/ha) for the crops of the
      Kerala economy, for India, Sri Lanka and Asian comparators.
  ``processed/econ/faostat_prices.csv``: annual producer prices (LCU/t and USD/t) for the same items.
"""
from __future__ import annotations

import zipfile
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw" / "econ" / "faostat"
OUTDIR = HERE / "processed" / "econ"
AREAS = {"India": "IND", "Sri Lanka": "LKA", "Indonesia": "IDN", "Malaysia": "MYS", "Thailand": "THA",
         "Viet Nam": "VNM", "Philippines": "PHL", "Bangladesh": "BGD", "Myanmar": "MMR"}
ITEMS = ["Rice", "Coconuts, in shell", "Coconut oil", "Natural rubber in primary forms", "Pepper (Piper spp.), raw",
         "Nutmeg, mace, cardamoms, raw", "Tea leaves", "Coffee, green", "Cashew nuts, in shell", "Areca nuts",
         "Bananas", "Cassava, fresh", "Ginger, raw", "Sugar cane", "Raw milk of cattle", "Raw milk of buffalo",
         "Milk, Total", "Jute, raw or retted", "Copra"]
ELEMENTS = {"Area harvested": "area_harvested", "Production": "production", "Yield": "yield"}
SRC_Q = "FAOSTAT QCL 2025-12"  # Asia bulk file dated 2025-12-23, accessed 2026-10-21
SRC_P = "FAOSTAT PP 2026-10"  # Asia bulk file dated 2026-10-09, accessed 2026-10-21


def _long(df: pd.DataFrame) -> pd.DataFrame:
    ycols = [c for c in df.columns if c.startswith("Y") and c[1:].isdigit()]
    m = df.melt(id_vars=[c for c in df.columns if c not in ycols], value_vars=ycols, var_name="year").dropna(subset=["value"])
    m["year"] = m["year"].str[1:].astype(int)
    return m


def crops() -> pd.DataFrame:
    z = zipfile.ZipFile(RAW / "Production_Crops_Livestock_E_Asia.zip")
    d = pd.read_csv(z.open("Production_Crops_Livestock_E_Asia_NOFLAG.csv"), encoding="latin1")
    d = d[d.Area.isin(AREAS) & d.Item.isin(ITEMS) & d.Element.isin(ELEMENTS)]
    m = _long(d)
    m["series"] = m.Element.map(ELEMENTS) + ":" + m.Item
    m["region"] = m.Area.map(AREAS)
    m["unit"] = m.Unit
    m["source"] = SRC_Q
    return m[["series", "region", "year", "value", "unit", "source"]]


def prices() -> pd.DataFrame:
    z = zipfile.ZipFile(RAW / "Prices_E_Asia.zip")
    d = pd.read_csv(z.open("Prices_E_Asia_NOFLAG.csv"), encoding="latin1")
    d = d[d.Area.isin(AREAS) & d.Item.isin(ITEMS) & (d.Months == "Annual value")
          & d.Element.isin(["Producer Price (LCU/tonne)", "Producer Price (USD/tonne)"])]
    m = _long(d)
    m["series"] = m.Element.str.replace("Producer Price ", "producer_price", regex=False) + ":" + m.Item
    m["region"] = m.Area.map(AREAS)
    m["unit"] = m.Element.str.extract(r"\((.*)\)")[0]
    m["source"] = SRC_P
    return m[["series", "region", "year", "value", "unit", "source"]]


def main() -> None:
    OUTDIR.mkdir(parents=True, exist_ok=True)
    c = crops().sort_values(["series", "region", "year"])
    c.to_csv(OUTDIR / "faostat_crops.csv", index=False)
    p = prices().sort_values(["series", "region", "year"])
    p.to_csv(OUTDIR / "faostat_prices.csv", index=False)
    print(f"faostat_crops.csv: {len(c)} rows, {c.series.nunique()} series, {c.year.min()}-{c.year.max()}")
    print(f"faostat_prices.csv: {len(p)} rows, {p.series.nunique()} series, {p.year.min()}-{p.year.max()}")


if __name__ == "__main__":
    main()
