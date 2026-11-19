"""X2 environment, forests and water (sim/design/D40-environment.md, D27 phase 5), first cut V0-V2. Phase `physical`, after climate,
plantations and builds; monthly. Off to 1958, shadow from 1959-01. Deterministic (no draws).

Each month (A-EV-*, sim/ENGINES.md):
  plantations  new planted hectares of tea, coffee and rubber since 1959-01 x the forest share, by division and zone (A-EV-1)
  colonies     a lever of colony hectares a month (A-EV-2b: builds.new_land is not read in the first cut)
  encroachment settlers a month = h0 x hunger^a x (1 - enforcement) / (1 - enforcement0), hunger = CPI x population over the opening (A-EV-3, 3b)
  reservoirs   I1's own storage hydro MW opened since 1959 x km2 per MW x the forest share (A-EV-4)
  degradation  toward d0 x forestry real output over the opening x logging_k, recovery tau (A-EV-6)
  Kuttanad     Dec-May salinity S = (1 / mean Jun-Nov rain ratio of Travancore and Cochin)^b x (1 - barrage x cut); puncha factor k (A-EV-7)
  sand         tonnes = the opening rate x construction real output over the opening; riverbed index = cumulative / bed_ref (A-EV-8)
  hazard       landslide_mult = (F_hill,0 / F_hill)^kappa, flood_mult = 1 + phi (1 - F / F0), both exactly 1 at the opening

Links: `landslide`, `flood` (disasters), `kuttanad` (agriculture), `proposals`, `channels`. Not built (D40 section 9): `hydro_silt`,
`timber`, `fisheries`, `land`, `politics`, `infra_sites`, `health`, eviction draws, tribal land, coastal erosion, the real-mode backtest.
"""
from __future__ import annotations

import json
from pathlib import Path

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay
from .. import prices_link
from ...monthly import economy_m as eco

FILE = paths.SIM / "params" / "environment.yaml"
DIVS = ("travancore", "cochin", "malabar", "canara")
ZONES = ("hill", "mid")
TEN = ("reserved", "private")
CROPS = ("tea", "coffee", "rubber")


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "environment", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, path: str):
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


def _get(world, key, who, default=None):
    try:
        v = world.get(key, who)
        return default if v is None else v
    except KeyError:
        return default


def opening(p: dict) -> dict:
    """A-EV-9: cover by division x zone x tenure (km2)."""
    o = p["opening"]
    real = [d for d in DIVS if d != "canara"]
    w = {d: float(o["land_km2"][d]) * float(o["cover_weight"][d]) for d in DIVS}
    target = float(o["cover_share_1959"]) * sum(float(o["land_km2"][d]) for d in real)
    scale = target / sum(w[d] for d in real)
    F = {}
    for d in DIVS:
        tot = w[d] * scale
        for z in ZONES:
            zs = float(o["hill_share"][d]) if z == "hill" else 1.0 - float(o["hill_share"][d])
            for t in TEN:
                ts = float(o["private_share"][d]) if t == "private" else 1.0 - float(o["private_share"][d])
                F[f"{d}|{z}|{t}"] = tot * zs * ts
    return F


def clear(F: dict, d: str, z: str, km2: float, private_first: float) -> float:
    """Take km2 from division d, zone z: `private_first` of it from private cover while any is left, the rest from reserved. Returns what was taken."""
    want = {"private": km2 * private_first, "reserved": km2 * (1.0 - private_first)}
    got = 0.0
    for t in TEN:
        k = f"{d}|{z}|{t}"
        take = min(F[k], want[t])
        F[k] -= take
        got += take
    short = km2 - got
    for t in TEN:                                  # whatever one tenure could not give comes from the other
        k = f"{d}|{z}|{t}"
        take = min(F[k], short)
        F[k] -= take
        short -= take
        got += take
    return got


def div_cover(F: dict, d: str, zone: str | None = None) -> float:
    return sum(v for k, v in F.items() if k.startswith(d + "|") and (zone is None or k.split("|")[1] == zone))


def hazard(F: dict, F0: dict, p: dict) -> dict:
    hz = p["hazard"]
    out = {}
    for d in DIVS:
        h, h0 = div_cover(F, d, "hill"), div_cover(F0, d, "hill")
        c, c0 = div_cover(F, d), div_cover(F0, d)
        out[d] = {"landslide_mult": (h0 / max(h, 1e-9)) ** float(hz["kappa_landslide"]) if h0 > 0 else 1.0,
                  "flood_mult": 1.0 + float(hz["phi_flood"]) * (1.0 - c / c0) if c0 > 0 else 1.0}
    return out


def salinity(mean_ratio: float, p: dict) -> tuple[float, float]:
    k = p["kuttanad"]
    bar = float(k["barrage"])
    S = (1.0 / max(mean_ratio, 0.2)) ** float(k["b"]) * (1.0 - bar * float(k["barrage_cut"]))
    kf = 1.0 - float(k["salt_loss"]) * (S - 1.0) + bar * float(k["barrage_crop_gain"])
    return S, min(float(k["k_max"]), max(float(k["k_min"]), kf))


class Environment(BaseEngine):
    key = "environment"
    cadence = frozenset({"M"})
    phase = "physical"
    after = ("climate", "plantations", "builds")
    reads = ("climate.month", "plantations.area", "population.total", "~econ.year", "~econ_m.sector_month", "~infra.power",
             "~environment.hazard", "~environment.month", "~money.month")    # the last two: so disasters and agriculture find them in the lag (EV01-EV03)
    writes = ("environment.month", "environment.hazard", "environment.year")

    def __init__(self) -> None:
        self.st: dict | None = None

    def _open(self, world, p, tick) -> dict:
        F = opening(p)
        area = _get(world, "plantations.area", self.key, {}) or {}
        ey = _get(world, "~econ.year", self.key, {}) or {}
        rain = {}
        for mo in range(6, 12):                       # the last Jun-Nov from the IMD table (the opening has no World history)
            for d, v in eco.climate_by_division(tick.year - 1, mo).items():
                rain.setdefault(d, []).append(float(v["ratio"]))
        o = p["opening"]
        h0 = float(o["clearing_km2_year"]) * float(o["encroach_share"]) * 100.0 / float(p["encroach"]["ha_per_settler"]) / 12.0
        return {"F": F, "F0": dict(F), "planted0": {c: float((area.get(c) or {}).get("planted_ha", 0.0)) for c in CROPS},
                "planted_prev": {c: float((area.get(c) or {}).get("planted_ha", 0.0)) for c in CROPS},
                "cpi0": prices_link.cpi(world, self.key, tick.year, ey, 1.0), "pop0": float(_get(world, "population.total", self.key, 1.0) or 1.0),
                "h0": h0, "mw0": None, "D": float(p["degradation"]["d0"]), "out0": {}, "sand_cum": 0.0,
                "rain_jn": {d: v for d, v in rain.items()}, "S": 1.0, "k": 1.0, "cleared": {c: 0.0 for c in ("plantation", "colony", "encroachment", "reservoir")},
                "settlers": 0.0, "hist": [], "year_acc": {}}

    def _real_out(self, world, sector: str, cpi_r: float) -> float | None:
        sm = _get(world, "~econ_m.sector_month", self.key, {}) or {}
        v = ((sm.get("sectors") or {}).get(sector) or {}).get("value_lakh")
        return None if v is None else float(v) / max(cpi_r, 1e-9)

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        if tick.label < str(p.get("shadow_from", "1959-01")):
            return Result()
        if self.st is None:
            self.st = self._open(world, p, tick)
        st, F = self.st, self.st["F"]
        pf = float(p["private_first"])
        ey = _get(world, "~econ.year", self.key, {}) or {}
        cpi_r = prices_link.cpi_rel(world, self.key, tick.year, ey, st["cpi0"])      # A-D42-O03: money's CPI from 1959
        cl = {c: 0.0 for c in st["cleared"]}
        # plantations (A-EV-1)
        area = _get(world, "plantations.area", self.key, {}) or {}
        for c in CROPS:
            now = float((area.get(c) or {}).get("planted_ha", st["planted_prev"][c]))
            inc = max(0.0, now - st["planted_prev"][c]) * float(p["from_forest"][c]) / 100.0
            st["planted_prev"][c] = max(now, st["planted_prev"][c])
            for d in DIVS:
                for z in ZONES:
                    zs = float(p["zone_hill"][c]) if z == "hill" else 1.0 - float(p["zone_hill"][c])
                    cl["plantation"] += clear(F, d, z, inc * float(p["crop_div"][c][d]) * zs, pf)
        # colonies (A-EV-2b), Travancore hill
        cl["colony"] += clear(F, "travancore", "hill", float(p["colony_ha_month"]) * float(p["from_forest"]["colony"]) / 100.0, pf)
        # encroachment (A-EV-3)
        en = p["encroach"]
        pop_r = float(_get(world, "population.total", self.key, st["pop0"]) or st["pop0"]) / st["pop0"]
        hunger = cpi_r * pop_r
        h = st["h0"] * hunger ** float(en["a_hunger"]) * (1.0 - float(en["enforcement"])) / max(1e-9, 1.0 - float(en["enforcement0"]))
        st["settlers"] += h
        for d in DIVS:
            cl["encroachment"] += clear(F, d, "hill", h * float(en["dest_share"][d]) * float(en["ha_per_settler"]) / 100.0, 1.0 - float(en["reserved_share"]))
        # reservoirs (A-EV-4)
        pw = _get(world, "~infra.power", self.key, {}) or {}
        mw = float((pw.get("own_mw") or {}).get("hydro_storage", 0.0) or 0.0)
        if st["mw0"] is None:
            st["mw0"] = mw
        dmw = max(0.0, mw - st["mw0"])
        st["mw0"] = max(st["mw0"], mw)
        rs = p["reservoir"]
        if dmw > 0:
            cl["reservoir"] += clear(F, "travancore", "hill", dmw * float(rs["km2_per_mw"]) * float(rs["forest_share"]), 0.0)
        # regrowth and planting (A-EV-5): natural regrowth on abandoned land (rate 0 at the opening); departmental planting is not cover
        # degradation (A-EV-6)
        dg = p["degradation"]
        fo = self._real_out(world, "forestry_mining", cpi_r)
        if fo is not None:
            st["out0"].setdefault("forestry_mining", fo)
            tgt = min(1.0, float(dg["d0"]) * fo / max(st["out0"]["forestry_mining"], 1e-9) * float(dg["logging_k"]))
            st["D"] += (tgt - st["D"]) / (12.0 * float(dg["recover_years"]))
        # sand (A-EV-8)
        sd = p["sand"]
        co = self._real_out(world, "construction_utilities", cpi_r)
        rel = 1.0
        if co is not None:
            st["out0"].setdefault("construction_utilities", co)
            rel = co / max(st["out0"]["construction_utilities"], 1e-9)
        sand = float(sd["t0_year"]) / 12.0 * rel
        st["sand_cum"] += sand
        bed = st["sand_cum"] / float(sd["bed_ref_t"])
        # Kuttanad (A-EV-7)
        clm = _get(world, "climate.month", self.key, {}) or {}
        bd = clm.get("by_div") or {}
        if 6 <= tick.month <= 11:
            if tick.month == 6:
                st["rain_jn"] = {}
            for d in ("travancore", "cochin"):
                r = (bd.get(d) or {}).get("ratio")
                if r is None:
                    r = eco.climate_by_division(tick.year, tick.month)[d]["ratio"]
                st["rain_jn"].setdefault(d, []).append(float(r))
        if tick.month in (12, 1, 2, 3, 4, 5):
            vals = [x for d in ("travancore", "cochin") for x in st["rain_jn"].get(d, [])]
            st["S"], st["k"] = salinity(sum(vals) / len(vals) if vals else 1.0, p)
        else:
            st["S"], st["k"] = 1.0, 1.0
        for c, v in cl.items():
            st["cleared"][c] += v
        loss = sum(cl.values())
        st["hist"] = (st["hist"] + [[loss, h]])[-12:]
        hz = hazard(F, st["F0"], p)
        cover = {d: round(div_cover(F, d), 2) for d in DIVS}
        real_land = sum(float(p["opening"]["land_km2"][d]) for d in DIVS if d != "canara")
        share = sum(cover[d] for d in DIVS if d != "canara") / real_land
        loss12, set12 = sum(x[0] for x in st["hist"]), sum(x[1] for x in st["hist"])
        pq = p["proposals"]
        props = []
        if set12 >= float(pq["settlers_12m"]):
            props.append({"kind": "forest_encroachment", "settlers_12m": round(set12, 0)})
        if st["S"] >= float(pq["salinity"]) and not float(p["kuttanad"]["barrage"]):
            props.append({"kind": "kuttanad_barrage", "salinity": round(st["S"], 3)})
        if bed >= float(pq["riverbed"]):
            props.append({"kind": "sand_regulation", "riverbed_index": round(bed, 3)})
        rec_res = {d: sum(F[f"{d}|{z}|reserved"] for z in ZONES) for d in DIVS}
        rec_tot = sum(rec_res.values())
        recorded = {d: round(float(p["opening"]["recorded_km2"]) * rec_res[d] / rec_tot, 1) if rec_tot else 0.0 for d in DIVS}
        month = {"label": tick.label, "cover_km2": {k: round(v, 2) for k, v in F.items()}, "cover_by_div_km2": cover, "forest_share": round(share, 5),
                 "recorded_km2": recorded, "cleared_month_km2": {c: round(v, 4) for c, v in cl.items()},
                 "cleared_since_1959_km2": {c: round(v, 3) for c, v in st["cleared"].items()}, "settlers_month": round(h, 2),
                 "settlers_since_1959": round(st["settlers"], 1), "degradation": round(st["D"], 5), "kuttanad_salinity": round(st["S"], 4),
                 "puncha_factor": round(st["k"], 5), "sand_t": round(sand, 0), "riverbed_index": round(bed, 5), "proposals": props,
                 "channels": {"forest_share": round(share, 4), "forest_loss_km2_12m": round(loss12, 2), "settlers_12m": round(set12, 0),
                              "kuttanad_salinity": round(st["S"], 3), "sand_t_12m": round(sand * 12, 0)}}
        world.put("environment.month", month, self.key)
        world.put("environment.hazard", {d: {k: round(v, 6) for k, v in x.items()} for d, x in hz.items()}, self.key)
        acc = st["year_acc"]
        for k, v in (("forest_loss_km2", loss), ("settlers", h), ("sand_t", sand)):
            acc[k] = acc.get(k, 0.0) + v
        if tick.month == 12:
            world.put("environment.year", {"year": tick.year, **{k: round(v, 2) for k, v in acc.items()}, "forest_share": round(share, 5),
                                           "cover_by_div_km2": cover, "cleared_since_1959_km2": month["cleared_since_1959_km2"]}, self.key)
            st["year_acc"] = {}
        return Result(indicators={"ev_forest_share": round(share, 4), "ev_loss_km2": round(loss, 3), "ev_settlers": round(h, 1),
                                  "ev_salinity": round(st["S"], 3), "ev_landslide_mult_trv": round(hz["travancore"]["landslide_mult"], 4)},
                      assumptions=["A-EV-1", "A-EV-2b", "A-EV-3", "A-EV-3b", "A-EV-4", "A-EV-6", "A-EV-7", "A-EV-8", "A-EV-9"])

    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        Path(folder).mkdir(parents=True, exist_ok=True)
        (Path(folder) / "environment.json").write_text(json.dumps(self.st, default=float), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "environment.json"
        if f.exists():
            self.st = json.loads(f.read_text(encoding="utf-8"))
