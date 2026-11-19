"""J1 crime, police and justice (sim/design/D38-crime-justice.md, D27 phase 4), first cut by division. Phase `social`, monthly. Off to 1958,
shadow from 1959-01. Every draw uses the engine's own generator (hashed from the month and a salt, the abkari pattern), never the World's, so
J1 cannot move another engine's draws.

Each month (A-CJ-*, sim/ENGINES.md):
  crime      true offences by division and type: base x population x exp(sum beta (x - x0)) x (deterrence / opening)^-eps over
             unemployment, poverty, alcohol (abkari), communal tension (K4), literacy; the base is solved so the opening recorded rate is
             the target (A-CJ-2, A-CJ-10, A-CJ-11)
  reporting  recorded ~ Poisson(true x r), r = r0 x access^a x literacy^b x trust^c x registration (A-CJ-3)
  police     civil police = payroll's filled police posts x (1 - armed share); clearance = min(1, capacity / inflow)^theta x skill (A-CJ-4)
  force      each strike, hartal, protest or riot on the bus draws dispersal, lathi charge or firing; firing deaths a capped negative binomial;
             custodial deaths on the prisoners; the abuse record decays (A-CJ-5)
  killings   inter-party killings by division, a Hawkes process (A-CJ-7)
  courts     criminal filings = charge-sheets; civil filings by population and income; disposals by judges; delay = pending / disposals;
             conviction falls with delay (A-CJ-8)
  prisons    undertrials and convicts against capacity (A-CJ-9)

Links: `channels`. Not built yet (D38 section 9): the taluk grid, movement actions from politics.movements, repression, abuse_grievance,
order_approval, firing (the hazards row), firms_order, payroll_cadres, proposals, k4, labour; preventive detention.
"""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path

import numpy as np

from ... import paths, yamlcache
from ..contract import BaseEngine, Result, Tick
from ..levers import overlay

FILE = paths.SIM / "params" / "justice.yaml"
DIVS = ("travancore", "cochin", "malabar", "canara")
DRIVERS = ("unemployment", "poverty", "alcohol", "tension", "literacy")
RESP = ("dispersal", "lathi_charge", "firing")


def base() -> dict:
    return yamlcache.load(FILE) or {}


def par(world, label: str) -> dict:
    eng = getattr(world, "by_key", {}).get("params") if world is not None else None
    p, _ = overlay(base(), getattr(eng, "tree", None), "justice", label)
    return p


def live(world, name: str, label: str) -> bool:
    v = ((par(world, label).get("links") or {}).get(name) or {}).get("live_from", 9999)
    return int(label[:4]) >= int(float(v))


def read(world, label: str, name: str, path: str):
    if world is None or not live(world, name, label):
        return None
    return getattr(world, "lag", {}).get(path)


def _rng(label: str, salt: str) -> np.random.Generator:
    return np.random.default_rng(int(hashlib.sha256(f"justice:{label}:{salt}".encode()).hexdigest()[:12], 16))


def _get(world, key, who, default=None):
    try:
        v = world.get(key, who)
        return default if v is None else v
    except KeyError:
        return default


def div_shares(N=None) -> dict:
    """Population share by division: demography's taluk stock when given, else the 2011 base map (C)."""
    from .demography import Geo
    b = Geo().base
    if N is not None:
        pop = np.asarray(N).reshape(np.asarray(N).shape[0], -1).sum(axis=1)[: len(b)]
    else:
        pop = b["pop2011"].to_numpy(dtype=float)
    out = {d: float(pop[(b["division"] == d).to_numpy()[: len(pop)]].sum()) for d in DIVS}
    t = sum(out.values())
    return {d: v / t for d, v in out.items()}


def response_weights(p: dict, size: float, armed_ratio: float, radical: float = 1.0) -> dict:
    """A-CJ-5: weights of dispersal, lathi charge and firing for an event of `size` persons."""
    f = p["force"]
    w = dict(f["base_weights"])
    w["firing"] = (float(w["firing"]) * float(f["restraint"]) / 0.6 * (0.5 + 0.5 * radical) * (max(size, 1.0) / float(f["size_ref"])) ** float(f["size_exp"])
                   * max(armed_ratio, 1e-6) ** float(f["armed_exp"]) * float(f["orders"]))
    t = sum(float(v) for v in w.values())
    return {k: float(w[k]) / t for k in RESP}


def hawkes_step(H: float, mu_month: float, alpha: float, tau: float, rng) -> tuple[int, float]:
    """A-CJ-7: one month; rate = mu + H / tau; each killing adds alpha to H (branching ratio alpha); H decays by exp(-1/tau)."""
    rate = mu_month + H / tau
    k = int(rng.poisson(rate))
    return k, H * math.exp(-1.0 / tau) + alpha * k


class Justice(BaseEngine):
    key = "justice"
    cadence = frozenset({"M"})
    phase = "social"
    after = ("households", "labour", "community", "society_v2", "abkari", "land", "payroll", "society")
    reads = ("population.total", "~demography.N", "~econ.year", "households.month", "~abkari.month", "~society_v2.month", "~society.literacy",
             "payroll.year", "~labour.month")
    writes = ("justice.month", "justice.year")
    posts = ()
    handles = ("strike", "hartal", "protest", "riot")

    def __init__(self) -> None:
        self.st: dict | None = None
        self.queue: list = []

    def handle(self, world, tick: Tick, event: dict, rng) -> Result:
        p = par(world, tick.label)
        if tick.label >= str(p.get("shadow_from", "1959-01")):
            size = event.get("size") or {}
            n = next((float(v) for v in size.values() if isinstance(v, (int, float))), None)
            self.queue.append({"kind": event.get("kind"), "id": event.get("id"), "size": n, "division": event.get("division")})
        return Result()

    def _unemployment(self, world, p, year: int, ey: dict):
        """A-D42-O04: from `unemployment_from_labour` the owner's rate (`~labour.month unemployment_rate`, in per cent); econ.year's own
        unemployment_pct before (econ's labour force is 3.5% larger: 7.67% against 5.09% in December 1958)."""
        if int(year) >= int(float(p.get("unemployment_from_labour", 9999))):
            u = (_get(world, "~labour.month", self.key, {}) or {}).get("unemployment_rate")
            return None if u is None else 100.0 * float(u)
        return ey.get("unemployment_pct")

    def _x(self, world, p=None, year: int = 0) -> dict:
        ey = _get(world, "~econ.year", self.key, {}) or {}
        hm = _get(world, "households.month", self.key, {}) or {}
        ab = _get(world, "~abkari.month", self.key, {}) or {}
        sv = _get(world, "~society_v2.month", self.key, {}) or {}
        pop = float(_get(world, "population.total", self.key, 0.0) or 0.0)
        tot = ab.get("totals") if isinstance(ab.get("totals"), dict) else ab
        pg = float(tot.get("arrack_pg", 0.0) or 0.0) + float(tot.get("illicit_pg", 0.0) or 0.0)
        lit = _get(world, "~society.literacy", self.key, None)
        x = {"unemployment": self._unemployment(world, p or {}, year, ey), "poverty": hm.get("poverty_pct"),
             "alcohol": math.log(pg / max(pop, 1.0)) if pg > 0 else None,
             "tension": float(sv["tension_index"].get("hindu_muslim", 1.0)) - 1.0 if sv.get("tension_index") else None,
             "literacy": lit}
        return {k: (None if v is None else float(v)) for k, v in x.items()}       # None: the source has not published (the driver opens when it does)

    def _police(self, world) -> float:
        cad = ((_get(world, "payroll.year", self.key, {}) or {}).get("cadres") or {}).get("police") or {}
        v = float(cad.get("filled", cad.get("posts", 0.0)) or 0.0)
        if v <= 0:                                                   # payroll publishes after the opening month: its posts0 (C) until then
            v = float(((yamlcache.load(paths.SIM / "params" / "payroll.yaml") or {}).get("cadres") or {}).get("police", {}).get("posts0", 0.0))
        return v

    def _open(self, world, p, pop, x, police) -> dict:
        o, T = p["opening"], p["types"]
        rec_month = float(o["recorded_per_lakh_year"]) * pop / 1e5 / 12.0
        true = {k: rec_month * float(o["mix"][k]) / float(o["reporting"][k]) for k in T}       # expected true offences a month, statewide
        cs = rec_month * float(p["police"]["clearance0"])
        c = p["courts"]
        civil = float(c["civil_per_lakh_year"]) * pop / 1e5 / 12.0
        disp_per_judge = (cs + civil) / float(c["judges"])                                       # disposals = filings at the opening
        pend = (cs + civil) * 12.0 * float(c["delay0_years"])
        conv = cs * float(c["conviction0"])
        pr = p["prisons"]
        convicts = conv * float(pr["sentence_months"])
        under = cs * float(pr["remand_share"]) * 12.0 * float(c["delay0_years"])
        return {"x0": dict(x), "true0": true, "pop0": pop, "police0": max(police, 1.0), "lit0": x["literacy"],
                "cap_per_officer": rec_month * float(p["police"]["clearance0"]) ** (1.0 / float(p["police"]["theta"])) / max(police * (1 - float(p["police"]["armed_share"])), 1.0),
                "disp_per_judge": disp_per_judge, "pending": pend, "civil0": civil, "convicts": convicts, "under": under,
                "capacity": convicts + under, "D0": None, "H": {d: 0.0 for d in DIVS}, "abuse": {d: 0.0 for d in DIVS}, "year_acc": {}, "inc0": None}

    def step(self, world, tick: Tick, due: list, rng) -> Result:
        p = par(world, tick.label)
        if tick.label < str(p.get("shadow_from", "1959-01")):
            self.queue = []
            return Result()
        pop = float(_get(world, "population.total", self.key, 0.0) or 0.0)
        x = self._x(world, p, tick.year)
        police = self._police(world)
        if self.st is None:
            self.st = self._open(world, p, pop, x, police)
        st, T = self.st, p["types"]
        for dv in DRIVERS:                                            # A-CJ-2: only changes from a driver's first published value carry beta
            if st["x0"].get(dv) is None and x[dv] is not None:
                st["x0"][dv] = x[dv]
                if dv == "literacy":
                    st["lit0"] = x[dv]
            if x[dv] is None:
                x[dv] = st["x0"].get(dv)
        if police <= 0:
            police = st["police0"]
        sh = div_shares(_get(world, "~demography.N", self.key, None))
        # police and clearance (A-CJ-4)
        pol = p["police"]
        civil = police * (1.0 - float(pol["armed_share"]))
        access = police / pop / (st["police0"] / st["pop0"]) if pop > 0 else 1.0
        trust = math.exp(-float(p["reporting"]["k_abuse"]) * sum(st["abuse"].values()) / max(pop / 1e6, 1e-9))
        rep = p["reporting"]
        litr = x["literacy"] / st["lit0"] if st.get("lit0") and x["literacy"] else 1.0
        rmult = (access ** float(rep["a_access"]) * litr ** float(rep["b_literacy"])
                 * trust ** float(rep["c_trust"]) * float(rep["registration"]))
        # courts' delay and conviction from the stocks (A-CJ-8)
        c = p["courts"]
        disp_cap = float(c["judges"]) * st["disp_per_judge"]
        delay = st["pending"] / max(disp_cap * 12.0, 1e-9)
        conviction = float(c["conviction0"]) * math.exp(-float(c["delay_conviction"]) * (delay - float(c["delay0_years"])))
        # true crime (A-CJ-2)
        b = p["crime"]["beta"]
        exp_true, exp_rec = {}, {}
        cap = civil * st["cap_per_officer"]
        prev_rec = st.get("rec_prev") or sum(st["true0"][k] * float(p["opening"]["reporting"][k]) for k in T)
        clearance = min(1.0, cap / max(prev_rec, 1e-9)) ** float(pol["theta"]) * float(pol["skill"])
        D = clearance * conviction * (1.0 / (1.0 + delay)) ** float(p["crime"]["delta"])
        if st["D0"] is None:
            st["D0"] = D
        for k in T:
            z = sum(float(b[dv][k]) * (x[dv] - st["x0"][dv]) for dv in DRIVERS if x[dv] is not None and st["x0"].get(dv) is not None)
            lam = st["true0"][k] * pop / st["pop0"] * math.exp(z) * (D / st["D0"]) ** (-float(p["crime"]["eps"][k]))
            exp_true[k] = lam
            exp_rec[k] = lam * min(1.0, float(p["opening"]["reporting"][k]) * rmult)
        g = _rng(tick.label, "crime")
        rec = {d: {k: int(g.poisson(exp_rec[k] * sh[d])) for k in T} for d in DIVS}
        tot_rec = sum(sum(v.values()) for v in rec.values())
        st["rec_prev"] = sum(exp_rec.values())
        cleared = tot_rec * clearance
        # courts and prisons (A-CJ-8, A-CJ-9)
        ey = _get(world, "~econ.year", self.key, {}) or {}
        inc = float(ey.get("gdp_crore", 0.0) or 0.0) / max(float(ey.get("cpi", 1.0) or 1.0), 1e-9) / max(pop, 1.0)
        if st["inc0"] is None:
            st["inc0"] = inc if inc > 0 else 1.0
        civil_f = st["civil0"] * pop / st["pop0"] * (inc / st["inc0"] if inc > 0 else 1.0) ** float(c["civil_income_exp"])
        filings = cleared + civil_f
        disposed = min(st["pending"] + filings, disp_cap)
        st["pending"] = st["pending"] + filings - disposed
        convictions = disposed * cleared / max(filings, 1e-9) * conviction
        pr = p["prisons"]
        st["convicts"] += convictions - st["convicts"] / float(pr["sentence_months"])
        st["under"] = cleared * float(pr["remand_share"]) * 12.0 * delay
        prisoners = st["convicts"] + st["under"]
        occ = prisoners / max(st["capacity"], 1e-9)
        # force (A-CJ-5)
        f = p["force"]
        gf = _rng(tick.label, "force")
        armed_ratio = float(pol["armed_share"]) / 0.18
        force = []
        for ev in self.queue:
            size = float(ev["size"] or f["size_ref"]) * float(f["kinds"].get(ev["kind"], 1.0))
            w = response_weights(p, size, armed_ratio)
            r = RESP[int(gf.choice(3, p=[w[k] for k in RESP]))]
            deaths = 0
            if r == "firing":
                m, k_ = float(f["deaths_mean"]), float(f["deaths_dispersion"])
                deaths = int(min(float(f["deaths_cap"]), gf.negative_binomial(k_, k_ / (k_ + m))))
            dv = ev.get("division") if ev.get("division") in DIVS else DIVS[int(gf.choice(4, p=[sh[d] for d in DIVS]))]
            force.append({"event": ev["id"], "kind": ev["kind"], "division": dv, "response": r, "deaths": deaths, "repression": float(f["repression"][r])})
        self.queue = []
        cust = int(gf.poisson(prisoners * float(f["custodial_rate"]) / 1000.0 / 12.0 * max(occ, 0.0) ** float(f["overcrowd_exp"])))
        dec = math.exp(-1.0 / float(f["abuse_tau_months"]))
        st["abuse"] = {d: v * dec for d, v in st["abuse"].items()}
        for e in force:
            st["abuse"][e["division"]] += e["deaths"]
        if cust:
            for d in DIVS:
                st["abuse"][d] += cust * sh[d]
        # political killings (A-CJ-7)
        pv = p["political_violence"]
        gk = _rng(tick.label, "killings")
        kills = {}
        for d in DIVS:
            kills[d], st["H"][d] = hawkes_step(st["H"][d], float(pv["mu0"][d]) / 12.0, float(pv["alpha"]), float(pv["tau_months"]), gk)
        # publish
        rate = tot_rec * 12.0 / max(pop, 1.0) * 1e5
        violent = sum(rec[d][k] for d in DIVS for k in ("murder", "violent", "robbery", "riots")) * 12.0 / max(pop, 1.0) * 1e5
        fire_d = sum(e["deaths"] for e in force)
        acc = st["year_acc"]
        for k_, v in (("recorded", tot_rec), ("true", sum(exp_true.values())), ("firing_deaths", fire_d), ("custodial_deaths", cust),
                      ("killings", sum(kills.values())), ("firings", sum(1 for e in force if e["response"] == "firing")), ("force_events", len(force))):
            acc[k_] = acc.get(k_, 0.0) + v
        for d in DIVS:
            acc.setdefault("killings_by_div", {}).setdefault(d, 0)
            acc["killings_by_div"][d] += kills[d]
        hist = (st.get("hist12") or []) + [{"fire": fire_d, "cust": cust, "kill": sum(kills.values())}]
        st["hist12"] = hist[-12:]
        f12 = sum(h["fire"] for h in st["hist12"]); c12 = sum(h["cust"] for h in st["hist12"]); k12 = sum(h["kill"] for h in st["hist12"])
        month = {"label": tick.label, "recorded": rec, "recorded_total": tot_rec, "true_expected": {k: round(v, 2) for k, v in exp_true.items()},
                 "recorded_per_lakh_year": round(rate, 2), "violent_per_lakh_year": round(violent, 2), "reporting_mult": round(rmult, 5),
                 "police": round(police, 0), "civil_police": round(civil, 0), "police_per_1000": round(police / max(pop, 1.0) * 1000.0, 4),
                 "clearance": round(clearance, 4), "conviction": round(conviction, 4), "deterrence_index": round(D / st["D0"], 5), "trust": round(trust, 5),
                 "court_pending": round(st["pending"], 0), "court_delay_years": round(delay, 4), "prisoners": round(prisoners, 0),
                 "prison_occupancy": round(occ, 4), "force": force, "custodial_deaths": cust, "killings": kills,
                 "channels": {"crime_rate": round(rate, 2), "violent_crime_rate": round(violent, 2), "police_per_1000": round(police / max(pop, 1.0) * 1000.0, 4),
                              "clearance": round(clearance, 4), "court_delay_years": round(delay, 4), "firing_deaths_12m": f12,
                              "custodial_deaths_12m": c12, "political_killings_12m": k12, "prison_occupancy": round(occ, 4)}}
        world.put("justice.month", month, self.key)
        if tick.month == 12:
            world.put("justice.year", {"year": tick.year, **{k: (round(v, 1) if isinstance(v, float) else v) for k, v in acc.items()},
                                       "recorded_per_lakh": round(acc.get("recorded", 0.0) / max(pop, 1.0) * 1e5, 2)}, self.key)
            st["year_acc"] = {}
        return Result(indicators={"cj_recorded_per_lakh": round(rate, 1), "cj_clearance": round(clearance, 3), "cj_court_delay_y": round(delay, 3),
                                  "cj_prison_occ": round(occ, 3), "cj_firing_deaths": fire_d, "cj_custodial_deaths": cust,
                                  "cj_killings": sum(kills.values()), "cj_force_events": len(force)},
                      assumptions=["A-CJ-2", "A-CJ-3", "A-CJ-4", "A-CJ-5", "A-CJ-7", "A-CJ-8", "A-CJ-9", "A-CJ-10", "A-CJ-11"])

    def save(self, folder: Path) -> None:
        if self.st is None:
            return
        Path(folder).mkdir(parents=True, exist_ok=True)
        (Path(folder) / "justice.json").write_text(json.dumps({"st": self.st, "queue": self.queue}, default=float), encoding="utf-8")

    def load(self, folder: Path) -> None:
        f = Path(folder) / "justice.json"
        if f.exists():
            d = json.loads(f.read_text(encoding="utf-8"))
            self.st, self.queue = d["st"], d.get("queue", [])
