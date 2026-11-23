"""crop_core: the crop and commodity layer (collab/core-v3/CROP-LAYER.md; V3-62 to V3-65). Runs after world_boundary, before production.

rice        the real crop of each agricultural year (lever rice.crop_real, dated from Y-07, relative to 1961-62) is put on its own harvest
            months: each season's rain index x f(Y), f(Y) = crop_real(Y) / sum_s share_s rain_idx(Y, s), so the model's weather is divided out
            and the year's total is the real crop; mundakan of Y is harvested Nov-Feb, puncha of Y in Mar-Apr of Y+1. 0 = the rain alone.
food        the sector profile is (1 - ps) x other_food + ps x sum_s w_s x idx_s, ps = crop.paddy_share (value share of rice).
plantations the legacy vintage CropModels (rubber, tea, coffee) cached from the approved World at 1961-12, stepped monthly at the growers' real
            relative price rel0 x world price x E / (CPI / CPI_ref); sector index = value-weighted tonnes over 1961-12 tonnes; pepper and
            cardamom stay at their cutover weight (crop.spice_idx).
coconut     planted area vintages, bearing after crop.coconut.bearing_lag years, yield trend crop.coconut.yield_growth, new planting at the
            base rate x the real nut price ^ elasticity; index steps each January.
Writes m["season_crop"] (the rice_food season factor, the plain December = cal season0_rice) and m["crop_volume"] (plantations and coconut_coir
volume indices, 1.0 at the cutover) for production_core; with crop.on the three sectors' capacity is held (market_trade)."""
from __future__ import annotations

import copy
import pickle
from pathlib import Path

import numpy as np

from . import kits
from kerala_sim.world.kits import vintage
from .cuts import DEFAULT, cache
from .cuts import world as world_at

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "plantations_1961.pkl"
SHARES = np.array([0.40, 0.45, 0.15])                   # kits.CROPS: virippu, mundakan, puncha
# round 6 coconut area (ha), 1955-56 .. 1961-62 (DES Compendium 2023): the vintage seed, extrapolated back at the 1955-61 rate
COCONUT_AREA = {1955: 447952, 1956: 459733, 1957: 463282, 1958: 475690, 1959: 492550, 1960: 500769, 1961: 504829}
PL_CROPS = ("rubber", "tea", "coffee")
PL_CHANNEL = {"rubber": "rubber", "tea": "tea", "coffee": "pepper"}     # world_boundary.GROUP_CHANNELS: coffee rides on pepper
SPICE_LINES = ("pepper", "cardamom")


def load_plantations(cut: str = DEFAULT) -> dict:
    path = cache("plantations", cut, CACHE, year_only=True)               # V3-73: keyed by the cut
    if not path.is_file():
        w = world_at(cut)
        p = w.by_key["plantations"]
        o = w.get("plantations.output", "v3")
        d = {"models": p.models, "unit_value": dict(p.unit_value), "tonnes": dict(o["tonnes"]), "rel": dict(o["rel_price"]), "label": p.last}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(d, protocol=4))
    return pickle.loads(path.read_bytes())


def coconut_seed(first: int = 1930) -> dict:
    """Planted area by year of planting (ha, real Kerala basis), so that the cumulative area matches the round 6 series 1955-61."""
    g = (COCONUT_AREA[1961] / COCONUT_AREA[1955]) ** (1.0 / 6.0) - 1.0
    tot = {y: COCONUT_AREA[1955] / (1.0 + g) ** (1955 - y) for y in range(first, 1955)}
    tot.update(COCONUT_AREA)
    plant = {first: tot[first]}
    for y in range(first + 1, 1962):
        plant[y] = max(tot[y] - tot[y - 1], 0.0)
    return plant


class CropCore:
    name = "crop_core"

    def calibrate(self, sim) -> None:
        s, cal, h = sim.state, sim.state.cal, sim.state.hist
        self.on = float(sim.L("crop.on", sim.cut)) > 0
        cal["crop_on"] = self.on
        if not self.on:
            return
        ps = float(sim.L("crop.paddy_share", sim.cut))
        cal["season0_rice"] = float(self.profile(11, np.ones(3), ps, 1.0))     # December of the plain profile at this paddy share
        # ---- plantations
        d = load_plantations(sim.cut)
        self.pl = {c: copy.deepcopy(d["models"][c]) for c in PL_CROPS}
        self.pl_uv = d["unit_value"]
        self.pl_rel0 = d["rel"]
        lines = s.marks["export_lines"]
        pl_tot = sum(lines.get(k, 0.0) for k in (*PL_CROPS, *SPICE_LINES))
        self.spice_w = sum(lines.get(k, 0.0) for k in SPICE_LINES) / max(pl_tot, 1e-9)
        self.pl_w0 = sum(self.pl_uv[c] * d["tonnes"][c] for c in PL_CROPS)
        h["pl_tonnes"] = dict(d["tonnes"])
        # ---- coconut
        self.co_plant = coconut_seed()
        self.co_ref = self.co_bearing(sim.cut_year, sim)
        h["co_idx"] = 1.0
        h["co_price_ema"] = 1.0

    # ---- rice
    @staticmethod
    def profile(mo0: int, idx: np.ndarray, ps: float, other: float) -> float:
        """Sector season factor of month index mo0 (0 = January): idx = (3,) season indices for the crops harvested that month."""
        sm = kits.rice_crop_weights()
        return (1.0 - ps) * other + ps * float((sm[:, mo0] * np.asarray(idx, float)).sum())

    def year_factor(self, sim, Y: int) -> float:
        """f(Y): the real crop of agricultural year Y over the model's own rain-weighted index of the same crops."""
        if Y <= sim.cut_year or sim.shocks:                                # in an ensemble the drawn rain is the weather (CROP-LAYER 2.1)
            return 1.0
        real = float(sim.L("rice.crop_real", f"{Y}-07")) / float(sim.L("rice.crop_real", f"{sim.cut_year}-07"))     # V3-73: over the cut year's crop (1.0 at the 1961-12 cut)
        if real <= 0:
            return 1.0
        ri = self.rain_idx(sim, Y)
        rain_tot = float(SHARES @ ri)
        return real / max(rain_tot, 1e-9)

    def rain_idx(self, sim, Y: int) -> np.ndarray:
        """Rain indices of the crops of agricultural year Y: virippu and mundakan of Y, puncha harvested in Mar-Apr Y+1 (rain Dec Y - Feb Y+1)."""
        cal, wb = sim.state.cal, sim.world
        for y in (Y, Y + 1):
            if y not in cal["rice_idx"]:
                cal["rice_idx"][y] = kits.crop_indices(wb.weather_year(sim, y), wb.weather_year(sim, y - 1))
        a, b = cal["rice_idx"][Y], cal["rice_idx"][Y + 1]
        return np.array([a["virippu"], a["mundakan"], b["puncha"]], float)

    def rice_month(self, sim, y: int, mo: int) -> float:
        """Season factor of calendar month (y, mo) of rice_food."""
        ps = float(sim.L("crop.paddy_share"))
        other = float(sim.L("crop.other_food"))
        if y <= sim.cut_year:
            idx = np.ones(3)
        else:
            cur = self.rain_idx(sim, y)
            prev = self.rain_idx(sim, y - 1) if y - 1 > sim.cut_year else np.ones(3)        # the 1961-62 crop is the neutral reference (V3-9)
            fc, fp = self.year_factor(sim, y), self.year_factor(sim, y - 1)
            rr = sim.state.hist.get("rice_resp")
            if rr:                                                   # V3-102: the supply response (price, high-yielding varieties) of agricultural year Y, against the real path
                fc, fp = fc * rr.get(y, 1.0), fp * rr.get(y - 1, 1.0)
            vir = cur[0] * fc
            mun = (prev[1] * fp) if mo <= 2 else (cur[1] * fc)
            pun = prev[2] * fp                                       # the puncha harvested in calendar y belongs to Y = y-1
            if "env_puncha" in sim.m:
                pun = pun * sim.m["env_puncha"]                      # V3-260: Kuttanad salinity (the bund lever against its record), 1.0 on the record
            idx = np.array([vir, mun, pun])
        return self.profile(mo - 1, idx, ps, other)

    def rice_response(self, sim, Y: int) -> None:
        """V3-102: the crop of agricultural year Y is sown in April-June, from the last 12 months' real farm price and the irrigation, seed and fertiliser then in hand.
        Area: (real rice price / its cutover level)^rice.eps_area. High-yielding varieties: the adoption share A is the real path's share (hyv.ref_share, dated, the
        record the crop_real already carries) x price^hyv.eta x (irrigated area against its reference path)^hyv.eps_irr x the seed and fertiliser lever hyv.supply, capped at
        hyv.max_share; the yield gain is hyv.uplift x (A - A_ref). Both are 1.0 at the reference conditions, so the real crop is not counted twice."""
        h, m, L = sim.state.hist, sim.m, (lambda k: float(sim.L(k)))
        rp = float(np.mean(h.get("rice_rel_hist", [1.0])[-12:]))
        resp = 1.0
        if L("rice.resp_on") > 0:
            resp *= rp ** L("rice.eps_area")
        if L("hyv.on") > 0:
            a_ref = L("hyv.ref_share")
            irr = float(h.get("infra_irr_rel", 1.0))
            a = float(np.clip(a_ref * rp ** L("hyv.eta") * irr ** L("hyv.eps_irr") * L("hyv.supply"), 0.0, L("hyv.max_share")))
            resp *= 1.0 + L("hyv.uplift") * (a - a_ref)
            h.setdefault("hyv_share", {})[Y] = a
        resp *= float(h.get("infra_irr_rel", 1.0)) ** L("infra.eps_irr_yield")           # V3-106: assured water raises the crop itself (phi_irr of Neon A 3.3, as an elasticity), against the real path
        if "urban_paddy_rel" in h:                                                  # V3-218: paddy land to urban use against the real path (urban_core, land plugin): 1 unless lambda_pad departs from the reference
            resp *= float(h["urban_paddy_rel"])
        h.setdefault("rice_resp", {})[Y] = resp

    # ---- plantation grants
    def grants(self, sim, y: int) -> float:
        """V3-244: the dated policy plantings, ha a year / 12 a month, on top of the price response (the way the vintage model's own replanting subsidy works: in the
        price-response stock and in the reference stock). replant_ha fells the oldest cohorts at or over the replant age and plants the same area new; newplant_ha adds area.
        Returns the month's grant cost, Rs lakh: grant_per_ha x the hectares actually planted (replanting only counts what was found to fell)."""
        if float(sim.L("crop.pl.grants.on")) <= 0:
            return 0.0
        cost = 0.0
        for c in PL_CROPS:
            rep, new = float(sim.L(f"crop.pl.{c}.replant_ha")), float(sim.L(f"crop.pl.{c}.newplant_ha"))
            if rep == 0.0 and new == 0.0:
                continue
            mdl = self.pl[c]
            ha = 0.0
            for a in (mdl.area, mdl.base_area):
                got = vintage.fell_old(mdl.spec, a, y, rep / 12.0) if rep > 0.0 else 0.0
                vintage.plant(a, y, got + new / 12.0)
                if a is mdl.area:
                    ha = got + new / 12.0
            cost += ha * float(sim.L(f"crop.pl.{c}.grant_per_ha")) / 1.0e5
        return cost

    def pay_grants(self, sim) -> None:
        """After fiscal.plan (which sets the month's transfers): the grants are paid government to households, as hazard_core pays relief."""
        c = sim.m.get("crop_grant", 0.0)
        if c:
            sim.m["transfers"] = sim.m["transfers"] + c

    # ---- coconut
    def co_bearing(self, Y: int, sim) -> float:
        lag = int(round(float(sim.L("crop.coconut.bearing_lag", sim.cut))))
        return float(sum(a for yp, a in self.co_plant.items() if yp <= Y - lag))

    def step(self, sim) -> None:
        s, cal, h, m = sim.state, sim.state.cal, sim.state.hist, sim.m
        if not self.on:
            return
        y, mo = int(s.label[:4]), int(s.label[5:7])
        season, vol = {}, {}
        if mo == 4 and y > sim.cut_year and (float(sim.L("rice.resp_on")) > 0 or float(sim.L("hyv.on")) > 0):
            self.rice_response(sim, y)
        season["rice_food"] = self.rice_month(sim, y, mo)
        # ---- plantations
        ch = h["cpi_hist"]
        cpi_rel = float(ch[-1]) / float(cal["cpi_ref"])
        rh = h.setdefault("rice_rel_hist", [])                                       # V3-102: the real rice price (open price over the CPI, 1.0 at the cutover), for the sowing decision
        rh.append(float(s.sec.price[0]) / max(cpi_rel, 1e-9))
        del rh[:-24]
        wp = dict(zip(("rubber", "pepper", "tea", "cashew", "coconut_oil"), cal["world_price"]))
        E = float(m.get("E", 1.0))
        q = {}
        for c in PL_CROPS:
            rel = self.pl_rel0[c] * float(wp[PL_CHANNEL[c]]) * E / max(cpi_rel, 1e-9)
            q[c] = float(self.pl[c].step(y, mo, rel)["q_t"])
        cost = self.grants(sim, y)                                                    # V3-244: replanting and new-planting grants (crop.pl.grants.on), paid after fiscal.plan
        h["pl_tonnes"] = q
        I3 = sum(self.pl_uv[c] * q[c] for c in PL_CROPS) / max(self.pl_w0, 1e-9)
        vol["plantations"] = (1.0 - self.spice_w) * I3 + self.spice_w * float(sim.L("crop.spice_idx"))
        # ---- coconut: the price signal each month, the index each January
        rel_co = float(wp["coconut_oil"]) * E / max(cpi_rel, 1e-9)
        h["co_price_ema"] = h["co_price_ema"] + (rel_co - h["co_price_ema"]) / 12.0
        if mo == 1 and y > sim.cut_year:
            base = float(sim.L("crop.coconut.plant_ha"))
            el = float(sim.L("crop.coconut.plant_elast"))
            self.co_plant[y - 1] = self.co_plant.get(y - 1, 0.0) if y - 1 <= 1961 else base * max(h["co_price_ema"], 1e-6) ** el
            g = float(sim.L("crop.coconut.yield_growth"))
            h["co_idx"] = self.co_bearing(y, sim) / max(self.co_ref, 1e-9) * (1.0 + g) ** (y - sim.cut_year)
        vol["coconut_coir"] = h["co_idx"]
        m["season_crop"], m["crop_volume"] = season, vol
        m["crop"] = {"rice_season": season["rice_food"], "pl_index": vol["plantations"], "co_idx": h["co_idx"], "pl_tonnes": dict(q),
                     "pl_area_ha": {c: float(self.pl[c].area.sum()) for c in PL_CROPS}, "grant_lakh": cost}
        m["crop_grant"] = cost
