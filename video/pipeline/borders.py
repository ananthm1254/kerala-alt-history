"""Period border overlays from modern taluks, plus the Travancore Lines (Nedumkotta).

    python video/pipeline/borders.py                 # build units, every year in periods.yaml, the Lines, previews
    python video/pipeline/borders.py --no-preview

Reads video/assets/borders/periods.yaml (units, owners per year, edge styles) and video/assets/places.yaml.
Writes, in video/assets/borders/ (small GeoJSON, lon/lat, committed):
    units.geojson               the merged units (simplified ~150 m)
    <year>.geojson              territories (owned units), edges (solid/dashed, with the colour of the drawn side),
                                posts and islands with their owner for that year
    lines_nedumkotta.geojson    the Lines: Krishnankotta, then up the Chalakudy river (HydroRIVERS) to the hills
and preview PNGs in KV_HOME/renders/borders_preview/. Method and licences: periods.yaml header, assets/SOURCES.md.
"""
from __future__ import annotations

import argparse
import warnings
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import yaml
from shapely.geometry import LineString, MultiLineString, Point, mapping, shape
from shapely.ops import linemerge, nearest_points, unary_union

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pipeline import env  # noqa: E402

warnings.filterwarnings("ignore", message="Geometry is in a geographic CRS")

BDIR = env.VIDEO / "assets" / "borders"
CFG = yaml.safe_load((BDIR / "periods.yaml").read_text(encoding="utf-8"))
PLACES = yaml.safe_load((env.VIDEO / "assets" / "places.yaml").read_text(encoding="utf-8"))
PAL = yaml.safe_load((env.VIDEO / "style" / "palette.yaml").read_text(encoding="utf-8"))
GB = env.GEODATA / "geoboundaries"
EPS = 0.0006          # degrees (~60 m): tolerance for "shared" boundaries between taluks
SIMPLIFY = 0.0013     # degrees (~140 m)
MULKI_SOLID_KM = 2.0  # Canara's northern edge counts as "the Mulki river" within this distance of it


# ------------------------------------------------------------------------------------------------ units
def taluks() -> gpd.GeoDataFrame:
    a2 = gpd.read_file(GB / "IND_ADM2_south.gpkg")[["shapeName", "geometry"]].rename(columns={"shapeName": "district"})
    a3 = gpd.read_file(GB / "IND_ADM3_south.gpkg")[["shapeName", "geometry"]].rename(columns={"shapeName": "taluk"})
    pts = a3.copy()
    pts["geometry"] = a3.representative_point()
    j = gpd.sjoin(pts, a2, how="left", predicate="within")
    a3["district"] = j["district"].values
    return a3


def assign(t: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    t = t.copy()
    t["unit"] = "outside"
    seen = set()
    for unit, spec in CFG["units"].items():
        for district, names in spec.items():
            m = t.district == district
            if names != "*":
                m &= t.taluk.isin(names)
                missing = set(names) - set(t[t.district == district].taluk)
                if missing:
                    raise SystemExit(f"{unit}: taluks not found in {district}: {missing}")
            if not m.any():
                raise SystemExit(f"{unit}: nothing matched {district} {names}")
            t.loc[m, "unit"] = unit
            seen.add(unit)
    return t


def build_units() -> dict:
    """Units from taluks, with lakes and backwaters (Natural Earth 10m lakes, e.g. Vembanad) cut out of the fills."""
    t = assign(taluks())
    shp = next((env.GEODATA / "naturalearth" / "ne_10m_lakes").glob("*.shp"))
    lakes = unary_union(list(gpd.read_file(shp, bbox=(72, 7.5, 80.5, 15.5)).geometry))
    units = {u: unary_union(list(g.geometry)).buffer(0) for u, g in t.groupby("unit")}
    return {u: (g.difference(lakes).buffer(0) if u != "outside" else g) for u, g in units.items()}


def shared_edge(a, b):
    """The part of a's boundary that lies along b (within EPS)."""
    e = a.boundary.intersection(b.buffer(EPS))
    if e.is_empty:
        return None
    lines = [g for g in getattr(e, "geoms", [e]) if g.geom_type in ("LineString", "MultiLineString")]
    if not lines:
        return None
    m = unary_union(lines)
    if m.geom_type == "MultiLineString":
        m = linemerge(m)
    return m if m.length > EPS * 3 else None


# ------------------------------------------------------------------------------------------------ years
def resolve(year: int) -> dict:
    ys = CFG["years"]
    y = dict(ys[year])
    if "inherit" in y:
        base = resolve(y["inherit"])
        merged = {**base, **{k: v for k, v in y.items() if k not in ("inherit", "posts_set")}}
        merged["posts"] = {**base.get("posts", {}), **y.get("posts_set", {})}
        return merged
    if "inherit_posts" in y:
        y["posts"] = dict(resolve(y["inherit_posts"])["posts"])
    if "posts_set" in y:
        y["posts"] = {**y.get("posts", {}), **y["posts_set"]}
    return y


def pairkey(a, b):
    return tuple(sorted((a, b)))


def edge_style(a: str, b: str, owners: dict, year_cfg: dict) -> str | None:
    oa, ob = owners.get(a), owners.get(b)
    if oa is None and ob is None:
        return None
    if oa == ob:
        return None
    for f in CFG["fade"]:
        for x, y in ((a, b), (b, a)):
            if owners.get(x) == f["owner"] and y == f["other"] and owners.get(y) is None:
                return None
    if pairkey(a, b) in {pairkey(*p) for p in year_cfg.get("solid", [])}:
        return "solid"
    if pairkey(a, b) in {pairkey(*p) for p in CFG["default_dashed"]}:
        return "dashed"
    return "solid"


def edge_colour(a: str, b: str, owners: dict) -> str:
    """Colour of the side we are following: Travancore's if it is one side, else the drawn side's."""
    oa, ob = owners.get(a), owners.get(b)
    pick = "travancore" if "travancore" in (oa, ob) else (oa or ob)
    return PAL["factions"][pick]["color"]


def mulki_river():
    """HydroRIVERS main stem of the Mulki (Shambhavi), from the reach nearest the OSM point down to the sea."""
    r = gpd.read_file(env.GEODATA / "hydrorivers" / "rivers_kerala.gpkg", bbox=(74.6, 12.9, 75.2, 13.3))
    p = PLACES["rivers"]["Mulki"]
    r = r[r.UPLAND_SKM > 100]
    first = r.iloc[r.distance(Point(p["lon"], p["lat"])).argsort().iloc[0]]
    by_id = r.set_index("HYRIV_ID")
    geoms, cur = [], first.HYRIV_ID
    while cur in by_id.index:
        geoms.append(by_id.loc[cur].geometry)
        cur = by_id.loc[cur].NEXT_DOWN
    m = unary_union(geoms)
    return linemerge(m) if m.geom_type == "MultiLineString" else m


def split_near(line, river, km: float):
    """Split a line into (near the river, elsewhere)."""
    zone = river.buffer(km / 111.0)
    return line.intersection(zone), line.difference(zone)


def nedumkotta() -> LineString:
    """Krishnankotta to the Chalakudy river, then upstream along its main stem into the Anamalai hills."""
    r = gpd.read_file(env.GEODATA / "hydrorivers" / "rivers_kerala.gpkg", bbox=(76.1, 10.0, 77.1, 10.6))
    pc = PLACES["rivers"]["Chalakudy"]
    r = r[r.UPLAND_SKM > 300]  # the OSM point sits beside the river: snap to the main stem, not a side stream
    on = r.iloc[r.distance(Point(pc["lon"], pc["lat"])).argsort().iloc[0]]
    r = gpd.read_file(env.GEODATA / "hydrorivers" / "rivers_kerala.gpkg", bbox=(76.1, 10.0, 77.1, 10.6))
    idx = r.set_index("HYRIV_ID")
    # go down to the Chalakudy's last reach before it joins the Periyar (the next reach drains far more)
    cur = on.HYRIV_ID
    while True:
        nxt = idx.loc[cur].NEXT_DOWN
        if nxt not in idx.index or idx.loc[nxt].UPLAND_SKM > 2.2 * idx.loc[cur].UPLAND_SKM:
            break
        cur = nxt
    # then climb upstream, always taking the tributary that drains most, while above ~25 km2
    up = {}
    for hid, row in idx.iterrows():
        up.setdefault(row.NEXT_DOWN, []).append(hid)
    path = []
    while True:
        path.append(idx.loc[cur].geometry)
        kids = up.get(cur, [])
        if not kids:
            break
        best = max(kids, key=lambda h: idx.loc[h].UPLAND_SKM)
        if idx.loc[best].UPLAND_SKM < 25:
            break
        cur = best
    river = unary_union(path)
    if river.geom_type == "MultiLineString":
        river = linemerge(river)
    if river.geom_type == "MultiLineString":
        river = max(river.geoms, key=lambda g: g.length)
    k = PLACES["places"]["Krishnankotta"]
    kp = Point(k["lon"], k["lat"])
    coords = list(river.coords)
    # orient west -> east, then prepend the run from Krishnankotta to the river's western end
    if coords[0][0] > coords[-1][0]:
        coords = coords[::-1]
    return LineString([kp.coords[0]] + coords).simplify(0.001)


# ------------------------------------------------------------------------------------------------ output
def write_year(year: int, units: dict, adj: dict, mulki) -> dict:
    yc = resolve(year)
    owners = yc.get("owners", {})
    feats = []
    for u, owner in owners.items():
        feats.append({"type": "Feature", "properties": {"kind": "territory", "unit": u, "owner": owner,
                                                        "color": PAL["factions"][owner]["color"]},
                      "geometry": mapping(units[u].simplify(SIMPLIFY))})
    for (a, b), line in adj.items():
        st = edge_style(a, b, owners, yc)
        if not st:
            continue
        col = edge_colour(a, b, owners)
        parts = [(line, st)]
        if pairkey(a, b) == pairkey("canara", "outside") and st == "dashed" and mulki is not None:
            near, far = split_near(line, mulki, MULKI_SOLID_KM)
            parts = [(near, "solid"), (far, "dashed")]
        for geom, s in parts:
            if geom.is_empty:
                continue
            feats.append({"type": "Feature", "properties": {"kind": "edge", "a": a, "b": b, "style": s, "color": col},
                          "geometry": mapping(geom.simplify(SIMPLIFY))})
    for name, owner in yc.get("posts", {}).items():
        p = PLACES["places"][name]
        feats.append({"type": "Feature", "properties": {"kind": "post", "name": name, "owner": owner,
                                                        "color": PAL["factions"][owner]["color"]},
                      "geometry": mapping(Point(p["lon"], p["lat"]))})
    for name, p in PLACES["islands"].items():
        owner = yc.get("islands", {}).get(p["group"], "neutral")
        feats.append({"type": "Feature", "properties": {"kind": "island", "name": name, "group": p["group"],
                                                        "owner": owner, "color": PAL["factions"][owner]["color"]},
                      "geometry": mapping(Point(p["lon"], p["lat"]))})
    fc = {"type": "FeatureCollection", "name": str(year), "features": feats}
    (BDIR / f"{year}.geojson").write_text(json.dumps(fc, separators=(",", ":")), encoding="utf-8")
    return fc


def preview(year: int, fc: dict, lines_geom, out: Path, basemap: Path) -> None:
    """A 1920x1080 check image: basemap, fills at 35%, edges at 80% (dashed where uncertain), posts, the Lines."""
    from PIL import Image, ImageDraw, ImageFont
    from pipeline.geo import MapFrame
    fr = MapFrame.load(basemap.with_suffix(".json"))
    img = Image.open(basemap).convert("RGBA").resize((1920, 1080), Image.LANCZOS)
    sx, sy = 1920 / fr.width, 1080 / fr.height

    def px(lon, lat):
        x, y = fr.to_px(lon, lat)
        return x * sx, y * sy

    def rgba(h, a):
        h = h.lstrip("#")
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4)) + (int(255 * a),)

    fill = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fd = ImageDraw.Draw(fill)
    for f in fc["features"]:
        if f["properties"]["kind"] != "territory":
            continue
        g = shape(f["geometry"])
        for poly in getattr(g, "geoms", [g]):
            fd.polygon([px(*c) for c in poly.exterior.coords], fill=rgba(f["properties"]["color"], 0.35))
            for hole in poly.interiors:
                fd.polygon([px(*c) for c in hole.coords], fill=(0, 0, 0, 0))
    img = Image.alpha_composite(img, fill)
    d = ImageDraw.Draw(img)

    def draw_line(coords, col, dashed, w=2):
        pts = [px(*c) for c in coords]
        if not dashed:
            d.line(pts, fill=col, width=w, joint="curve")
            return
        dash, gap, on, acc = 9.0, 6.0, True, 0.0
        for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
            seg = np.hypot(x1 - x0, y1 - y0)
            t = 0.0
            while t < seg:
                step = min((dash if on else gap) - acc, seg - t)
                if on:
                    a, b = t / seg, (t + step) / seg
                    d.line([(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)],
                           fill=col, width=w)
                t += step
                acc += step
                if acc >= (dash if on else gap) - 1e-9:
                    on, acc = not on, 0.0

    for f in fc["features"]:
        p = f["properties"]
        if p["kind"] == "edge":
            g = shape(f["geometry"])
            for ln in getattr(g, "geoms", [g]):
                if ln.geom_type == "LineString":
                    draw_line(ln.coords, rgba(p["color"], 0.8), p["style"] == "dashed")
    draw_line(lines_geom.coords, (40, 30, 20, 255), False, 4)
    try:
        font = ImageFont.truetype(str(env.KV_HOME / "assets" / "fonts" / "EBGaramond[wght].ttf"), 20)
        big = ImageFont.truetype(str(env.KV_HOME / "assets" / "fonts" / "Cinzel[wght].ttf"), 44)
    except OSError:
        font = big = ImageFont.load_default()
    for f in fc["features"]:
        p = f["properties"]
        if p["kind"] in ("post", "island"):
            x, y = px(*f["geometry"]["coordinates"])
            r = 7 if p["kind"] == "post" else 5
            d.ellipse([x - r, y - r, x + r, y + r], fill=rgba(p["color"], 1), outline=(250, 245, 235, 255), width=2)
            if p["kind"] == "post":
                d.text((x + 10, y - 12), p["name"], font=font, fill=(40, 34, 28, 255))
    d.rectangle([20, 18, 230, 84], fill=(30, 26, 20, 220))
    d.text((40, 22), str(year), font=big, fill=(242, 235, 221, 255))
    out.parent.mkdir(parents=True, exist_ok=True)
    img.convert("RGB").save(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-preview", action="store_true")
    a = ap.parse_args()
    BDIR.mkdir(parents=True, exist_ok=True)
    units = build_units()
    names = list(units)
    adj = {}
    for i, u in enumerate(names):
        for v in names[i + 1:]:
            if units[u].buffer(EPS).intersects(units[v]):
                e = shared_edge(units[u], units[v])
                if e is not None:
                    adj[(u, v)] = e
    print("adjacent pairs:", ", ".join(f"{u}-{v}" for u, v in adj))
    feats = [{"type": "Feature", "properties": {"unit": u}, "geometry": mapping(g.simplify(SIMPLIFY))}
             for u, g in units.items() if u != "outside"]
    (BDIR / "units.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats},
                                                   separators=(",", ":")), encoding="utf-8")
    try:
        mulki = mulki_river()
    except Exception as ex:  # noqa: BLE001
        print("Mulki river not found:", ex)
        mulki = None
    lines_geom = nedumkotta()
    (BDIR / "lines_nedumkotta.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"name": "Nedumkotta (Travancore Lines)",
                                           "note": "Krishnankotta, then the Chalakudy river (HydroRIVERS) upstream; "
                                                   "approximate trace (timeline/1775.md)"},
         "geometry": mapping(lines_geom)}]}), encoding="utf-8")
    print(f"Lines: {len(lines_geom.coords)} points, east end {lines_geom.coords[-1]}")
    fcs = {y: write_year(y, units, adj, mulki) for y in CFG["years"]}
    print("years:", ", ".join(map(str, fcs)))
    if not a.no_preview:
        from pipeline.basemap import render
        from pipeline.geo import MapFrame
        bm = env.RENDERS / "borders_preview" / "kerala_wide"
        if not bm.with_suffix(".png").exists():
            render(MapFrame.around(75.6, 10.6, 640), bm)
        for y, fc in fcs.items():
            preview(y, fc, lines_geom, env.RENDERS / "borders_preview" / f"{y}.png", bm.with_suffix(".png"))
        print("previews in", env.RENDERS / "borders_preview")


if __name__ == "__main__":
    main()
