"""Fetch World Bank WDI indicators for every country (W0 world record) -> raw/world/worldbank_wdi/<id>.json.gz.

    python -I sim/data/build_world_fetch_wdi.py [indicator ids ...]

Source: World Bank WDI API v2 (https://api.worldbank.org/v2/country/all/indicator/<id>?format=json&source=2),
the official data service. Licence CC BY 4.0 (https://datacatalog.worldbank.org/public-licenses). Data only; nothing
is executed. The set of indicators is the subset the world record needs (population, output, prices, trade, reserves,
budget balance, exchange rate). Existing files are skipped, so a rerun only fills gaps.
"""
from __future__ import annotations

import gzip
import json
import time
import urllib.request
import os
from pathlib import Path

HERE = Path(__file__).resolve().parent
# D17 housekeeping: the raw downloads and the two large tables live outside OneDrive (KSIM_WORLD_DATA; sim/data/SOURCES.md)
_EXT = Path(r"C:/Users/anant/kerala-data/world-record")
WDATA = Path(os.environ.get("KSIM_WORLD_DATA") or (_EXT if _EXT.is_dir() else HERE))
RAW = WDATA / "raw" / "world" / "worldbank_wdi"
INDICATORS = ["SP.POP.TOTL", "NY.GDP.MKTP.CD", "NY.GDP.MKTP.KD", "NY.GDP.PCAP.CD", "NY.GDP.PCAP.PP.KD", "FP.CPI.TOTL",
              "PA.NUS.FCRF", "NE.EXP.GNFS.CD", "NE.IMP.GNFS.CD", "FI.RES.TOTL.CD",
              "GC.NLD.TOTL.GD.ZS"]
URL = ("https://api.worldbank.org/v2/country/all/indicator/{i}?format=json&per_page=3000&date=1950:2025&source=2")


def _get(url: str) -> bytes:
    for k in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "kerala-sim-data/1.0"})
            return urllib.request.urlopen(req, timeout=120).read()
        except Exception as e:  # network hiccup: wait and retry
            print("retry", k, type(e).__name__)
            time.sleep(3 * (k + 1))
    raise RuntimeError(url)


def main() -> None:
    RAW.mkdir(parents=True, exist_ok=True)
    import sys
    for i in (sys.argv[1:] or INDICATORS):
        out = RAW / f"{i}.json.gz"
        if out.exists():
            continue
        rows, page = [], 1
        while True:
            p = json.loads(_get(URL.format(i=i) + f"&page={page}"))
            rows += p[1] or []
            if page >= p[0]["pages"]:
                break
            page += 1
        out.write_bytes(gzip.compress(json.dumps([p[0], rows]).encode()))
        print(i, len(rows), "rows")
        time.sleep(1)


if __name__ == "__main__":
    main()
