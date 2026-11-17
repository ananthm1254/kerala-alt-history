"""D24 E5 research engine in the World (sim/design/D24-education-research.md section 4; T-0143 P8). Phase `social`, acts each January.
Off to 1958, shadow from 1959-01 (params/world_modes.yaml).

Each January it takes last year's budget (econ.budget heads), economy (econ.year) and education stock and works out:
  * research spending by performer (government institutes, agricultural stations, universities, commodity boards, companies) and field
    (A-RS-1..3), and extension spending (agricultural fields);
  * research workers by type against the supply from the education stock; unfilled posts buy nothing (A-RS-4);
  * real research, knowledge stocks K_f and their base path K_base_f (research held at its opening share of real GDP) (A-RS-5);
  * the research productivity term lnZ_f = eps_f (ln K_f - ln K_base_f) + the same for extension, eps from the literature's marginal
    returns (A-RS-6): zero at base research, so the existing catch-up TFP and drift are split, not added to (design 4.5);
  * adaptations of production techniques (A-RS-7) and rare Kerala-first variants (A-RS-8), drawn from a seeded stream of its own
    (no World draws).
It publishes research.year. Consumers read it lagged behind dated switches (params/research.yaml links): econ's TFP, production's
labour productivity and technique years, agriculture's rice yield.
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay

FILE = paths.SIM / "params" / "research.yaml"


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "research", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, year: int | None = None):
    """research.year (lagged, the A-LK-0 pattern) for a reader whose link `name` is live, else None; with `year`, only that year's."""
    if not live(world, name, label):
        return None
    r = getattr(world, "lag", {}).get("research.year")
    if not r or (year is not None and int(r.get("year", 0)) != year):
        return None
    return r


def factor(rec: dict | None, fields: list[str], with_variants: bool = False) -> np.ndarray:
    """exp(lnZ) by field (1 where absent): the research productivity level against base research."""
    if not rec:
        return np.ones(len(fields))
    z = rec.get("lnZ") or {}
    v = rec.get("lnZ_variants") or {} if with_variants else {}
    return np.exp(np.array([float(z.get(f, 0.0)) + float(v.get(f, 0.0)) for f in fields]))


def _split(spec, fields: list[str], va: np.ndarray) -> np.ndarray:
    if spec == "va":
        return va / max(va.sum(), 1e-12)
    w = np.array([float((spec or {}).get(f, 0.0)) for f in fields])
    return w / max(w.sum(), 1e-12)


def _head(budget: dict, spec: dict) -> float:
    if "sub_head" in spec:
        sub = (budget.get("sub_heads") or {}).get(spec["head"])
        if sub:
            return float(sub.get(spec["sub_head"], 0.0) or 0.0)
        # before the head is split (A-PF-10, 1959-): the sub-head's opening share of the head (payroll.yaml split)
        return float((budget.get("heads") or {}).get(spec["head"], 0.0) or 0.0) * float(spec.get("fallback_share", 0.0))
    return float((budget.get("heads") or {}).get(spec["head"], 0.0) or 0.0)


def spending(p: dict, budget: dict, econ: dict, econ_prev: dict | None) -> dict:
    """A-RS-2, A-RS-3: nominal research and extension spending (Rs lakh) by performer and field."""
    F = p["fields"]
    gdp_lakh = float(econ.get("gdp_crore", 0.0)) * 100.0
    va = np.array([float(econ.get(f"va_{f}", 0.0)) for f in F]) / 100.0 * gdp_lakh
    by = {}
    for name, spec in (p.get("performers") or {}).items():
        by[name] = _head(budget, spec) * float(spec["share"]) * _split(spec.get("fields"), F, va)
    cp = p.get("companies") or {}
    inten = np.array([float((cp.get("intensity") or {}).get(f, 0.0)) for f in F])
    fin = np.ones(len(F))
    if econ_prev:
        def real(e, f):
            return float(e.get(f"va_{f}", 0.0)) * float(e.get("gdp_crore", 0.0)) / max(float(e.get("cpi", 1.0)), 1e-9)
        g = np.array([real(econ, f) / real(econ_prev, f) - 1.0 if real(econ_prev, f) > 0 else 0.0 for f in F])
        fin = np.maximum(1.0 + g, 0.0) ** float(cp.get("finance_elasticity", 1.0))
    by["companies"] = inten * va * (1.0 + float(cp.get("tax_credit", 0.0))) * float(cp.get("competition", 1.0)) \
        * float(cp.get("appropriability", 1.0)) * fin
    ex = p.get("extension") or {}
    ext = _head(budget, ex) * float(ex.get("share", 0.0)) * _split(ex.get("fields"), F, va)
    return {"by": by, "ext": ext, "va": va, "gdp_lakh": gdp_lakh}


def staff(p: dict, nominal: float, cpi_rel: float, stock: dict | None) -> dict:
    """A-RS-4: research posts by type against the supply the education stock offers; fill <= 1."""
    s = p["staff"]
    posts_total = nominal * float(s["staff_share"]) / (float(s["cost_per_worker_lakh"]) * max(cpi_rel, 1e-9))
    posts = {k: posts_total * float(v) for k, v in s["mix"].items()}
    supply, fill = {}, {}
    lv = (stock or {}).get("persons_k_15_59_div_level")
    for k in posts:
        if lv:
            n = sum(float(d.get(l, 0.0)) for d in lv.values() for l in s["supply_levels"][k]) * 1000.0
            supply[k] = n * float(s["available_share"][k]) * (1.0 - float(s.get("brain_drain", 0.0)))
        else:
            supply[k] = posts[k]                     # no stock: no shortage
        fill[k] = min(1.0, supply[k] / posts[k]) if posts[k] > 0 else 1.0
    f = min(fill.values()) if fill else 1.0
    pay = max(1.0, 1.0 / max(f, 1e-9)) ** (1.0 / float(s["pay_elasticity"]))
    return {"posts": posts, "supply": supply, "fill": f, "pay_index": pay,
            "real_mult": float(s["staff_share"]) * f + (1.0 - float(s["staff_share"]))}


class Research(BaseEngine):
    key = "research"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("education",)
    reads = ("~econ.budget", "~econ.year", "~education.stock")
    writes = ("research.year",)
    posts = ()

    def __init__(self) -> None:
        self.st: dict | None = None          # opening and stocks
        self.log: dict = {}
        self.econ_prev: dict | None = None
        self._cat = None

    # ------------------------------------------------------------------
    def step(self, world, tick: Tick, due: list, rng) -> Result:
        if tick.month != 1:
            return Result()
        lag = getattr(world, "lag", {})
        budget, econ = lag.get("econ.budget"), lag.get("econ.year")
        if not budget or not econ:
            return Result()
        p = par(world, tick.label)
        F = p["fields"]
        sp = spending(p, budget, econ, self.econ_prev)
        nominal = sum(sp["by"].values())                                     # (F,) Rs lakh
        cpi = float(econ.get("cpi", 1.0))
        opening = self.st is None
        if opening:
            self._open(p, sp, nominal, cpi, econ, lag.get("education.stock"), tick)
        st = self.st
        cpi_rel = cpi / st["cpi0"]
        sf = staff(p, float(nominal.sum()), cpi_rel, lag.get("education.stock"))
        R = nominal / cpi_rel * sf["real_mult"]
        E = sp["ext"] / cpi_rel
        y_real = float(econ.get("gdp_crore", 0.0)) / max(cpi, 1e-9)
        scale = y_real / st["y_real0"]
        R_base, E_base = np.asarray(st["R0"]) * scale, np.asarray(st["E0"]) * scale
        if int(float(p["knowledge"].get("hold_at_base", 0))):
            R, E = R_base.copy(), E_base.copy()
        kn = p["knowledge"]
        d, de = float(kn["delta"]), float(kn["extension_delta"])
        K = (1 - d) * np.asarray(st["K"]) + R
        Kb = (1 - d) * np.asarray(st["Kb"]) + R_base
        X = (1 - de) * np.asarray(st["X"]) + E
        Xb = (1 - de) * np.asarray(st["Xb"]) + E_base
        eps, epx = np.asarray(st["eps"]), np.asarray(st["eps_ext"])
        def lr(a, b):
            return np.where((a > 0) & (b > 0), np.log(np.maximum(a, 1e-300) / np.maximum(b, 1e-300)), 0.0)
        lnZ = eps * lr(K, Kb) + epx * lr(X, Xb)
        lnZ_prev, lnV_prev = np.asarray(st["lnZ"]), np.asarray(st["lnV"], float)
        base_contrib = eps * lr(Kb, np.asarray(st["Kb"])) + epx * lr(Xb, np.asarray(st["Xb"]))   # research's part of the base TFP (design 4.5)
        y = tick.year - 1
        if opening:                                     # the opening year is the calibration year: stocks at their opening, no draws
            K, Kb, X, Xb, lnZ, base_contrib = (np.asarray(st[k], float) for k in ("K", "Kb", "X", "Xb", "lnZ", "lnZ"))
            var, lnV, adapt = [], np.asarray(st["lnV"], float), []
        else:
            var, lnV = self._variants(p, y, K, st)
            adapt = self._adaptations(p, y, K, Kb)
        st.update(K=K.tolist(), Kb=Kb.tolist(), X=X.tolist(), Xb=Xb.tolist(), lnZ=lnZ.tolist(), lnV=lnV.tolist())
        tot = float(nominal.sum() + sp["ext"].sum())
        pub = sum(float(v.sum()) for k, v in sp["by"].items() if k != "companies")
        rec = {"year": y, "fields": F,
               "spend_lakh": {k: round(float(v.sum()), 3) for k, v in sp["by"].items()} | {"extension": round(float(sp["ext"].sum()), 3)},
               "spend_field_lakh": {f: round(float(nominal[i]), 3) for i, f in enumerate(F)},
               "rd_gdp_pct": round(100.0 * float(nominal.sum()) / max(sp["gdp_lakh"], 1e-9), 4),
               "company_share": round(float(sp["by"]["companies"].sum()) / max(float(nominal.sum()), 1e-9), 4),
               "government_share": round(pub / max(float(nominal.sum()), 1e-9), 4),
               "staff": {k: {"posts": round(sf["posts"][k], 1), "supply": round(sf["supply"][k], 1)} for k in sf["posts"]},
               "staff_fill": round(sf["fill"], 4), "research_pay_index": round(sf["pay_index"], 4),
               "K": dict(zip(F, np.round(K, 3).tolist())), "K_base": dict(zip(F, np.round(Kb, 3).tolist())),
               "lnZ": dict(zip(F, lnZ.tolist())), "dlnZ": dict(zip(F, (lnZ - lnZ_prev).tolist())),
               "lnZ_variants": dict(zip(F, lnV.tolist())), "dlnV": dict(zip(F, (lnV - lnV_prev).tolist())),
               "base_tfp_from_research": dict(zip(F, base_contrib.tolist())),
               "variants": var, "adaptations": adapt, "total_lakh": round(tot, 3)}
        self.log[str(y)] = {k: rec[k] for k in ("spend_lakh", "rd_gdp_pct", "company_share", "staff_fill", "variants", "adaptations")}
        self.econ_prev = {k: econ[k] for k in econ if k == "gdp_crore" or k == "cpi" or k.startswith("va_")}
        world.put("research.year", rec, self.key)
        ind = {"rs_rd_gdp_pct": rec["rd_gdp_pct"], "rs_company_share_pct": round(100 * rec["company_share"], 2),
               "rs_staff_fill": rec["staff_fill"], "rs_lnZ_mean_pct": round(100 * float(lnZ.mean()), 4)}
        return Result(indicators=ind, assumptions=["A-RS-1", "A-RS-2", "A-RS-3", "A-RS-4", "A-RS-5", "A-RS-6"])

    def _open(self, p, sp, nominal, cpi, econ, stock, tick) -> None:
        """A-RS-5, A-RS-6: opening stocks at the steady state of opening research, eps from the literature's marginal returns."""
        sf = staff(p, float(nominal.sum()), 1.0, stock)
        R0 = nominal * sf["real_mult"]
        E0 = sp["ext"].copy()
        kn, rt = p["knowledge"], p["returns"]
        g = float(kn["opening_growth"])
        K0 = R0 / (float(kn["delta"]) + g)
        X0 = E0 / (float(kn["extension_delta"]) + g)
        agri = set(p["agri_fields"])
        irr = np.array([float(rt["irr_agri"] if f in agri else rt["irr_other"]) for f in p["fields"]])
        Y = np.maximum(sp["va"], 1e-9)                                     # value added, Rs lakh (opening prices)
        eps = irr * K0 / Y
        eps_ext = np.where([f in agri for f in p["fields"]], float(rt["irr_extension"]) * X0 / Y, 0.0)
        z = np.zeros(len(p["fields"]))
        self.st = {"opened": tick.label, "cpi0": cpi, "y_real0": float(econ.get("gdp_crore", 0.0)) / max(cpi, 1e-9),
                   "R0": R0.tolist(), "E0": E0.tolist(), "K": K0.tolist(), "Kb": K0.tolist(), "K0": K0.tolist(),
                   "X": X0.tolist(), "Xb": X0.tolist(), "eps": eps.tolist(), "eps_ext": eps_ext.tolist(),
                   "lnZ": z.tolist(), "lnV": z.tolist()}

    def _draw(self, p, y: int, i: int, salt: int) -> np.random.Generator:
        return np.random.default_rng([int(p.get("seed", 0)), y, i, salt])

    def _variants(self, p, y: int, K: np.ndarray, st: dict):
        """A-RS-8: rare local variants by agricultural field; the expected gain at the base hazard is netted off every year."""
        v = p["variants"]
        lnV = np.asarray(st.get("lnV") or np.zeros(len(K)), float).copy()
        out = []
        K0 = np.asarray(st["K0"], float)
        mean_gain = 0.5 * (float(v["gain_min"]) + float(v["gain_max"]))
        for i, f in enumerate(p["fields"]):
            if f not in p["agri_fields"] or K0[i] <= 0:
                continue
            h = float(v["base_hazard"]) * K[i] / K0[i]
            hb = float(v["base_hazard"]) * float(np.asarray(st["Kb"])[i]) / K0[i]
            r = self._draw(p, y, i, 1)
            u, gu = r.random(), r.random()
            lnV[i] -= hb * mean_gain
            if u < min(h, 1.0):
                gain = float(v["gain_min"]) + gu * (float(v["gain_max"]) - float(v["gain_min"]))
                lnV[i] += gain
                out.append({"field": f, "gain": round(gain, 4), "origin": "local", "source": "S: research engine (A-RS-8)"})
        return out, lnV

    def _adaptations(self, p, y: int, K: np.ndarray, Kb: np.ndarray) -> list[dict]:
        """A-RS-7: techniques of the field arriving within `window` years come next year with hazard x ln(K / K_base) (0 at base)."""
        a = p["adaptation"]
        ex = np.where((K > 0) & (Kb > 0), np.log(np.maximum(K, 1e-300) / np.maximum(Kb, 1e-300)), 0.0)
        if (ex <= 0).all():
            return []
        try:
            from ...prod import catalog
            from ...prod.catalog import SECTORS
            if getattr(self, "_cat", None) is None:
                cpar = catalog.load_params()
                self._cat = (catalog.load(cpar), cpar)
            cat, cpar = self._cat
            fy = cat.first_year("sovereign", cpar)
        except Exception:
            return []
        known = [np.asarray(getattr(cat, k), float) for k in ("world_first", "india_first", "sov_first") if getattr(cat, k, None) is not None]
        exists = np.min([np.where(a > 0, a, 99999) for a in known], axis=0) if known else np.full(len(fy), 99999)
        fidx = {f: i for i, f in enumerate(p["fields"])}
        out = []
        for t, tid in enumerate(cat.tech_ids):
            s = SECTORS[cat.sector_of[cat.good_of[t]]]
            if s not in fidx or not (y + 1 < fy[t] <= y + int(a["window"])) or exists[t] > y + 1:   # adapted, not invented: it must exist somewhere
                continue
            h = float(a["hazard"]) * max(ex[fidx[s]], 0.0)
            if h > 0 and self._draw(p, y, t, 2).random() < min(h, 1.0):
                out.append({"tech": tid, "field": s, "from_year": int(fy[t]), "to_year": y + 1})
        return out

    # ------------------------------------------------------------------
    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "research.json").write_text(json.dumps({"st": self.st, "log": self.log, "econ_prev": self.econ_prev}, indent=1),
                                              encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = folder / "research.json"
        if f.exists():
            d = json.loads(f.read_text(encoding="utf-8"))
            self.st, self.log, self.econ_prev = d.get("st"), d.get("log", {}), d.get("econ_prev")
