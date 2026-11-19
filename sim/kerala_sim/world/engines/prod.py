"""The production layer in the World (D20 section 4, sim/design/D20-production-layer.md). Phase `close`, every month.

Off to 1958, shadow from 1959-01 (params/world_modes.yaml): nothing reads it, it posts nothing.
  * The first month it runs, it calibrates its opening establishments to the econ engine's last closed year
    (econ.year: the approved 1958 close when the World starts in 1959), exactly by sector (calibrate.build).
  * Each December it steps the year with the World's own figures (A-PD-27): real growth and the investment share from
    econ.year, earnings from labour.month, the hurdle and strike risk from firms_agent.hurdle, the power shortfall from
    development.power, consumer prices for the tradables' price until a world price per good is joined. It also steps
    the frozen twin (no new techniques, no learning) and publishes the index of each sector (real value added / twin).
Writes prod.year (sector table, index, tiers, technique shares, CO2), prod.goods (output, demand, net trade, price) and
prod.taluk (workers, real value added and main goods by taluk, A-PD-32).
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ...prod import calibrate, catalog, kernel, taluks
from ...prod.catalog import SECTORS
from ...prod.state import ProdState
from ..contract import BaseEngine, Result, Tick
from ..errors import ShadowLeak


def _get(world, path, key):
    try:
        return world.get(path, key)
    except (KeyError, ShadowLeak):
        return None


def world_inputs(y: dict, base: dict, labour: dict | None, hurdle: dict | None, power: dict | None, mode: str, par: dict | None = None) -> dict:
    """The kernel's inputs for the year of `y` (econ.year) against the base year's record `base` (A-PD-27)."""
    real = float(base.get("_real_index", 1.0))
    g = float(y.get("real_growth_pct", 0.0)) / 100.0
    real_idx = float(y.get("_real_index", real * (1.0 + g)))
    pop_idx = float(y.get("workers_k", 1.0)) / max(float(base.get("workers_k", 1.0)), 1e-9)
    inv_sh, inv_sh0 = float(y.get("investment_share", 0.08)), float(base.get("investment_share", 0.08))
    gov, gov0 = float(y.get("rev_spend_gdp_pct", 6.0)), float(base.get("rev_spend_gdp_pct", 6.0))
    inp = {"year": int(y["year"]), "mode": mode,
           "hh_growth": {"all": real_idx * (1.0 - inv_sh) / max(1.0 - inv_sh0, 1e-9)},
           "income_pc": real_idx / max(pop_idx, 1e-9),
           "inv_growth": real_idx * inv_sh / max(inv_sh0, 1e-9),
           "gov_growth": real_idx * gov / max(gov0, 1e-9)}
    # A-PD-33 (C): labour productivity by sector = the economy's real output per worker x the sector's relative output
    # per worker (its share of value added over its share of workers, against the base). Econ owns both; the nominal
    # shares carry relative price moves too (no real value added by sector on econ.year yet).
    lp = []
    for s in SECTORS:
        v, e, v0, e0 = (float(d.get(f"{k}_{s}", 0.0) or 0.0) for d, k in ((y, "va"), (y, "emp"), (base, "va"), (base, "emp")))
        lp.append((v / e) / (v0 / e0) if min(v, e, v0, e0) > 0 else 1.0)
    # A-PD-33b (C): the sector's own factor is held within (1 -/+ lab_prod_rel_cap) ** years of the economy-wide drift. Econ's shares are
    # nominal and lumpy (a capital-heavy works raises a sector's value added with few workers), and the kernel already models output per
    # worker by technique and new capacity, so the full factor double counts (modern manufacturing 16% a year, cashew -3% a year, 1959-66).
    n = max(int(y.get("year", 0)) - int(base.get("year", y.get("year", 0))), 0)
    c = float((par or catalog.load_params()).get("lab_prod_rel_cap", 0.02))
    lp = np.clip(np.array(lp), (1.0 - c) ** n, (1.0 + c) ** n)
    inp["lab_prod"] = lp * real_idx / max(pop_idx, 1e-9)
    cpi, cpi0 = float(y.get("cpi", 1.0)), float(base.get("cpi", 1.0))
    # A-PD-36: econ's sector value added (real, deflated by consumer prices) and workers, for a sector's entry
    beta = calibrate.econ_betas()
    inp["econ_sector"] = {"va_real": np.array([float(y.get(f"va_{s}", 0.0)) / 100.0 * float(y.get("gdp_crore", 0.0)) * 100.0 / max(cpi / cpi0, 1e-9)
                                               for s in SECTORS]),
                          "workers": np.array([float(y.get(f"emp_{s}", 0.0)) / 100.0 * float(y.get("workers_k", 0.0)) for s in SECTORS]),
                          "beta": np.array([beta.get(s, 0.6) for s in SECTORS]), "p_level": cpi / max(cpi0, 1e-9)}
    inp["p_border"] = cpi / max(cpi0, 1e-9)
    if labour and isinstance(labour.get("sector_wage_index"), dict) and isinstance(base.get("_wage"), dict):
        w = labour["sector_wage_index"]
        w0 = base["_wage"]
        ks = [k for k in w if k in w0 and w0[k]]
        if ks:
            inp["wage_index"] = float(np.mean([w[k] / w0[k] for k in ks]))
    if hurdle:
        sr = hurdle.get("strike_risk") or {}
        inp["militancy"] = np.array([float(sr.get(s, 0.0)) for s in SECTORS])
        bs, b0 = hurdle.get("by_sector") or {}, base.get("_hurdle") or {}
        inp["hurdle_rel"] = np.array([float(bs[s]) / float(b0[s]) if s in bs and b0.get(s) else 1.0 for s in SECTORS])
    if power:
        inp["power_ok"] = float(max(0.0, 1.0 - float(power.get("shortfall", 0.0) or 0.0)))
    return inp


class Prod(BaseEngine):
    key = "prod"
    cadence = frozenset({"M"})
    phase = "close"
    reads = ("econ.year", "labour.month", "firms_agent.hurdle", "development.power",
             "~education.stock",       # D23 L3 (A-LK-11..13): only while links.skills is live
             "~research.year",         # D24 E5 (A-RS-7, A-RS-10): only while research links.prod_z / prod_adapt are live
             "households.demand_year", "worldmarkets.year", "~rbk_policy.policy")   # D42 O10: declared (prod runs after both owners)
    writes = ("prod.year", "prod.goods", "prod.taluk", "prod.dist")
    posts = ()

    def __init__(self) -> None:
        self.par = catalog.load_params()
        self.cat = catalog.load(self.par)
        self.st: ProdState | None = None
        self.twin: ProdState | None = None
        self.base: dict | None = None
        self.mode = "sovereign"
        self.years: dict = {}            # {year: {"year": prod.year, "goods": prod.goods}}, saved as years.json for reading runs
        self.price_hist: dict = {}       # {year: (cpi, peg)} from the base year, for the border price index (A-PD-41)

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()

    def _calibrate(self, world, y: dict) -> None:
        tg = calibrate.targets_from_econ_year(y)
        self.st = calibrate.build(self.cat, self.par, tg)
        self.twin = self.st.copy()
        lab = _get(world, "labour.month", self.key) or {}
        hd = _get(world, "firms_agent.hurdle", self.key) or {}
        self.base = {k: y[k] for k in ("year", "workers_k", "investment_share", "rev_spend_gdp_pct", "cpi") if k in y}
        self.base.update({k: v for k, v in y.items() if k.startswith(("va_", "emp_"))})
        self.base.update({"_real_index": 1.0, "_wage": lab.get("sector_wage_index") or {}, "_hurdle": hd.get("by_sector") or {}})
        self.real_index = 1.0
        self.price_hist = {int(y["year"]): (float(y.get("cpi", 1.0)), self._peg(world))}

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        y = _get(world, "econ.year", self.key)
        if not y:
            return Result()
        if self.st is None:
            if int(y.get("year", 0)) != tick.year - 1:
                return Result()              # wait for a closed year before the first year this engine makes
            self._calibrate(world, y)
        if tick.month != 12 or int(y.get("year", 0)) != tick.year or self.st.year >= tick.year:
            return Result()
        self._apply_levers(world, tick)
        self.real_index *= 1.0 + float(y.get("real_growth_pct", 0.0)) / 100.0
        inp = world_inputs({**y, "_real_index": self.real_index}, self.base, _get(world, "labour.month", self.key),
                           _get(world, "firms_agent.hurdle", self.key), _get(world, "development.power", self.key), self.mode, self.par)
        self.price_hist[tick.year] = (float(y.get("cpi", 1.0)), self._peg(world))
        inp["p_border"] = self._border(world, tick.year)
        self._hh_demand(world, tick, inp)                                  # D23 L4: nothing unless links.hh_demand is live
        if self.par.get("prereq"):                                     # lever prod.prereq.<name> (1 met / 0 not): a licence, port, irrigation or power override
            inp["prereq_ok"] = {**(inp.get("prereq_ok") or {}), **{k: bool(int(v)) for k, v in self.par["prereq"].items()}}
        par_y = self._skills(world, tick)                                  # D23 L3: tier wages from the education stock, else self.par
        par_y = self._research(world, tick, inp, par_y)                    # D24 E5: research factor and adaptations, behind their switches
        self._location(world, tick, inp)                                   # D23 L5: where growth is placed, behind links.location
        self.st, out = kernel.step(self.st, self.cat, par_y, inp)
        self.twin, tw = kernel.step(self.twin, self.cat, par_y, {**inp, "frozen": True})
        self.last_emp_tier = np.asarray(out["emp_tier"], float).tolist()
        if "location_moved" in out:                                    # D23 L5: kept only while the link acts (saves unchanged otherwise)
            wd, ed = np.asarray(out["wage_ds"], float).sum(axis=1), np.asarray(out["emp_ds"], float).sum(axis=1)
            self.l5_prev = {"year": tick.year, "wage_pw": (wd / np.maximum(ed, 1e-9)).tolist(), "emp_share": (ed / max(ed.sum(), 1e-9)).tolist(),
                            "moved_lakh": np.round(out["location_moved"], 3).tolist()}
        py, pg = publish(self.cat, self.st, out, tw), goods_table(self.cat, self.st, out)
        hist = {y: {s: v["sectors"][s]["tech_index"] for s in v["sectors"]} for y, v in ((k, r["year"]) for k, r in self.years.items())}
        hist[str(out["year"])] = {s: v["tech_index"] for s, v in py["sectors"].items()}
        py["tech_index_by_year"] = hist                                 # A-PD-L1: econ_m's index link needs the base year E-2 (world/prod_live.py)
        world.put("prod.year", py, self.key)
        world.put("prod.goods", pg, self.key)
        dt = dist_table(self.par, out)                                                 # D23 L1
        if getattr(self, "l3_year", None) and self.l3_year.get("year") == tick.year:
            dt["skills"] = self.l3_year                                                # D23 L3
        world.put("prod.dist", dt, self.key)
        rd = lambda a: {s: round(float(v), 4) for s, v in zip(SECTORS, a)}      # noqa: E731
        self.years[str(out["year"])] = {"year": {k: v for k, v in py.items() if k not in ("conversions", "tech_index_by_year")}, "goods": pg["goods"],
                                        "profit_lakh": rd(out["profit_s"]),
                                        "levers": list(getattr(self, "levers_applied", [])),
                                        "inputs": {"wage_index": round(float(inp.get("wage_index", 1.0)), 4),
                                                   "lab_prod": rd(inp.get("lab_prod", np.ones(len(SECTORS)))),
                                                   "militancy": rd(inp.get("militancy", np.zeros(len(SECTORS)))),
                                                   "p_level": round(float(inp["econ_sector"]["p_level"]), 4)}}
        from .. import links
        from ...econ import regions as _regions
        tpop = links.sim_taluk_pop(world, tick.year, self.key) if links.live(world, "taluk_pop", tick.label) else None   # D23 L2 (A-LK-1)
        tm = taluks.TalukMap(self.cat, self.par, tick.year, _regions.build(tick.year, taluk_pop=tpop) if tpop else None)   # A-PD-32: rebuilt each year
        world.put("prod.taluk", {"year": out["year"], "taluks": tm.table(out, works_taluk=self.st.cal.get("works"))}, self.key)
        return Result(assumptions=["A-PD-19", "A-PD-27"])

    def _skills(self, world, tick) -> dict:
        """D23 L3 (A-LK-11..13), while links.skills is live: the supply of each skill tier from the education stock (persons 15-59 by
        level, offered to tiers by links.yaml level_tier, then on-the-job upgrading: a share 1-(1-u)^10 of each tier moves up one,
        ten years being the assumed mean experience), against production's workers by tier last year. The tier wage multiplies by
        max(1, (D/S) / (D/S at the link's first year))^(1/epsilon), so the base is unchanged and a skill gap raises the cost of
        skill-heavy techniques. Educated unemployment (skilled, technical, managerial) = supply x the first year's absorption -
        demand, where positive. Returns the params for this year's step."""
        from .. import links
        if not links.live(world, "skills", tick.label):
            return self.par
        if not getattr(self, "last_emp_tier", None):                   # after a load: last year's record
            wt = ((self.years.get(str(tick.year - 1)) or {}).get("year") or {}).get("workers_by_tier_k") or {}
            if not wt:
                return self.par
            self.last_emp_tier = [float(wt.get(t, 0.0)) for t in self.par["tiers"]]
        es = getattr(world, "lag", {}).get("education.stock")
        if not es or not es.get("persons_k_15_59_div_level"):
            return self.par
        lp = links.par(world, tick.label)["skills"]
        tiers = list(self.par["tiers"])
        sup = np.zeros(len(tiers))
        for d, lv in es["persons_k_15_59_div_level"].items():
            for level, persons in lv.items():
                for t, sh in (lp["level_tier"].get(level) or {}).items():
                    sup[tiers.index(t)] += float(persons) * float(sh)
        f = 1.0 - (1.0 - float(lp["upgrade_rate"])) ** 10
        up = sup.copy()
        for k in range(len(tiers) - 1):
            up[k] -= sup[k] * f
            up[k + 1] += sup[k] * f
        dem = np.asarray(self.last_emp_tier, float)
        b = getattr(self, "l3_base", None)
        if not b:
            b = self.l3_base = {"year": tick.year, "sup": up.tolist(), "dem": dem.tolist()}
        s0, d0 = np.array(b["sup"], float), np.array(b["dem"], float)
        rel = np.where((s0 > 0) & (up > 0) & (d0 > 0), (dem / np.where(d0 > 0, d0, 1)) / (up / np.where(s0 > 0, s0, 1)), 1.0)
        mult = np.maximum(1.0, rel) ** (1.0 / float(lp["epsilon"]))
        absorb = np.where(s0 > 0, d0 / np.where(s0 > 0, s0, 1), 0.0)
        ue = np.maximum(0.0, up * absorb - dem)
        ue[:2] = 0.0
        self.l3_year = {"year": tick.year, "tiers": tiers, "supply_k": up.round(3).tolist(), "demand_k": dem.round(3).tolist(),
                        "tier_wage_mult": mult.round(5).tolist(), "educated_unemployed_k": ue.round(3).tolist()}
        par = dict(self.par)
        par["tier_wage"] = (np.asarray(self.par["tier_wage"], float) * mult).tolist()
        return par

    def _hh_demand(self, world, tick, inp: dict) -> None:
        """D23 L4 (A-LK-9, A-LK-10): household demand from the households engine's year (households.demand_year). Econ's household
        growth stays the total; the mix across the LES categories follows households' real spending shares against the first year the
        link acted, and the Engel index is econ's income per head at that year moved by the spending-weighted mean of each class's
        real income per head since then, so a shift of income between classes changes what is bought."""
        from .. import links
        if not links.live(world, "hh_demand", tick.label):
            return
        try:
            d = world.get("households.demand_year", self.key)
        except (KeyError, ShadowLeak):
            return
        if not d or int(d.get("year", 0)) != tick.year:
            return
        sp = np.array(d["real_spend"], float)                       # (K, G)
        share = sp.sum(axis=0) / max(sp.sum(), 1e-12)
        per = np.maximum(np.array(d["persons"], float), 1e-9)
        y_k = np.array(d["real_income"], float) / per
        b = getattr(self, "l4_base", None)
        if not b:
            b = self.l4_base = {"year": tick.year, "share": share.tolist(), "y_k": y_k.tolist(), "income_pc": float(inp.get("income_pc", 1.0))}
        s0, y0 = np.array(b["share"], float), np.array(b["y_k"], float)
        allg = float((inp.get("hh_growth") or {}).get("all", 1.0))
        inp["hh_growth"] = {"all": allg, **{g: allg * (share[i] / s0[i] if s0[i] > 0 else 1.0) for i, g in enumerate(d["goods"])}}
        w = sp.sum(axis=1) / max(sp.sum(), 1e-12)
        ratio = np.where((y0 > 0) & (y_k > 0), y_k / np.where(y0 > 0, y0, 1.0), 1.0)
        inp["income_pc"] = float(b["income_pc"]) * float(np.exp((w * np.log(ratio)).sum()))

    def _location(self, world, tick, inp: dict) -> None:
        """D23 L5 (A-LK-14..18): while links.location is live, the logit placement probabilities by division x good for the mobile part of
        growth: wage per worker by division (production's last year, relative to the mean), unemployment by division (labour.month,
        while labour_div is live; else 0), power per worker (power_share / production's employment share), sea access for tradables,
        the good's capacity share (cluster) and policy levers."""
        from .. import links
        if not links.live(world, "location", tick.label):
            return
        lp = links.par(world, tick.label).get("location") or {}
        e = self.st.est
        G = self.cat.G
        C = np.zeros((5, G))
        np.add.at(C, (e["div"].astype(int), e["good"].astype(int)), self.st.capacity())
        tot = C.sum(axis=0)
        cluster = np.where(tot > 0, C / np.where(tot > 0, tot, 1.0), 0.2)
        prev = getattr(self, "l5_prev", None) or {}
        wage = np.asarray(prev.get("wage_pw") or np.ones(5), float)
        wage = wage / max(float(np.mean(wage[wage > 0])) if (wage > 0).any() else 1.0, 1e-9)
        emp_sh = np.asarray(prev.get("emp_share") or (C.sum(axis=1) / max(C.sum(), 1e-9)), float)
        un = np.zeros(5)
        bd = (_get(world, "labour.month", self.key) or {}).get("by_division") or {}
        for i, d in enumerate(DIVS5):
            un[i] = float((bd.get(d) or {}).get("unemployment_rate", 0.0) or 0.0)
        ps = np.array([float((lp.get("power_share") or {}).get(d, 0.0)) for d in DIVS5])
        power = np.where(emp_sh > 0, ps / np.maximum(emp_sh, 1e-9), 1e-3)
        port = np.array([float((lp.get("port") or {}).get(d, 0.0)) for d in DIVS5])[:, None] * self.cat.tradable[None, :].astype(float)
        pol = np.repeat(np.array([float((lp.get("policy") or {}).get(d, 0.0)) for d in DIVS5])[:, None], G, axis=1)
        P = kernel.location_probs(lp.get("beta") or {}, np.where(wage > 0, wage, 1.0), un, power, port, cluster, None, pol)
        inp["location"] = {"P": P, "mobile_share": float(lp.get("mobile_share", 0.0))}

    def _research(self, world, tick, inp: dict, par_y: dict) -> dict:
        """D24 E5. prod_z (A-RS-10): labour productivity by sector x the research factor, unless econ_tfp is live (econ's output per worker,
        which A-PD-33 already passes on, then carries it). prod_adapt (A-RS-7): techniques research brought forward come in their new
        first year (a tech_first lever set by a decision wins). The input record shows the factor."""
        from . import research
        rec = research.read(world, tick.label, "prod_z")
        if rec and not research.live(world, "econ_tfp", tick.label):
            f = research.factor(rec, list(SECTORS), research.live(world, "variants", tick.label))
            inp["lab_prod"] = np.asarray(inp.get("lab_prod", np.ones(len(SECTORS))), float) * f
        ra = research.read(world, tick.label, "prod_adapt")
        if ra:
            acc = getattr(self, "rs_adapt", None) or {}
            for a in ra.get("adaptations") or []:
                acc[a["tech"]] = min(int(acc.get(a["tech"], 99999)), int(a["to_year"]))
            self.rs_adapt = acc
        if getattr(self, "rs_adapt", None):
            par_y = dict(par_y)
            par_y["tech_first"] = {**self.rs_adapt, **(par_y.get("tech_first") or {})}
        return par_y

    CATALOG_KEYS = ("adopt", "biomass", "emission", "generic_inputs", "imported_capital", "income_elasticity", "tier_mix", "tiers", "no_generic")
    OPEN_MAPS = ("tech_first", "tech_capital_mult", "banned", "prereq")

    def _apply_levers(self, world, tick) -> None:
        """Levers (CLAUDE.md; D20 section 10): every `prod.*` dated param with a change in force overlays params/prod/prod.yaml for this year's
        step. The catalogue is rebuilt when a lever touches a key it reads at load. The paths applied are recorded on the engine."""
        from ..levers import overlay
        base = getattr(self, "_par0", None)
        if base is None:
            base = self._par0 = self.par
        tree = getattr(world.by_key.get("params"), "tree", None) if hasattr(world, "by_key") else None
        par, applied = overlay(base, tree, "prod", tick.label, self.OPEN_MAPS)
        if applied != getattr(self, "levers_applied", []):
            touched = {p.lstrip("!").split(".")[1] for p in applied} | {p.lstrip("!").split(".")[1] for p in getattr(self, "levers_applied", [])}
            if touched & set(self.CATALOG_KEYS):
                self.cat = catalog.load(par)
        self.par, self.levers_applied = par, applied

    def _peg(self, world) -> float:
        return float((_get(world, "~rbk_policy.policy", self.key) or {}).get("peg_rate", 1.0) or 1.0)

    def _border(self, world, year: int):
        """A-PD-41: world prices per good in the kingdom's rupees (sovereign) or India's (real), with Kerala's own weight on its markets."""
        from kerala_sim.prod.prices import WM_GOOD, Border
        wp = self.par.get("world_prices", {})
        if getattr(self, "_bd", None) is None:
            b = min(int(k) for k in self.price_hist)
            self._bd = Border(self.cat, b, wp.get(f"passthrough_{self.mode}", 0.5))
        wm = (_get(world, "worldmarkets.year", self.key) or {}) if self.mode == "sovereign" else {}
        delta = {WM_GOOD[k]: float(v) for k, v in (wm.get("mean_price_delta") or {}).items() if k in WM_GOOD and int(wm.get("year", 0)) >= year - 1}   # this year's if published, else last year's
        return self._bd.index(year, self.price_hist, delta)

    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "prod.json").write_text(json.dumps({"st": self.st.to_json(), "twin": self.twin.to_json(), "base": self.base,
                                                      "real_index": self.real_index,
                                                      "price_hist": {str(k): v for k, v in self.price_hist.items()}}), encoding="utf-8")
        (folder / "years.json").write_text(json.dumps(self.years), encoding="utf-8")
        lk = {k: getattr(self, k) for k in ("l4_base", "l3_base", "rs_adapt", "l5_prev") if getattr(self, k, None)}   # D23 L4, L3: only once a link has acted
        if lk:
            (folder / "links.json").write_text(json.dumps(lk), encoding="utf-8")

    def load(self, folder: Path) -> None:
        p = folder / "prod.json"
        if p.is_file():
            d = json.loads(p.read_text(encoding="utf-8"))
            self.st, self.twin = ProdState.from_json(d["st"]), ProdState.from_json(d["twin"])
            self.base, self.real_index = d["base"], float(d["real_index"])
            self.price_hist = {int(k): tuple(v) for k, v in (d.get("price_hist") or {}).items()}
            if not self.price_hist and self.base:          # a state saved before A-PD-41: the base year at par
                self.price_hist = {int(self.base["year"]): (float(self.base.get("cpi", 1.0)), 1.0)}
        lk = folder / "links.json"
        lkd = json.loads(lk.read_text(encoding="utf-8")) if lk.is_file() else {}
        self.l4_base, self.l3_base = lkd.get("l4_base"), lkd.get("l3_base")
        self.rs_adapt = lkd.get("rs_adapt") or {}
        self.l5_prev = lkd.get("l5_prev")
        y = folder / "years.json"
        self.years = json.loads(y.read_text(encoding="utf-8")) if y.is_file() else {}


def publish(cat, st: ProdState, out: dict, tw: dict) -> dict:
    va0 = st.cal["va_real_s"]
    idx = np.where(tw["va_real_s"] > 0, out["va_real_s"] / np.maximum(tw["va_real_s"], 1e-12), 1.0)
    tiers = catalog.load_params()["tiers"]
    return {"year": out["year"],
            "sectors": {s: {"va_real_lakh": round(float(out["va_real_s"][j]), 3), "va_real_index_1958": round(float(out["va_real_s"][j] / va0[j]), 5) if va0[j] > 0 else None,
                            "tech_index": round(float(idx[j]), 5), "workers_k": round(float(out["emp_s"][j]), 3),
                            "capital_lakh": round(float(out["capital_s"][j]), 2)} for j, s in enumerate(SECTORS)},
            "workers_by_tier_k": {t: round(float(v), 3) for t, v in zip(tiers, out["emp_tier"])},
            "technique_shares": {k: round(v, 4) for k, v in sorted(out["tech_share"].items())},
            "conversions": out["conversions"][:40],
            "displaced_k": {s: round(float(v), 3) for s, v in zip(SECTORS, out.get("displaced_k", np.zeros(len(SECTORS)))) if v > 0}, "investment_lakh": round(out["investment_lakh"], 2),
            "co2_t": round(out["co2_t"], 1), "biomass_t": round(out["biomass_t"], 1), "establishments": st.E}


DIVS5 = ("travancore", "cochin", "malabar", "canara", "islands")


def _shares(x: np.ndarray) -> list:
    t = float(x.sum())
    return [round(float(v) / t, 6) for v in x] if t > 0 else None


def dist_table(par: dict, out: dict) -> dict:
    """prod.dist (D23 L1): by econ sector, shares over the five divisions of the wage bill, workers and displaced workers; workers by
    tier (thousand) by division; operating surplus shares by division x owner type. None where the sector has nothing."""
    tiers = list(par["tiers"])
    owners = list(par.get("owners") or ["household", "domestic_group", "state", "foreign", "cooperative"])
    res = {"year": out["year"], "divisions": list(DIVS5), "tiers": tiers, "owners": owners, "sectors": {}}
    for j, s in enumerate(SECTORS):
        sur = out["surplus_dso"][:, j, :]
        res["sectors"][s] = {
            "wage_div": _shares(out["wage_ds"][:, j]),
            "emp_div": _shares(out["emp_ds"][:, j]),
            "workers_k": round(float(out["emp_ds"][:, j].sum()), 4),
            "tier_div_k": [[round(float(v), 4) for v in out["tier_dsk"][d, j, :]] for d in range(5)],
            "surplus_div_owner": [[round(float(v) / float(sur.sum()), 6) for v in sur[d]] for d in range(5)] if sur.sum() > 0 else None,
            "displaced_div_k": [round(float(v), 4) for v in out.get("displaced_ds", np.zeros((5, len(SECTORS))))[:, j]],
        }
    return res


def goods_table(cat, st: ProdState, out: dict) -> dict:
    return {"year": out["year"], "goods": {g: {"q": round(float(out["q"][i]), 3), "demand": round(float(out["D"][i]), 3),
                                              "net_trade": round(float(out["net"][i]), 3), "price": round(float(st.p[i]), 5)}
                                          for i, g in enumerate(cat.goods) if out["q"][i] > 0 or out["D"][i] > 0}}
