"""Per-year atlas data from the approved World runs: seats (schematic polygons), members, taluk demography, towns.

    python atlas/build/years.py                  # (KV_HOME venv) every approved year; run after atlas/build/geo.py
    python atlas/build/years.py --scenarios      # also the "what-if" delimitations (not canon)

Reads, for each year Y, the approved run `sim/runs/world-Y-*/world_approved` (an amended run `-amN-` wins):
politics/seats.csv (the seats, their taluks and mix), politics/state.json (members, parties), politics/politicians.csv,
politics/local_bodies/figures.csv (from 1959) and the engine's geography (`geography.at(Y)`, taluk weights).
Nothing is recomputed that an engine already produced: taluk figures are the seat (or local-body) figures rolled up.

Seat polygons are SCHEMATIC. The engine assigns each seat a population share of one or more taluks, cut "like a cake"
in census-code order (north to south); the shapes here cut each taluk polygon into latitude bands holding those shares,
weighted by a terrain proxy for population (lowland > highland). Assignment exact, shapes illustrative (A-AT-2).
"""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
import unicodedata
import warnings
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import shapely
import yaml
from shapely.geometry import box
from shapely.ops import unary_union

warnings.filterwarnings("ignore")
HERE = Path(__file__).resolve().parent
ATLAS = HERE.parent
REPO = ATLAS.parent
OUT = ATLAS / "data"
RUNS = REPO / "sim" / "runs"
sys.path.insert(0, str(REPO / "sim"))
sys.path.insert(0, str(REPO / "video"))
from kerala_sim.politics import geography  # noqa: E402
from pipeline import env  # noqa: E402

FIRST_YEAR = 1951
COMMUNITIES = ("savarna", "avarna", "bonded", "christian", "muslim")      # kerala_sim.politics.params
CLASSES = ("owner", "tenant", "labourer", "worker", "middle", "business")
SEAT_COLS = ("population", "urban", "hindu", "sc", "muslim", "christian", "other_rel", "literacy", "malayalam")


# ------------------------------------------------------------------------------------------------ runs
def approved_runs() -> dict[int, Path]:
    out = {}
    for p in sorted(RUNS.glob("world-*/world_approved")):
        m = re.match(r"world-(\d{4})-\d{2}_(\d{4})-\d{2}", p.parent.name)
        if not m or m.group(1) != m.group(2):
            continue
        y = int(m.group(2))
        if y < FIRST_YEAR:
            continue
        am = re.search(r"-am(\d+)-", p.parent.name)
        rank = (int(am.group(1)) if am else 0, p.parent.stat().st_mtime)
        if y not in out or rank > out[y][0]:
            out[y] = (rank, p)
    return {y: p for y, (_, p) in sorted(out.items())}


# ------------------------------------------------------------------------------------------------ seat geometry
def weight_grid(taluks: gpd.GeoDataFrame, step: float = 0.004) -> dict:
    """Sample points inside each taluk with a terrain weight (people live low: 1 / (1 + (z/350 m)^2))."""
    d = np.load(env.KV_HOME / "renders" / "atlas_dem.npz")
    z, (a, b, c, dd, e, f) = d["z"], d["transform"]
    grid = {}
    for _, t in taluks.iterrows():
        x0, y0, x1, y1 = t.geometry.bounds
        xs, ys = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step))
        xs, ys = xs.ravel(), ys.ravel()
        inside = shapely.contains_xy(t.geometry, xs, ys)
        xs, ys = xs[inside], ys[inside]
        if len(xs) < 20:
            xs, ys = np.array([t.geometry.representative_point().x]), np.array([t.geometry.representative_point().y])
        mx = np.radians(xs) * 6378137
        my = np.log(np.tan(np.pi / 4 + np.radians(ys) / 2)) * 6378137
        col = np.clip(((mx - c) / a).astype(int), 0, z.shape[1] - 1)
        row = np.clip(((my - f) / e).astype(int), 0, z.shape[0] - 1)
        el = np.clip(z[row, col], 0, None)
        w = 1 / (1 + (el / 350) ** 2)
        grid[t.taluk_id] = (ys, w)
    return grid


def seat_shares(seats: pd.DataFrame, gmap) -> dict[str, list]:
    """Rebuild the engine's cake cut: for each taluk, the seats holding it, north to south, with their share of it."""
    t = gmap.taluks.copy()
    t["taluk_id"] = t.taluk_id.astype(str)
    divpop = seats.groupby("division").population.sum()
    t["pop"] = t.division.map(divpop) * t.weight
    pop = dict(zip(t.taluk_id, t["pop"]))
    unit_of = {r.taluk_id: (r.division, int(r.district_2011)) for r in t.itertuples()}
    seats = seats.copy()
    seats["tl"] = seats.taluks.astype(str).str.split(",")
    seats["unit"] = list(zip(seats.division, seats.district_2011.astype(int)))
    shares: dict[str, list] = {tid: [] for tid in t.taluk_id}
    for unit, ss in seats.groupby("unit"):
        order = sorted([tid for tid in t.taluk_id if unit_of[tid] == unit])
        pos = {tid: i for i, tid in enumerate(order)}
        rows = []
        for r in ss.itertuples():
            own = [x for x in r.tl if x in pos]
            orphans = [x for x in r.tl if x not in pos]
            for o in orphans:                      # a 0-seat unit folded into this seat: whole taluk
                shares[o].append((r.name, 1.0))
            rows.append((min(pos[x] for x in own), max(pos[x] for x in own), r.seat, r.name,
                         r.population - sum(pop[o] for o in orphans)))
        rows.sort()
        unit_pop = sum(pop[x] for x in order)
        scale = unit_pop / max(sum(x[4] for x in rows), 1e-9)
        left = {x: pop[x] for x in order}
        i = 0
        for _, _, _, name, sp in rows:
            q = sp * scale
            while q > 1e-6 and i < len(order):
                tid = order[i]
                take = min(left[tid], q)
                shares[tid].append((name, take / pop[tid]))
                left[tid] -= take
                q -= take
                if left[tid] <= 1e-6:
                    i += 1
    # merge repeated seat entries and renormalise each taluk to 1
    out = {}
    for tid, lst in shares.items():
        agg: dict[str, float] = {}
        for n, f in lst:
            agg[n] = agg.get(n, 0) + f
        tot = sum(agg.values()) or 1
        out[tid] = [(n, f / tot) for n, f in agg.items()]
    return out


def cut_seats(taluks: gpd.GeoDataFrame, shares: dict, grid: dict) -> gpd.GeoDataFrame:
    pieces = []
    geom = dict(zip(taluks.taluk_id, taluks.geometry))
    for tid, lst in shares.items():
        g = geom[tid]
        if len(lst) == 1:
            pieces.append((lst[0][0], tid, lst[0][1], g))
            continue
        ys, w = grid[tid]
        o = np.argsort(-ys)
        ys, w = ys[o], np.cumsum(w[o]) / w.sum()
        x0, y0, x1, y1 = g.bounds
        top, acc = y1 + 0.01, 0.0
        for k, (name, f) in enumerate(lst):
            acc += f
            bot = y0 - 0.01 if k == len(lst) - 1 else float(np.interp(acc, w, ys))
            piece = g.intersection(box(x0 - 0.01, bot, x1 + 0.01, top))
            top = bot
            if not piece.is_empty:
                pieces.append((name, tid, f, piece))
    df = gpd.GeoDataFrame(pieces, columns=["name", "taluk_id", "share", "geometry"], crs=4326)
    s = df.dissolve(by="name", as_index=False)[["name", "geometry"]]
    s["geometry"] = s.geometry.make_valid()
    lp = s.to_crs(32643).geometry.apply(lambda g: max(getattr(g, "geoms", [g]), key=lambda x: x.area)
                                        .representative_point())
    lp = gpd.GeoSeries(lp, crs=32643).to_crs(4326)
    s["lx"], s["ly"] = lp.x.round(4), lp.y.round(4)
    return s


# ------------------------------------------------------------------------------------------------ figures
def rnd(v, nd=4):
    if v is None or (isinstance(v, float) and not math.isfinite(v)):
        return None
    return round(float(v), nd)


def taluk_figures(seats: pd.DataFrame, shares: dict, gmap, area: dict) -> dict:
    t = gmap.taluks.copy()
    t["taluk_id"] = t.taluk_id.astype(str)
    divpop = seats.groupby("division").population.sum()
    by = seats.set_index("name")
    out = {}
    for r in t.itertuples():
        p = float(divpop.get(r.division, 0) * r.weight)
        lst = [(n, f) for n, f in shares.get(r.taluk_id, []) if n in by.index]
        tot = sum(f for _, f in lst) or 1
        fig = {"population": round(p), "density": rnd(p / area[r.taluk_id], 1) if area.get(r.taluk_id) else None}
        for c in ("urban", "hindu", "sc", "muslim", "christian", "other_rel", "literacy", "malayalam"):
            fig[c] = rnd(sum(by.at[n, c] * f for n, f in lst) / tot) if lst else rnd(getattr(r, c, None))
        fig["language"] = r.other_language if isinstance(r.other_language, str) and r.other_language else "malayalam"
        out[r.taluk_id] = fig
    return out


def local_body_figures(run: Path, fig: dict) -> bool:
    f = run / "politics" / "local_bodies" / "figures.csv"
    if not f.exists():
        return False
    lb = pd.read_csv(f)
    bodies = pd.read_csv(REPO / "sim" / "data" / "local_bodies" / "bodies_1961.csv", dtype={"taluk_id": str})
    lb = lb.merge(bodies[["body_id", "taluk_id", "name", "kind", "urban_class"]], on="body_id", how="left")
    for tid, g in lb.groupby("taluk_id"):
        if tid not in fig:
            continue
        pop = g["pop"].sum()
        d = fig[tid]
        d["lb_pop"] = round(pop)
        d["income_head"] = rnd((g.income_head * g["pop"]).sum() / pop, 2)
        d["sex_ratio"] = rnd(1000 * g.female.sum() / max(pop - g.female.sum(), 1), 0)
        d["hh_size"] = rnd(pop / g.households.sum(), 2)
        d["age_0_14"], d["age_15_59"], d["age_60p"] = (rnd(g[f"band{k}"].sum() / pop) for k in range(3))
        for k, c in enumerate(COMMUNITIES):
            d[f"comm_{c}"] = rnd(g[f"pop_c{k}"].sum() / pop)
        for k, c in enumerate(("rural", "town", "city")):
            d[f"settle_{c}"] = rnd(g[f"pop_u{k}"].sum() / pop)
        for k, c in enumerate(CLASSES):
            d[f"class_{c}"] = rnd((g[f"class_mix{k}"] * g["pop"]).sum() / pop)
        tags = g.groupby("tag")["pop"].sum().sort_values(ascending=False)
        d["econ_base"] = str(tags.index[0]) if len(tags) else None
        d["econ_mix"] = {str(k): rnd(v / pop, 3) for k, v in tags.head(4).items()}
        d["bodies"] = int(len(g))
    return True


# ------------------------------------------------------------------------------------------------ towns
def norm(s: str) -> str:
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z]", "", s)


TOWN_ALIASES = {  # 1951 census spelling -> a name GeoNames or places.yaml knows (searched in order)
    "Trivandrum": ["Thiruvananthapuram"], "Alleppey": ["Alappuzha"], "Quilon": ["Kollam"], "Trichur": ["Thrissur"],
    "Kozhikode": ["Calicut", "Kozhikode"], "Palghat": ["Palakkad"], "Cannanore": ["Kannur"], "Tellicherry": ["Thalassery"],
    "Badagara": ["Vatakara", "Vadakara"], "Udipi": ["Udupi"], "Coondapur": ["Kundapura", "Kundapur"],
    "Hosdrug": ["Kanhangad", "Hosdurg"], "Alwaye": ["Aluva"], "Parur": ["North Paravur", "Paravur"],
    "Chalakkudi": ["Chalakudy", "Chalakkudy"], "Cranganur": ["Kodungallur"], "Shenkotta": ["Shenkottai", "Sengottai"],
    "Adur": ["Adoor"], "Ampalapuzha": ["Ambalappuzha"], "Harippad": ["Haripad"], "Sherthalla": ["Cherthala"],
    "Changanachery": ["Changanacherry", "Changanassery"], "Palai": ["Pala"], "Chirayinkil": ["Chirayinkeezhu"],
    "Irinjalakkuda": ["Irinjalakuda"], "Perumpavur": ["Perumbavoor"], "Ottapalam": ["Ottappalam"],
    "Panthalayini": ["Koyilandy", "Quilandy"], "Kannyakumari": ["Kanniyakumari", "Kanyakumari"],
    "Chittur-Thathamangalam": ["Chittur"], "Karunagapally": ["Karunagappally"], "Kanjirappalli": ["Kanjirappally"],
    "Erattupettah": ["Erattupetta"], "Thalayolapparampu": ["Thalayolaparambu"], "Piravam": ["Piravom"],
    "Kozhencherry": ["Kozhenchery"], "Oachira": ["Ochira"], "Samburvadakara": ["Sambavar Vadakarai"],
    "Kuzhithura": ["Kuzhithurai"], "Tiruvattar": ["Thiruvattar"], "Aramboly": ["Aralvaimozhi", "Aramboli"],
    "Mattancheri": ["Mattancherry"], "Tirukandayur": ["Tirur"], "Fort Cochin": ["Fort Kochi"],
    "Ernakulam": ["Ernakulam", "Kochi"], "Bantval": ["Bantwal"], "Karkal": ["Karkala"], "Thiruvithamkode": ["Thiruvithancode"],
    "Kadiapattanam": ["Kadiapatnam"], "Iraniel": ["Eraniel"], "Ooruttumbalam": ["Ooruttambalam"],
    "Achamputhur": ["Achampudur"], "Eruthempadi": ["Eruthenpathy"], "Azhikkode": ["Azhikode"],
    "Thrippunithura": ["Tripunithura", "Thrippunithura"], "Suchindram": ["Suchindrum", "Suchindram"],
}


def geonames(kingdom) -> pd.DataFrame:
    cols = ["id", "name", "ascii", "alt", "lat", "lon", "fclass", "fcode", "cc", "cc2", "a1", "a2", "a3", "a4", "pop"]
    g = pd.read_csv(env.GEODATA / "geonames" / "IN.txt", sep="\t", header=None, usecols=range(15), names=cols,
                    dtype=str, quoting=3, keep_default_na=False)
    g = g[g.fclass == "P"].copy()
    g["lat"], g["lon"], g["pop"] = g.lat.astype(float), g.lon.astype(float), pd.to_numeric(g["pop"], errors="coerce").fillna(0)
    g = g[(g.lon > 74.3) & (g.lon < 78.0) & (g.lat > 7.9) & (g.lat < 14.2)]
    zone = kingdom.buffer(0.03)
    g = g[shapely.contains_xy(zone, g.lon.values, g.lat.values)]
    rank = {"PPLA": 0, "PPLA2": 1, "PPLA3": 2, "PPLA4": 3, "PPL": 4}
    g["rank"] = g.fcode.map(rank).fillna(5)
    idx: dict[str, list] = {}
    for r in g.itertuples():
        keys = {norm(r.name), norm(r.ascii)} | {norm(a) for a in r.alt.split(",") if a and len(a) < 40}
        for k in keys:
            if k:
                idx.setdefault(k, []).append(r)
    return idx


def build_towns(kingdom, taluks) -> gpd.GeoDataFrame:
    tw = pd.read_csv(REPO / "sim" / "data" / "manual" / "towns_1951.csv")
    places = yaml.safe_load((REPO / "video" / "assets" / "places.yaml").read_text(encoding="utf-8"))["places"]
    pl = {norm(k): v for k, v in places.items() if isinstance(v, dict) and "lon" in v}
    idx = geonames(kingdom)
    rows, miss, fuzzy = [], [], []
    fixed = pd.read_csv(HERE / "town_coords.csv").set_index("town")
    for r in tw.itertuples():
        hit = None
        if r.town in fixed.index:          # hand-checked coordinates (or a deliberate skip)
            fx = fixed.loc[r.town]
            if pd.isna(fx.lon):
                miss.append(r.town)
                continue
            hit = (float(fx.lon), float(fx.lat), fx.src)
        for cand in ([] if hit else [r.town] + TOWN_ALIASES.get(r.town, [])):
            k = norm(cand)
            if k in pl:
                hit = (pl[k]["lon"], pl[k]["lat"], "places.yaml")
                break
            if k in idx:
                best = sorted(idx[k], key=lambda x: (x.rank, -x.pop))[0]
                hit = (best.lon, best.lat, f"geonames {best.id}")
                break
        if hit is None:      # fuzzy fallback on GeoNames spellings (printed for review)
            import difflib
            for cand in [r.town] + TOWN_ALIASES.get(r.town, []):
                close = difflib.get_close_matches(norm(cand), list(idx), n=1, cutoff=0.8)
                if close:
                    best = sorted(idx[close[0]], key=lambda x: (x.rank, -x.pop))[0]
                    hit = (best.lon, best.lat, f"geonames {best.id} (fuzzy: {best.name})")
                    fuzzy.append(f"{r.town}->{best.name}")
                    break
        if hit is None:
            miss.append(r.town)
            continue
        rows.append({"name": r.town, "pop1951": int(r.population), "status": r.status, "src": hit[2],
                     "geometry": shapely.Point(hit[0], hit[1])})
    if fuzzy:
        print(f"  towns matched fuzzily ({len(fuzzy)}): {', '.join(fuzzy)}")
    if miss:
        print(f"  towns without coordinates ({len(miss)}): {', '.join(miss)}")
    g = gpd.GeoDataFrame(rows, crs=4326)
    j = gpd.sjoin(g, taluks[["taluk_id", "division", "geometry"]], how="left", predicate="within")
    g["taluk_id"] = j.groupby(level=0).taluk_id.first()
    g["division"] = j.groupby(level=0).division.first()
    g["capital"] = g.name == "Trivandrum"
    # wiki page, where one exists
    wiki = {norm(p.stem): p.stem for p in (REPO / "wiki" / "places").glob("*.md")}
    g["wiki"] = [wiki.get(norm(n)) or next((wiki[norm(a)] for a in TOWN_ALIASES.get(n, []) if norm(a) in wiki), None)
                 for n in g.name]
    return g


# ------------------------------------------------------------------------------------------------ main
def map_signature(seats: pd.DataFrame) -> str:
    return "|".join(f"{n}:{t}" for n, t in zip(seats.name, seats.taluks.astype(str)))


def build(scenarios: bool = False):
    taluks = gpd.read_file(OUT / "taluks.geojson")
    taluks["taluk_id"] = taluks.taluk_id.astype(str)
    kt = taluks[taluks.taluk_id != "mahe"]
    kingdom = unary_union(list(kt.geometry))
    area = dict(zip(taluks.taluk_id, taluks.area_km2))
    grid = weight_grid(kt)
    runs = approved_runs()
    print("approved runs:", {y: p.parent.name for y, p in runs.items()})
    (OUT / "years").mkdir(exist_ok=True)
    (OUT / "seatmaps").mkdir(exist_ok=True)
    towns = build_towns(kingdom, taluks)
    maps: dict[str, str] = {}
    index = {"years": [], "maps": [], "scenarios": []}
    for y, run in runs.items():
        seats = pd.read_csv(run / "politics" / "seats.csv")
        gmap = geography.at(y)
        sig = map_signature(seats)
        shares = seat_shares(seats, gmap)
        if sig not in maps:
            mid = f"map-{y}"
            maps[sig] = mid
            sg = cut_seats(kt, shares, grid)
            meta = seats.set_index("name")
            sg["seat"] = sg.name.map(meta.seat).astype(int)
            sg["division"] = sg.name.map(meta.division)
            sg["reserved"] = sg.name.map(meta.reserved).fillna("")
            sg["geometry"] = sg.geometry.apply(lambda g: shapely.set_precision(g, 1e-5))
            (OUT / "seatmaps" / f"{mid}.geojson").write_text(sg.to_json(drop_id=True, separators=(",", ":")), encoding="utf-8")
            index["maps"].append({"id": mid, "first_year": y, "seats": len(seats), "canon": True,
                                  "label": f"Seat map in force {y}" if y > FIRST_YEAR else "1951-census seat map"})
            print(f"  {mid}: {len(sg)} seat polygons")
        mid = maps[sig]
        st = json.loads((run / "politics" / "state.json").read_text(encoding="utf-8"))
        pols = pd.read_csv(run / "politics" / "politicians.csv", dtype=str).set_index("pid")
        parties = {p["key"]: {"name": p["name"], "short": p.get("short", p["key"]), "color": p.get("color", "#888")}
                   for p in st["parties"]}
        parties.setdefault("independent", {"name": "Independent", "short": "IND", "color": "#9a9a9a"})
        sv = {}
        for r in seats.itertuples():
            mem = st.get("members", {}).get(r.name) or {}
            pid = mem.get("pid")
            sv[r.name] = {"seat": int(r.seat), "division": r.division, "reserved": r.reserved if isinstance(r.reserved, str) else "",
                          "party": mem.get("party"), "member": pols.at[pid, "name"] if pid in pols.index else None,
                          "community": mem.get("community"), "taluk_main": r.taluk_main, "taluks": str(r.taluks),
                          **{c: rnd(getattr(r, c), 4 if c != "population" else 0) for c in SEAT_COLS}}
        fig = taluk_figures(seats, shares, gmap, area)
        # A-AT-3: the seat/taluk literacy column is the 2011 pattern (A-PO-G1); scale it to the year's simulated adult
        # literacy (society engine) so the kingdom mean matches, keeping the spread between taluks.
        lit_sim = json.loads((run / "society" / "society.json").read_text(encoding="utf-8")).get("literacy", {}).get(str(y))
        lit_k = None
        if lit_sim:
            p = np.array([f["population"] for f in fig.values()], float)
            l = np.array([f["literacy"] or 0 for f in fig.values()], float)
            lit_k = lit_sim / ((p * l).sum() / p.sum())
            for f in fig.values():
                f["literacy"] = rnd(min((f["literacy"] or 0) * lit_k, 0.99))
            for v in sv.values():
                v["literacy"] = rnd(min((v["literacy"] or 0) * lit_k, 0.99))
        has_lb = local_body_figures(run, fig)
        divs = {}
        for d, g in seats.groupby("division"):
            p = g.population.sum()
            divs[d] = {"population": round(p), **{c: rnd((g[c] * g.population).sum() / p) for c in
                                                  ("urban", "hindu", "sc", "muslim", "christian", "literacy")}}
        tw = {}
        if has_lb:
            lb = pd.read_csv(run / "politics" / "local_bodies" / "figures.csv")
            bodies = pd.read_csv(REPO / "sim" / "data" / "local_bodies" / "bodies_1961.csv")
            lb = lb.merge(bodies[["body_id", "name", "kind"]], on="body_id")
            lb = lb[lb.kind != "panchayat"].groupby("name")["pop"].sum()
            tw = {n: round(float(lb[n])) for n in towns.name if n in lb.index}
        gov = st.get("gov") if isinstance(st.get("gov"), dict) else {}
        doc = {"year": y, "run": run.parent.name, "map": mid, "last_election": st.get("last_election"),
               "government": {"parties": gov.get("parties", []), "type": gov.get("type"), "seats": gov.get("seats")},
               "literacy_adult": rnd(lit_sim), "literacy_scale": rnd(lit_k),
               "parties": parties, "seats": sv, "taluks": fig, "divisions": divs, "towns": tw, "local_bodies": has_lb}
        (OUT / "years" / f"{y}.json").write_text(json.dumps(doc, separators=(",", ":"), default=str), encoding="utf-8")
        index["years"].append({"year": y, "map": mid, "local_bodies": has_lb, "run": run.parent.name})
        print(f"  {y}: {len(sv)} seats, {len(fig)} taluks, local bodies {has_lb}, towns with sim pop {len(tw)}")
    towns["geometry"] = towns.geometry.apply(lambda g: shapely.set_precision(g, 1e-5))
    (OUT / "towns.geojson").write_text(towns.to_json(drop_id=True, separators=(",", ":")), encoding="utf-8")
    if scenarios:
        index["scenarios"] = build_scenarios(kt, grid, runs)
    (OUT / "index.json").write_text(json.dumps(index, indent=1), encoding="utf-8")
    print("done")


SCENARIOS = [  # what-if delimitations on the latest approved year's population: NOT canon
    {"id": "whatif-160", "label": "What-if: 160 seats redrawn on current population", "seats": 160},
    {"id": "whatif-200", "label": "What-if: a 200-seat House", "seats": 200},
    {"id": "whatif-120", "label": "What-if: a 120-seat House", "seats": 120},
    {"id": "whatif-mmp", "label": "What-if: mixed-member (60% constituencies)", "seats": 160, "constituency_share": 0.6},
]


def build_scenarios(kt, grid, runs) -> list:
    y = max(runs)
    seats_now = pd.read_csv(runs[y] / "politics" / "seats.csv")
    gmap = geography.at(y)
    div_pop = seats_now.groupby("division").population.sum().to_dict()
    out = []
    for sc in SCENARIOS:
        s = geography.delimit(gmap, div_pop, seats=sc["seats"], seed=0, prev=seats_now,
                              constituency_share=sc.get("constituency_share", 1.0))
        shares = seat_shares(s, gmap)
        sg = cut_seats(kt, shares, grid)
        meta = s.set_index("name")
        sg["seat"] = sg.name.map(meta.seat).astype(int)
        sg["division"] = sg.name.map(meta.division)
        sg["reserved"] = sg.name.map(meta.reserved).fillna("")
        for c in SEAT_COLS:
            sg[c] = sg.name.map(meta[c]).astype(float).round(4)
        sg["geometry"] = sg.geometry.apply(lambda g: shapely.set_precision(g, 1e-5))
        (OUT / "seatmaps" / f"{sc['id']}.geojson").write_text(sg.to_json(drop_id=True, separators=(",", ":")), encoding="utf-8")
        q = s.population.mean()
        out.append({"id": sc["id"], "label": sc["label"], "seats": len(s), "canon": False, "base_year": y,
                    "quota": round(q), "max_dev": rnd((s.population / q - 1).abs().max(), 3)})
        print(f"  {sc['id']}: {len(s)} seats")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scenarios", action="store_true")
    a = ap.parse_args()
    build(a.scenarios)
