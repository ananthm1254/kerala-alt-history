"""Render a physical basemap (terrain, sea, rivers from HydroRIVERS, coast) for a MapFrame. No political borders:
those are period-specific overlays drawn in the animation.

    python video/pipeline/basemap.py --lon 76.25 --lat 10.6 --height-km 600 --out <dir>/kerala_full

writes kerala_full.png and kerala_full.json (the MapFrame). Palette from video/style/palette.yaml; --style kg uses
the full-coverage style (palette `map_kg`: dark slate-teal sea, muted khaki land, paper mottling), for maps whose
political layer is drawn by pipeline/kgmap.py.
"""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
import yaml
from PIL import Image, ImageDraw, ImageFilter
from pyproj import Transformer
from shapely.geometry import box
from rasterio.features import rasterize
from rasterio.merge import merge
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402
from pipeline.geo import MapFrame  # noqa: E402

PALETTE = yaml.safe_load((env.VIDEO / "style" / "palette.yaml").read_text(encoding="utf-8"))


def hexrgb(h: str) -> np.ndarray:
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32) / 255


def dem_for(frame: MapFrame) -> np.ndarray:
    tiles = sorted((env.GEODATA / "dem" / "cop90").glob("*.tif"))
    srcs = [rasterio.open(t) for t in tiles]
    mosaic, transform = merge(srcs, res=1 / 600)  # ~180 m, enough for a 6K frame of Kerala
    for s in srcs:
        s.close()
    out = np.zeros((frame.height, frame.width), dtype=np.float32)
    reproject(mosaic[0].astype(np.float32), out, src_transform=transform, src_crs="EPSG:4326",
              dst_transform=from_bounds(frame.x0, frame.y0, frame.x1, frame.y1, frame.width, frame.height),
              dst_crs=frame.crs, resampling=Resampling.bilinear, src_nodata=None)
    return out


def hillshade(z: np.ndarray, px_m: float, az=315.0, alt=40.0, exag=3.0) -> np.ndarray:
    gy, gx = np.gradient(z * exag, px_m)
    slope = np.pi / 2 - np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    az, alt = np.radians(360 - az + 90), np.radians(alt)
    shade = np.sin(alt) * np.sin(slope) + np.cos(alt) * np.cos(slope) * np.cos(az - aspect)
    return np.clip(shade, 0, 1)


def lonlat_bounds(frame: MapFrame, margin: float = 0.15) -> tuple[float, float, float, float]:
    inv = Transformer.from_crs(frame.crs, "EPSG:4326", always_xy=True)
    xs = np.linspace(frame.x0, frame.x1, 21)
    ys = np.linspace(frame.y0, frame.y1, 21)
    lon, lat = inv.transform(*np.meshgrid(xs, ys))
    dx, dy = (lon.max() - lon.min()) * margin, (lat.max() - lat.min()) * margin
    return lon.min() - dx, lat.min() - dy, lon.max() + dx, lat.max() + dy


def vector(name: str, frame: MapFrame) -> gpd.GeoDataFrame:
    """Natural Earth layer clipped in lon/lat BEFORE projecting (whole continents break in UTM)."""
    shp = next((env.GEODATA / "naturalearth" / name).glob("*.shp"))
    bb = lonlat_bounds(frame)
    g = gpd.read_file(shp, bbox=bb)
    g = g.clip(box(*bb))
    g = g[~g.geometry.is_empty]
    return g.to_crs(frame.crs)


HYDRORIVERS = env.GEODATA / "hydrorivers" / "rivers_kerala.gpkg"


def style(name: str = "parchment") -> dict:
    """Map palette for a basemap style: `parchment` (films 1-2) or `kg` (palette map_kg over map)."""
    P = dict(PALETTE["map"])
    if name == "kg":
        P.update(PALETTE["map_kg"])
    elif name != "parchment":
        raise ValueError(f"unknown basemap style {name!r}")
    return P


def rivers(frame: MapFrame, P: dict | None = None):
    """(geometry, width at 1080p) for the rivers worth drawing at this frame's scale.

    HydroRIVERS (clipped to the Kerala box by fetch_assets.py) where it covers the frame; Natural Earth otherwise.
    Smaller rivers drop out as the frame widens: a 250 km frame shows rivers draining >= 200 km2, a 1,200 km frame
    >= 4,600 km2. Width grows with the log of the drained area, from 0.9 px to palette river_px.
    """
    P = P or PALETTE["map"]
    if not HYDRORIVERS.exists():
        return [(g, P["river_px"]) for g in vector("ne_10m_rivers_lake_centerlines", frame).geometry]
    height_km = (frame.y1 - frame.y0) / 1000
    min_up = 200 * (height_km / 250) ** 2
    bb = lonlat_bounds(frame)
    g = gpd.read_file(HYDRORIVERS, bbox=bb)
    g = g[g.UPLAND_SKM >= min_up].to_crs(frame.crs)
    t = np.clip((np.log10(g.UPLAND_SKM) - np.log10(min_up)) / (np.log10(20000) - np.log10(min_up)), 0, 1)
    return list(zip(g.geometry, 0.9 + (P["river_px"] - 0.9) * t))


def render(frame: MapFrame, out_stem: Path, style_name: str = "parchment") -> Path:
    t0 = time.time()
    P = style(style_name)
    W, H = frame.width, frame.height
    tf = from_bounds(frame.x0, frame.y0, frame.x1, frame.y1, W, H)
    px_m = (frame.x1 - frame.x0) / W

    land = vector("ne_10m_land", frame)
    land_mask = rasterize(((g, 1) for g in land.geometry), out_shape=(H, W), transform=tf, dtype=np.uint8) > 0
    lakes = vector("ne_10m_lakes", frame)
    if len(lakes):
        lake_mask = rasterize(((g, 1) for g in lakes.geometry), out_shape=(H, W), transform=tf, dtype=np.uint8) > 0
        land_mask &= ~lake_mask

    z = np.where(land_mask, np.maximum(dem_for(frame), 0), 0)
    shade = hillshade(z, px_m)

    # Land: hypsometric tint between lowland and highland colours, then soft multiply by hillshade.
    t = np.clip(z / P["highland_m"], 0, 1)[..., None] ** 0.7
    land_rgb = hexrgb(P["land_low"]) * (1 - t) + hexrgb(P["land_high"]) * t
    land_rgb *= (1 - P["shade_strength"]) + P["shade_strength"] * (0.35 + 0.65 * shade)[..., None] / 0.85

    # Sea: shallow over the continental shelf (<200 m), deep beyond 1000 m (Natural Earth bathymetry),
    # edges softened over ~shelf_blur_km.
    def poly_mask(name):
        g = vector(name, frame)
        return rasterize(((x, 1) for x in g.geometry), out_shape=(H, W), transform=tf, dtype=np.uint8)             if len(g) else np.zeros((H, W), np.uint8)
    sigma = P["shelf_blur_km"] * 1000 / px_m
    depth = (0.5 * poly_mask("ne_10m_bathymetry_K_200") + 0.5 * poly_mask("ne_10m_bathymetry_J_1000")).astype(np.float32)
    s = np.clip(ndimage.gaussian_filter(depth, sigma), 0, 1)[..., None]
    sea_rgb = hexrgb(P["sea_shallow"]) * (1 - s) + hexrgb(P["sea_deep"]) * s

    rgb = np.where(land_mask[..., None], land_rgb, sea_rgb)
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))

    # Paper grain so flat areas don't band after compression.
    rng = np.random.default_rng(1757)
    grain = ndimage.gaussian_filter(rng.normal(0, 1, (H, W)), 1.2)
    arr = np.asarray(img).astype(np.float32) + grain[..., None] * P["grain"] * 255
    if P.get("mottle"):  # low-frequency paper mottling (kg style)
        k1 = H / 1080
        small = rng.normal(0, 1, (max(2, H // 16), max(2, W // 16)))
        m = ndimage.gaussian_filter(small, P["mottle_px"] * k1 / 16)
        m = np.array(Image.fromarray(m.astype(np.float32)).resize((W, H), Image.BICUBIC))
        m /= max(1e-6, m.std())
        arr *= (1 + P["mottle"] * m)[..., None]
    img = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    # Vectors: lakes, rivers, coastline (scaled with output size: widths are given for 1080p).
    k = H / 1080
    draw = ImageDraw.Draw(img, "RGBA")

    def to_px(x, y):
        return ((x - frame.x0) / px_m, (frame.y1 - y) / px_m)

    def lines(geom):
        if geom.geom_type == "LineString":
            yield geom
        elif geom.geom_type in ("MultiLineString", "GeometryCollection"):
            for g in geom.geoms:
                yield from lines(g)
        elif geom.geom_type == "Polygon":
            yield geom.exterior
        elif geom.geom_type == "MultiPolygon":
            for g in geom.geoms:
                yield g.exterior

    for g in lakes.geometry:
        for ln in lines(g):
            draw.polygon([to_px(*c) for c in ln.coords], fill=P.get("lake", P["river"]))
    for g, w in rivers(frame, P):
        for ln in lines(g):
            draw.line([to_px(*c) for c in ln.coords], fill=P["river"], width=max(1, round(w * k)), joint="curve")
    coast = Image.new("L", img.size, 0)
    cd = ImageDraw.Draw(coast)
    for g in vector("ne_10m_coastline", frame).geometry:
        for ln in lines(g):
            cd.line([to_px(*c) for c in ln.coords], fill=255, width=max(1, round(P["coast_px"] * k)), joint="curve")
    coast = coast.filter(ImageFilter.GaussianBlur(0.6 * k))
    img.paste(Image.new("RGB", img.size, P["coast"]), mask=coast)

    out_stem.parent.mkdir(parents=True, exist_ok=True)
    png = out_stem.with_suffix(".png")
    img.save(png, optimize=False)
    frame.save(out_stem.with_suffix(".json"))
    print(f"basemap {png} {W}x{H} in {time.time() - t0:.1f}s")
    return png


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--lon", type=float, default=76.25)
    ap.add_argument("--lat", type=float, default=10.6)
    ap.add_argument("--height-km", type=float, default=600)
    ap.add_argument("--width", type=int, default=5760)
    ap.add_argument("--height", type=int, default=3240)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--style", default="parchment", choices=["parchment", "kg"])
    a = ap.parse_args()
    render(MapFrame.around(a.lon, a.lat, a.height_km, a.width, a.height), a.out, a.style)
