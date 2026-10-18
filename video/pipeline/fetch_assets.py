"""Download base geodata and fonts into KV_HOME/assets (not committed). Re-runnable; skips files it has.

Sources and licences are listed in video/assets/SOURCES.md.
"""
from __future__ import annotations

import sys
import zipfile
from pathlib import Path

import requests

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402

NE = "https://naciscdn.org/naturalearth/10m/{kind}/{name}.zip"
NATURAL_EARTH = [
    ("physical", "ne_10m_coastline"),
    ("physical", "ne_10m_land"),
    ("physical", "ne_10m_ocean"),
    ("physical", "ne_10m_rivers_lake_centerlines"),
    ("physical", "ne_10m_lakes"),
    ("physical", "ne_10m_bathymetry_K_200"),   # sea deeper than 200 m (shelf edge)
    ("physical", "ne_10m_bathymetry_J_1000"),
    ("cultural", "ne_10m_admin_0_countries"),
    ("cultural", "ne_10m_admin_1_states_provinces"),
    ("cultural", "ne_10m_populated_places"),
]
# Copernicus GLO-90 DEM, 1x1 degree COG tiles (AWS open data). Box: 7-15 N, 73-81 E
# (Kerala, Canara to beyond the Mulki, the Nilgiris, Coorg, western Tamil Nadu, Sri Lanka's north tip).
COP90 = ("https://copernicus-dem-90m.s3.amazonaws.com/Copernicus_DSM_COG_30_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM/"
         "Copernicus_DSM_COG_30_{ns}{lat:02d}_00_{ew}{lon:03d}_00_DEM.tif")
DEM_LATS = range(7, 15)
DEM_LONS = range(73, 81)  # to 81 E so a South India frame reaches Madras
# HydroRIVERS v1.0, Asia (HydroSHEDS; free incl. commercial use, cite Lehner & Grill 2013). Clipped on download to
# RIVER_BOX into rivers_kerala.gpkg, which is what the maps read.
HYDRORIVERS = "https://data.hydrosheds.org/file/HydroRIVERS/HydroRIVERS_v10_as_shp.zip"
RIVER_BOX = (73.0, 7.5, 80.5, 15.5)  # lon/lat: Kerala, Canara, Mysore to Seringapatam/Bangalore, the Carnatic edge
# geoBoundaries gbOpen India ADM2 (districts) and ADM3 (sub-districts/taluks), ODbL 1.0. Clipped to TALUK_BOX.
GB = "https://github.com/wmgeolab/geoBoundaries/raw/9469f09/releaseData/gbOpen/IND/{l}/geoBoundaries-IND-{l}.geojson"
TALUK_BOX = (74.0, 7.9, 78.5, 13.5)
# Fonts (SIL Open Font License), from the google/fonts repository.
GF = "https://github.com/google/fonts/raw/main/ofl/{d}/{f}"
FONTS = [
    ("cinzel", "Cinzel[wght].ttf"),               # titles, map region names
    ("ebgaramond", "EBGaramond[wght].ttf"),        # dates, captions
    ("ebgaramond", "EBGaramond-Italic[wght].ttf"),
    ("notosans", "NotoSans[wdth,wght].ttf"),       # unit labels, numbers, subtitles
    ("notosansmalayalam", "NotoSansMalayalam[wdth,wght].ttf"),
]


def get(url: str, dest: Path) -> bool:
    if dest.exists() and dest.stat().st_size > 0:
        return True
    r = requests.get(url, timeout=120, stream=True)
    if r.status_code == 404:
        return False  # e.g. an all-ocean DEM tile
    r.raise_for_status()
    tmp = dest.with_suffix(dest.suffix + ".part")
    with open(tmp, "wb") as f:
        for chunk in r.iter_content(1 << 20):
            f.write(chunk)
    tmp.replace(dest)
    return True


def main() -> None:
    env.ensure_dirs()
    ne_dir = env.GEODATA / "naturalearth"
    ne_dir.mkdir(parents=True, exist_ok=True)
    for kind, name in NATURAL_EARTH:
        z = ne_dir / f"{name}.zip"
        get(NE.format(kind=kind, name=name), z)
        out = ne_dir / name
        if not out.exists():
            with zipfile.ZipFile(z) as zf:
                zf.extractall(out)
        print("NE", name, "ok")

    dem_dir = env.GEODATA / "dem" / "cop90"
    dem_dir.mkdir(parents=True, exist_ok=True)
    n = 0
    for lat in DEM_LATS:
        for lon in DEM_LONS:
            url = COP90.format(ns="N", lat=lat, ew="E", lon=lon)
            if get(url, dem_dir / Path(url).name):
                n += 1
    print("DEM tiles:", n)

    import geopandas as gpd
    from shapely.geometry import box

    hy = env.GEODATA / "hydrorivers"
    hy.mkdir(parents=True, exist_ok=True)
    clip = hy / "rivers_kerala.gpkg"
    if not clip.exists():
        z = hy / "HydroRIVERS_v10_as_shp.zip"
        get(HYDRORIVERS, z)
        shp = f"zip://{z.as_posix()}!HydroRIVERS_v10_as_shp/HydroRIVERS_v10_as.shp"
        gpd.read_file(shp, bbox=RIVER_BOX).to_file(clip, driver="GPKG")
    print("HydroRIVERS ok")

    gb = env.GEODATA / "geoboundaries"
    gb.mkdir(parents=True, exist_ok=True)
    for level in ("ADM2", "ADM3"):
        out = gb / f"IND_{level}_south.gpkg"
        if not out.exists():
            raw = gb / f"geoBoundaries-IND-{level}.geojson"
            get(GB.format(l=level), raw)
            g = gpd.read_file(raw)
            g[g.intersects(box(*TALUK_BOX))].to_file(out, driver="GPKG")
        print("geoBoundaries", level, "ok")

    fonts = env.KV_HOME / "assets" / "fonts"
    fonts.mkdir(parents=True, exist_ok=True)
    for d, f in FONTS:
        get(GF.format(d=d, f=f.replace("[", "%5B").replace("]", "%5D")), fonts / f)
    print("fonts ok")


if __name__ == "__main__":
    main()
