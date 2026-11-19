"""C2 abkari: alcohol and tobacco in the World (sim/design/D32-alcohol-tobacco.md, approved 2026-11-19). Phase `social`, after households,
monthly. Off to 1958, shadow from 1959-01 (params/world_modes.yaml): it computes and publishes `abkari.month` (and `abkari.year` in
December); other engines read it only behind its dated links (params/abkari.yaml `links`, levers `abkari.links.*`), each 9999:

  revenue    the abkari revenue replaces A-TX3's take (30% of the customs, excise and stamps head) in the July budget (government)
  workforce  the tappers counted here replace labour.toddy.workforce_k in the toddy unit (labour)

Per division each month: the households' alcohol and tobacco money (C1's groups, households.c1, else a fallback share of consumption)
gives a real demand index (1 at the opening month); duties move retail prices and so licensed quantities (A-AB-3, A-AB-4); prohibition
(by division, and the premise lever excise.prohibition) removes licensed sales and part of the lost demand goes illicit (A-AB-6);
rentals are set at the August auction, with a contractors' ring as a hazard (A-AB-5); tree tax, duties and tobacco follow the volumes;
tappers, shop and distillery workers follow trees, shops and proof gallons (A-AB-8); methanol incidents are a hazard on arrack and
illicit volume (A-AB-7). Draws (the ring, hooch) use this engine's own generator seeded by the month, never the World's. A-AB-* in ENGINES.md.
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay

FILE = paths.SIM / "params" / "abkari.yaml"
ALC = ("toddy", "arrack", "imfl")


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "abkari", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, path: str = "abkari.month"):
    """The lagged value of `path` for a reader whose link `name` is live at `label`, else None (the A-LK-0 pattern)."""
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


def _rng(label: str, salt: str) -> np.random.Generator:
    return np.random.default_rng(int(hashlib.sha256(f"abkari:{label}:{salt}".encode()).hexdigest()[:12], 16))


def division_base(p: dict, persons0: dict) -> dict:
    """{division: base dict} with Malabar, Canara and the islands from Travancore's per-head base x per_head_vs_travancore (A-AB-1)."""
    out = {d: dict(v) for d, v in (p.get("base") or {}).items()}
    tv = out["travancore"]
    pt = max(float(persons0.get("travancore", 0.0)), 1e-9)
    for d, r in (p.get("per_head_vs_travancore") or {}).items():
        k = float(r) * float(persons0.get(d, 0.0)) / pt
        out[d] = {f: float(v) * k for f, v in tv.items()}
    return out


def month_model(p: dict, st: dict, inp: dict) -> dict:
    """One month, pure (expected values except the draws passed in `inp`). st: opening references and the auction state; inp: label,
    alc and tob money by division (Rs lakh), cpi_rel (prices against the opening month), prohibition floor, persons, ring and hooch draws."""
    divs = p["divisions"]
    bases = st["bases"]
    P = float(inp["cpi_rel"]) * float(p["base_to_open"])
    split = p["alcohol_split"]
    el, ds, du = p["elasticity"], p["duty_share"], p["duty"]
    enf = max(float(p["enforcement"]), 1e-6) ** float(p["enforcement_elasticity"])
    out = {"by_division": {}, "label": inp["label"]}
    tot = {k: 0.0 for k in ("rental", "tree_tax", "arrack_duty", "imfl", "drugs", "tobacco", "revenue", "arrack_pg", "illicit_pg",
                            "tappers", "shop_workers", "distillery_workers", "toddy_shops", "arrack_shops", "trees", "offences")}
    for d in divs:
        b = bases.get(d) or {}
        a0, t0 = st["alc0"].get(d, 0.0), st["tob0"].get(d, 0.0)
        D_a = (float(inp["alc"].get(d, 0.0)) / max(inp["cpi_rel"], 1e-12)) / a0 if a0 > 0 else 0.0
        D_t = (float(inp["tob"].get(d, 0.0)) / max(inp["cpi_rel"], 1e-12)) / t0 if t0 > 0 else 0.0
        dry = min(1.0, max(float((p.get("dry") or {}).get(d, 0.0)), float(inp.get("prohibition", 0.0))))
        lic, ill = {}, {}
        for g in ALC:
            pr = 1.0 + float(ds[g]) * (float(du[g]) - 1.0)
            q = D_a * max(pr, 1e-6) ** float(el[g])
            sw = min(0.5, float(p["illicit_wet"]) * max(pr, 1e-6) ** float(p["illicit_gap_elasticity"]) / enf)
            lic[g] = q * (1.0 - dry) * (1.0 - sw)
            ill[g] = q * (1.0 - dry) * sw + float(p["illicit_take"]) * q * dry / enf
        prt = 1.0 + float(ds["tobacco"]) * (float(du["tobacco"]) - 1.0)
        q_tob = D_t * max(prt, 1e-6) ** float(el["tobacco"])
        # rentals: set at the August auction for the year, scaled down if prohibition widened since
        auc = st["auction"].get(d)
        rental = (auc["rental_year"] / 12.0) * ((1.0 - dry) / max(1.0 - auc["dry"], 1e-9) if dry > auc["dry"] else 1.0) if auc else 0.0
        rev = {"rental": rental,
               "tree_tax": float(b.get("tree_tax_lakh", 0.0)) * float(p["tree_tax"]) * lic["toddy"] * P / 12.0,
               "arrack_duty": float(b.get("arrack_duty_lakh", 0.0)) * float(du["arrack"]) * lic["arrack"] * P / 12.0,
               "imfl": float(b.get("imfl_lakh", 0.0)) * float(du["imfl"]) * lic["imfl"] * P / 12.0,
               "drugs": float(b.get("drugs_lakh", 0.0)) * P / 12.0,
               "tobacco": float(b.get("tobacco_lakh", 0.0)) * float(du["tobacco"]) * q_tob * P / 12.0}
        rev["revenue"] = sum(rev.values())
        pg0 = float(b.get("arrack_pg", 0.0))
        vol_eq = pg0 / max(float(split["arrack"]), 1e-9)                  # the division's alcohol in arrack-equivalent proof gallons a year
        arrack_pg = pg0 * lic["arrack"] / 12.0
        illicit_pg = vol_eq * sum(float(split[g]) * ill[g] for g in ALC) / 12.0
        trees = float(b.get("trees", 0.0)) * lic["toddy"]
        toddy_shops = float(b.get("toddy_shops", 0.0)) * (1.0 - dry)
        arrack_shops = float(b.get("arrack_shops", 0.0)) * (1.0 - dry)
        row = {**{k: round(v, 4) for k, v in rev.items()}, "demand_index_alcohol": round(D_a, 5), "demand_index_tobacco": round(D_t, 5),
               "dry": dry, "licensed": {g: round(v, 5) for g, v in lic.items()}, "illicit": {g: round(v, 5) for g, v in ill.items()},
               "tobacco_index": round(q_tob, 5), "arrack_pg": round(arrack_pg, 2), "illicit_pg": round(illicit_pg, 2),
               "trees": round(trees, 1), "tappers": round(trees / float(p["trees_per_tapper"]), 1),
               "toddy_shops": round(toddy_shops, 1), "arrack_shops": round(arrack_shops, 1),
               "shop_workers": round((toddy_shops + arrack_shops) * float(p["workers_per_shop"]), 1),
               "distillery_workers": round(arrack_pg * 12.0 / 1000.0 * float(p["distillery_workers_per_1000pg"]), 1),
               "offences": round(float(p["offences_per_1000pg_illicit"]) * illicit_pg / 1000.0, 3),
               "arrack_pg_per_1000": round(1000.0 * arrack_pg / max(float(inp["persons"].get(d, 0.0)), 1e-9), 4)}
        out["by_division"][d] = row
        for k in ("rental", "tree_tax", "arrack_duty", "imfl", "drugs", "tobacco", "revenue"):
            tot[k] += rev[k]
        for k in ("arrack_pg", "illicit_pg", "trees", "toddy_shops", "arrack_shops", "offences"):
            tot[k] += row[k]
        tot["tappers"] += trees / float(p["trees_per_tapper"])
        tot["shop_workers"] += row["shop_workers"]
        tot["distillery_workers"] += row["distillery_workers"]
    # methanol incidents (A-AB-7): a hazard on licensed arrack and illicit volume against the opening licensed arrack
    h = p["hooch"]
    rate = float(h["base_rate"]) * (tot["arrack_pg"] + float(h["illicit_weight"]) * tot["illicit_pg"]) / max(st["arrack_pg0"], 1e-9)
    u, z = inp.get("hooch_draw", (1.0, 0.0))
    deaths = 0
    if u < 1.0 - np.exp(-rate):
        deaths = int(round(float(h["deaths_median"]) * np.exp(float(h["deaths_sd_log"]) * z)))
    out.update({k: round(v, 4) for k, v in tot.items()})
    out.update({"hooch_rate": round(rate, 6), "hooch_deaths": deaths, "tappers_k": round(tot["tappers"] / 1000.0, 3),
                "workers_k": round((tot["tappers"] + tot["shop_workers"] + tot["distillery_workers"]) / 1000.0, 3)})
    return out


class Abkari(BaseEngine):
    key = "abkari"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("households",)
    reads = ("~households.month", "~households.c1", "money.month", "~econ.budget",
             "~abkari.month", "~abkari.year")      # its own outputs, lagged, so world.lag holds them for the link readers
    writes = ("abkari.month", "abkari.year")
    posts = ()

    def __init__(self) -> None:
        self.st: dict | None = None
        self.ring: list = []                       # the last twelve months' revenue and licensed sales index
        self.events: list = []

    def _money(self, world, p, label) -> tuple[dict, dict, dict, str] | None:
        """Alcohol and tobacco money by division this month (Rs lakh), and persons by division, from last month's households."""
        lag = getattr(world, "lag", {})
        hm = lag.get("households.month") or {}
        divs = p["divisions"]
        pb = hm.get("persons_by_division")
        if not pb:
            return None
        persons = {d: float(pb[i]) for i, d in enumerate(divs) if i < len(pb)}
        c1 = lag.get("households.c1") or {}
        if c1.get("spend_group_division_lakh") and c1.get("groups"):
            g = c1["groups"]
            M = np.asarray(c1["spend_group_division_lakh"], float)
            alc = M[g.index("toddy_arrack")] + M[g.index("imfl_beer")]
            tob = M[g.index("tobacco")]
            return ({d: float(alc[i]) for i, d in enumerate(divs)}, {d: float(tob[i]) for i, d in enumerate(divs)}, persons, "c1")
        cons = float(hm.get("consumption_lakh") or 0.0)
        tp = max(sum(persons.values()), 1e-9)
        fs = p["fallback_share"]
        return ({d: cons * float(fs["alcohol"]) * persons[d] / tp for d in divs},
                {d: cons * float(fs["tobacco"]) * persons[d] / tp for d in divs}, persons, "fallback")

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        label = tick.label
        p = par(world, label)
        if label < str(p.get("shadow_from", "9999")):
            return Result()
        m = self._money(world, p, label)
        try:
            cpi = float(world.get("money.month", self.key)["cpi_kerala"])
        except (KeyError, TypeError):
            return Result()
        if m is None:
            return Result()
        alc, tob, persons, src = m
        if self.st is None:
            bases = division_base(p, persons)
            self.st = {"label0": label, "cpi0": cpi, "alc0": alc, "tob0": tob, "persons0": persons, "bases": bases, "auction": {},
                       "arrack_pg0": sum(float(b.get("arrack_pg", 0.0)) for b in bases.values()) / 12.0, "src": src}
        st = self.st
        if st.get("src") != src:                                          # the money's source changed (C1 began publishing): the index re-bases to 1
            r = cpi / st["cpi0"]
            st["alc0"] = {d: v / r for d, v in alc.items()}
            st["tob0"] = {d: v / r for d, v in tob.items()}
            st["src"], st["rebased"] = src, label
            st["real_hist"], st["year_mean"] = [], None                 # the 12-month re-base starts again on the new source
        st["bases"] = division_base(p, st["persons0"])                    # levers on the base move it from their month
        try:
            prohib = float(world.param("excise.prohibition", label))
        except Exception:
            prohib = 0.0
        cpi_rel = cpi / st["cpi0"]
        # the August auction (A-AB-5), and the opening month's
        if tick.month == int(p["auction_month"]) or not st["auction"]:
            P = cpi_rel * float(p["base_to_open"])
            sales = [r["sales"] for r in self.ring[-12:]] or [None]
            for d in p["divisions"]:
                b = st["bases"].get(d) or {}
                dry = min(1.0, max(float((p.get("dry") or {}).get(d, 0.0)), prohib))
                exp = np.mean([s[d] for s in sales]) if sales[0] is not None else (1.0 - dry)
                rung = bool(_rng(label, f"ring:{d}").random() < float(p["ring_hazard"]))
                st["auction"][d] = {"label": label, "dry": dry, "rung": rung,
                                    "rental_year": float(b.get("rental_lakh", 0.0)) * float(exp) * P * (1.0 - float(p["ring_cut"]) * rung)}
        # A-AB-11: the demand index re-bases once, after 12 months, to the year's mean real money, so the opening month's season does not set it
        real = {"alc": {d: v / cpi_rel for d, v in alc.items()}, "tob": {d: v / cpi_rel for d, v in tob.items()}}
        st.setdefault("real_hist", [])
        if not st.get("year_mean"):
            st["real_hist"] = (st["real_hist"] + [real])[-12:]
            if len(st["real_hist"]) == 12:
                for k, k0 in (("alc", "alc0"), ("tob", "tob0")):
                    st[k0] = {d: float(np.mean([h[k][d] for h in st["real_hist"]])) for d in st[k0]}
                st["year_mean"], st["real_hist"] = label, []
        g = _rng(label, "hooch")
        inp = {"label": label, "alc": alc, "tob": tob, "cpi_rel": cpi_rel, "prohibition": prohib, "persons": persons,
               "hooch_draw": (float(g.random()), float(g.standard_normal()))}
        out = month_model(p, st, inp)
        sp = p["alcohol_split"]
        sales = {d: (float(sp["toddy"]) * r["licensed"]["toddy"] + float(sp["arrack"]) * r["licensed"]["arrack"]) / (float(sp["toddy"]) + float(sp["arrack"]))
                 for d, r in out["by_division"].items()}
        self.ring = (self.ring + [{"label": label, "revenue": out["revenue"], "sales": sales}])[-12:]
        rev12 = sum(r["revenue"] for r in self.ring) * 12.0 / len(self.ring)
        budget = getattr(world, "lag", {}).get("econ.budget") or {}
        gcfg = getattr(world.by_key.get("government"), "cfg", None) or {}
        hs = float((gcfg.get("tax_head_share") or {}).get("customs, excise and stamps", 0.30))
        ts = float(((gcfg.get("tax_readers") or {}).get("tax.excise.schedule") or {}).get("share", 0.30))
        atx3 = float(budget["revenue"]) * hs * ts if budget.get("revenue") is not None else None
        out.update({"revenue_12m_lakh": round(rev12, 2), "atx3_take_lakh": None if atx3 is None else round(atx3, 2),
                    "gap_12m_lakh": None if atx3 is None else round(rev12 - atx3, 2), "prohibition": prohib,
                    "auction": {d: {k: (round(v, 3) if isinstance(v, float) else v) for k, v in a.items()} for d, a in st["auction"].items()}})
        world.put("abkari.month", out, self.key)
        self.last = out                            # this month's result (not saved; for checks)
        if out["hooch_deaths"] > 0:
            self.events.append({"label": label, "deaths": out["hooch_deaths"]})
        if tick.month == 12:
            world.put("abkari.year", {"year": tick.year, "revenue_lakh": round(sum(r["revenue"] for r in self.ring), 2),
                                      "atx3_take_lakh": out["atx3_take_lakh"], "tappers_k": out["tappers_k"], "workers_k": out["workers_k"],
                                      "hooch": [e for e in self.events if e["label"].startswith(str(tick.year))]}, self.key)
        ind = {"abkari_revenue_lakh": round(out["revenue"], 3), "abkari_tappers_k": out["tappers_k"], "abkari_illicit_pg": out["illicit_pg"]}
        return Result(indicators=ind, assumptions=[f"A-AB-{i}" for i in range(1, 10)])

    # ------------------------------------------------------------------ persistence
    def save(self, folder) -> None:
        if self.st is None:
            return
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "abkari.json").write_text(json.dumps({"st": self.st, "ring": self.ring, "events": self.events}), encoding="utf-8")

    def load(self, folder) -> None:
        f = Path(folder) / "abkari.json"
        if not f.is_file():
            return
        d = json.loads(f.read_text(encoding="utf-8"))
        self.st, self.ring, self.events = d["st"], d.get("ring", []), d.get("events", [])

    def load_canon(self, world, tick: Tick, canon) -> Result:
        return Result()
