"""Static geometry for the atlas: taluks, divisions, the Kingdom, India outside, islands, rivers, lakes, relief raster.

    python atlas/build/geo.py            # (KV_HOME venv) writes atlas/data/*.geojson and atlas/data/relief.jpg

Sources (all already in KV_HOME/assets/geodata, see video/assets/SOURCES.md): geoBoundaries gbOpen IND ADM2/ADM3 (ODbL),
Copernicus GLO-90 DEM, HydroRIVERS, Natural Earth 10m (lakes, bathymetry, Sri Lanka). Modern (2018) taluks are folded
back into the engine's 76 Census-2011 taluks by atlas/build/taluk_crosswalk.csv (assumption A-AT-1 in atlas/README.md).
"""
from __future__ import annotations

import json
import math
import sys
import warnings
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
import shapely
from PIL import Image
from rasterio.features import rasterize
from rasterio.merge import merge
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject
from scipy import ndimage
from shapely.geometry import Point, box, mapping
from shapely.ops import unary_union

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ATLAS = HERE.parent
REPO = ATLAS.parent
OUT = ATLAS / "data"
sys.path.insert(0, str(REPO / "video"))
from pipeline import env  # noqa: E402

GEO = env.GEODATA
BOX = (71.4, 7.6, 78.8, 14.3)            # lon/lat window of the atlas (islands to the Ghats, Kanyakumari to Bainduru)
SIMPLIFY = 0.0007                         # degrees (~75 m), topology-preserving (coverage_simplify)
EQ = "EPSG:32643"                         # UTM 43N for areas
TALUKS_BASE = REPO / "sim" / "data" / "politics" / "geography" / "taluks_base.csv"
DIV_NAMES = {"travancore": "Travancore", "cochin": "Cochin", "malabar": "Malabar", "canara": "Canara"}


def rnd(geom, nd=5):
    return shapely.set_precision(geom, 10 ** -nd)


def write(name: str, gdf: gpd.GeoDataFrame):
    gdf = gdf.copy()
    gdf["geometry"] = gdf.geometry.apply(lambda g: rnd(g))
    p = OUT / f"{name}.geojson"
    p.write_text(gdf.to_crs(4326).to_json(drop_id=True, separators=(",", ":")), encoding="utf-8")
    print(f"  {p.name}: {len(gdf)} features, {p.stat().st_size / 1e3:.0f} kB")


# ------------------------------------------------------------------------------------------------ taluks
def load_gb():
    a3 = gpd.read_file(GEO / "geoboundaries" / "geoBoundaries-IND-ADM3.geojson", bbox=BOX)[["shapeName", "geometry"]]
    a2 = gpd.read_file(GEO / "geoboundaries" / "geoBoundaries-IND-ADM2.geojson", bbox=BOX)[["shapeName", "geometry"]]
    a3 = a3.rename(columns={"shapeName": "gb_taluk"})
    pts = a3.copy()
    pts["geometry"] = a3.representative_point()
    j = gpd.sjoin(pts, a2.rename(columns={"shapeName": "gb_district"}), how="left", predicate="within")
    a3["gb_district"] = j.groupby(level=0)["gb_district"].first()
    return a3, a2


def build_taluks(a3: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    cw = pd.read_csv(HERE / "taluk_crosswalk.csv", dtype=str)
    m = a3.merge(cw, on=["gb_district", "gb_taluk"], how="inner")
    missing = cw.merge(a3, on=["gb_district", "gb_taluk"], how="left", indicator=True)
    missing = missing[missing._merge == "left_only"]
    if len(missing):
        raise SystemExit(f"crosswalk rows not found in geoBoundaries: {missing[['gb_district', 'gb_taluk']].values.tolist()}")
    if m.duplicated(["gb_district", "gb_taluk"]).any():
        raise SystemExit("a crosswalk row matched more than one polygon")
    t = m.dissolve(by="taluk_id", as_index=False)[["taluk_id", "geometry"]]
    base = pd.read_csv(TALUKS_BASE, dtype={"taluk_id": str})
    ids = set(base.taluk_id)
    got = set(t.taluk_id) - {"mahe"}
    if ids != got:
        raise SystemExit(f"taluk ids differ: missing {ids - got}, extra {got - ids}")
    # topology-preserving simplification of the whole coverage (no gaps or slivers between taluks)
    t["geometry"] = shapely.coverage_simplify(np.array(t.geometry.values), SIMPLIFY)
    t["geometry"] = t.geometry.make_valid()
    t = t.merge(base[["taluk_id", "taluk", "division", "district_2011"]], on="taluk_id", how="left")
    t.loc[t.taluk_id == "mahe", ["taluk", "division"]] = ["Mahé", "enclave"]
    t["area_km2"] = t.to_crs(EQ).area / 1e6
    c = t.to_crs(EQ).representative_point().to_crs(4326)
    t["lon"], t["lat"] = c.x.round(4), c.y.round(4)
    t["division_name"] = t.division.map(DIV_NAMES).fillna("Mahé")
    return t


# ------------------------------------------------------------------------------------------------ islands
ISLAND_GROUPS = {   # canon: the Arakkal islands (vassal 1794) and the Amindivi group (with Canara, 1799); see wiki/places
    "Amindivi Islands": (72.73, 11.65),
    "Laccadive Islands": (72.65, 10.45),
    "Minicoy": (73.05, 8.28),
}


def build_islands(a2: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    lk = a2[a2.shapeName.str.contains("Lakshadweep", case=False)]
    parts = [p for g in lk.geometry for p in getattr(g, "geoms", [g])]
    rows = []
    for p in parts:
        c = p.representative_point()
        grp = "Minicoy" if c.y < 9.0 else ("Amindivi Islands" if c.y > 11.0 else "Laccadive Islands")
        rows.append({"group": grp, "geometry": p})
    g = gpd.GeoDataFrame(rows, crs=4326).dissolve(by="group", as_index=False)
    g["area_km2"] = g.to_crs(EQ).area / 1e6
    return g


# ------------------------------------------------------------------------------------------------ physical
def rivers() -> gpd.GeoDataFrame:
    r = gpd.read_file(GEO / "hydrorivers" / "rivers_kerala.gpkg", bbox=BOX)
    r = r[r.UPLAND_SKM >= 120][["UPLAND_SKM", "DIS_AV_CMS", "ORD_FLOW", "MAIN_RIV", "geometry"]].copy()
    r["w"] = np.clip(np.log10(r.UPLAND_SKM) - 1.6, 0.4, 3.2).round(2)
    r["geometry"] = r.geometry.simplify(0.0008)
    return r[["w", "MAIN_RIV", "geometry"]]


def lakes() -> gpd.GeoDataFrame:
    shp = next((GEO / "naturalearth" / "ne_10m_lakes").glob("*.shp"))
    lk = gpd.read_file(shp, bbox=BOX)
    lk = lk[["name", "geometry"]].copy()
    lk["geometry"] = lk.geometry.intersection(box(*BOX))
    return lk[~lk.geometry.is_empty]


def dem_mosaic():
    tiles = sorted((GEO / "dem" / "cop90").glob("*.tif"))
    srcs = [rasterio.open(t) for t in tiles]
    mosaic, transform = merge(srcs, res=1 / 600, bounds=BOX)
    for s in srcs:
        s.close()
    return mosaic[0].astype(np.float32), transform


def merc(lon, lat):
    x = math.radians(lon) * 6378137
    y = math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) * 6378137
    return x, y


RAMP = [  # elevation (m) -> colour: a bright hypsometric tint, lowland greens to upland ochres and pale summits
    (0, "#8cc47e"), (40, "#a9d18a"), (120, "#cddf98"), (300, "#ece3a2"), (600, "#e8c98c"),
    (1000, "#d6a476"), (1400, "#b98463"), (1900, "#9c7360"), (2400, "#c9b8ab"), (2700, "#f1ece6")]


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def relief(width: int = 2600):
    z, tr = dem_mosaic()
    x0, y0 = merc(BOX[0], BOX[1])
    x1, y1 = merc(BOX[2], BOX[3])
    h = int(round(width * (y1 - y0) / (x1 - x0)))
    dst = from_bounds(x0, y0, x1, y1, width, h)
    zz = np.zeros((h, width), np.float32)
    reproject(z, zz, src_transform=tr, src_crs="EPSG:4326", dst_transform=dst, dst_crs="EPSG:3857",
              resampling=Resampling.bilinear)
    px_m = (x1 - x0) / width * math.cos(math.radians(11))
    # land mask from geoBoundaries land (India) + Natural Earth land (Sri Lanka, islands)
    land_shp = next((GEO / "naturalearth" / "ne_10m_land").glob("*.shp"))
    land = gpd.read_file(land_shp, bbox=BOX).to_crs(3857)
    mask = rasterize([(g, 1) for g in land.geometry], out_shape=(h, width), transform=dst, fill=0).astype(bool)
    mask |= zz > 2
    # hypsometric colour
    zs = np.clip(zz, 0, None)
    stops = np.array([s for s, _ in RAMP], np.float32)
    cols = np.stack([hexrgb(c) for _, c in RAMP])
    rgb = np.stack([np.interp(zs, stops, cols[:, k]) for k in range(3)], -1)
    # hillshade (multiply + soft highlight)
    gy, gx = np.gradient(ndimage.gaussian_filter(zz, 0.7) * 2.2, px_m)
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az, alt = np.radians(360 - 315 + 90), np.radians(42)
    sh = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    sh = np.clip(sh, 0, 1)
    shade = 0.45 + 0.75 * sh
    rgb = np.clip(rgb * shade[..., None], 0, 1)
    # sea: shallow to deep by the 200 m and 1000 m bathymetry, blurred
    depth = np.zeros((h, width), np.float32)
    for name, d in (("ne_10m_bathymetry_K_200", 1.0), ("ne_10m_bathymetry_J_1000", 1.0)):
        shp = next((GEO / "naturalearth" / name).glob("*.shp"))
        b = gpd.read_file(shp, bbox=BOX).to_crs(3857)
        depth += d * rasterize([(g, 1) for g in b.geometry], out_shape=(h, width), transform=dst, fill=0)
    depth = ndimage.gaussian_filter(depth, 10)
    coast_d = ndimage.distance_transform_edt(~mask) * px_m / 1000
    shallow, mid, deep = hexrgb("#bfe3ea"), hexrgb("#8fc6da"), hexrgb("#5f9fc1")
    t1 = np.clip(depth, 0, 1)[..., None]
    t2 = np.clip(depth - 1, 0, 1)[..., None]
    sea = shallow * (1 - t1) + mid * t1
    sea = sea * (1 - t2) + deep * t2
    glow = np.clip(1 - coast_d / 6, 0, 1)[..., None] * 0.25          # a pale lagoon glow along the coast
    sea = np.clip(sea + glow * (1 - sea), 0, 1)
    m3 = mask[..., None]
    out = np.where(m3, rgb, sea)
    img = Image.fromarray((out * 255).astype(np.uint8))
    img.save(OUT / "relief.jpg", quality=86, optimize=True, progressive=True)
    print(f"  relief.jpg {width}x{h}, {(OUT / 'relief.jpg').stat().st_size / 1e6:.1f} MB")
    return zz, dst


PEAKS = [  # (name, approx lon, lat, kind); the exact spot and height come from the DEM maximum within ~3 km
    ("Anamudi", 77.062, 10.170, "peak"), ("Meesapulimala", 77.155, 10.103, "peak"),
    ("Chembra Peak", 76.087, 11.514, "peak"), ("Agasthyamala", 77.246, 8.616, "peak"),
    ("Ponmudi", 77.116, 8.760, "peak"), ("Kudajadri", 74.871, 13.861, "peak"),
    ("Palakkad Gap", 76.68, 10.78, "pass"), ("Aryankavu Pass", 77.12, 8.98, "pass"),
    ("Thamarassery Ghat", 76.02, 11.50, "pass"), ("Silent Valley", 76.43, 11.08, "forest"),
    ("Western Ghats", 76.95, 9.55, "range"), ("High Range", 77.08, 10.05, "range"),
    ("Nilgiri Hills", 76.72, 11.38, "range"), ("Wayanad Plateau", 76.13, 11.70, "range"),
]


def peaks(z, dst) -> gpd.GeoDataFrame:
    tiles = sorted((GEO / "dem" / "cop90").glob("*.tif"))
    rows = []
    for name, lon, lat, kind in PEAKS:
        if kind == "peak":   # native 90 m DEM, maximum within ~3 km of the approximate spot
            b = (lon - 0.03, lat - 0.03, lon + 0.03, lat + 0.03)
            srcs = [rasterio.open(t) for t in tiles]
            srcs = [s for s in srcs if not (s.bounds.right < b[0] or s.bounds.left > b[2]
                                            or s.bounds.top < b[1] or s.bounds.bottom > b[3])]
            win, tr = merge(srcs, bounds=b)
            win = win[0]
            i = np.unravel_index(np.argmax(win), win.shape)
            x, y = tr * (i[1] + 0.5, i[0] + 0.5)
            rows.append({"name": name, "kind": kind, "elev_m": int(round(float(win[i]))), "geometry": Point(x, y)})
        else:
            rows.append({"name": name, "kind": kind, "elev_m": None, "geometry": Point(lon, lat)})
    return gpd.GeoDataFrame(rows, crs=4326)


SEAS = [("Arabian Sea", 74.2, 10.0), ("Laccadive Sea", 75.6, 7.95), ("Gulf of Mannar", 78.55, 8.6)]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    print("taluks")
    a3, a2 = load_gb()
    t = build_taluks(a3)
    write("taluks", t)
    k = t[t.taluk_id != "mahe"]
    div = k.dissolve(by="division", as_index=False)[["division", "geometry"]]
    div["name"] = div.division.map(DIV_NAMES)
    div["area_km2"] = div.to_crs(EQ).area / 1e6
    write("divisions", div)
    kingdom = unary_union(list(k.geometry))
    isl = build_islands(a2)
    write("islands", isl)
    # India outside the Kingdom: the same geoBoundaries districts, so the border matches exactly
    india = unary_union(list(a2[~a2.shapeName.str.contains("Lakshadweep", case=False)].geometry)).difference(
        kingdom.buffer(0.0002)).intersection(box(*BOX))
    mahe = t[t.taluk_id == "mahe"].geometry.iloc[0]
    india = india.difference(mahe.buffer(0.0003))
    ne = gpd.read_file(next((GEO / "naturalearth" / "ne_10m_admin_0_countries").glob("*.shp")), bbox=BOX)
    lanka = unary_union(list(ne[ne.ADMIN == "Sri Lanka"].geometry)).intersection(box(*BOX))
    outside = gpd.GeoDataFrame([{"name": "India", "geometry": india}, {"name": "Ceylon", "geometry": lanka}], crs=4326)
    outside["geometry"] = outside.geometry.simplify(0.001)
    write("outside", outside)
    write("kingdom", gpd.GeoDataFrame([{"name": "Kingdom of Kerala", "geometry": kingdom}], crs=4326))
    print("physical")
    write("rivers", rivers())
    write("lakes", lakes())
    z, dst = relief()
    write("peaks", peaks(z, dst))
    write("seas", gpd.GeoDataFrame([{"name": n, "geometry": Point(x, y)} for n, x, y in SEAS], crs=4326))
    # relief image corners for the MapLibre image source
    (OUT / "relief.json").write_text(json.dumps({"coordinates": [[BOX[0], BOX[3]], [BOX[2], BOX[3]],
                                                                 [BOX[2], BOX[1]], [BOX[0], BOX[1]]]}))
    # DEM-based population weight grid for the schematic seat cuts (KV_HOME cache, not committed)
    np.savez_compressed(env.KV_HOME / "renders" / "atlas_dem.npz", z=z, transform=np.array(dst)[:6])
    print("done")


if __name__ == "__main__":
    main()
