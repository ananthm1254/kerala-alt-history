"""facades_core (V3-200): the legacy society engines community, identity and society_v2 driven from the v3 state as libraries, through a small World facade.

Each month (facades.on): community (organisation mobilisation stocks from the policies recently in force and the bills queued, hazards of campaigns), identity
(the Kerala-national loyalty and grievance by division, fed by siting and the politics identity axis) and society_v2 (caste exclusion, communal tension, caste and
religion hurt) step as in legacy. Their channels (community.pressure, community.endorse, community.tension, community.campaigns, identity.pressure, identity.state,
society_v2.month, society.literacy) are published in m["society_facades"] and, lagged one month like the legacy `~` reads, in hist["facade_ch"], which government_core
puts on its World facade (the agent's movement press term, org_* channels and identity pressure).
Inputs from v3: the agent's adopted and queued policies (government_core.gov, empty without it), the politics weights (politics_core.pw, none without it), income per head
by community (the cells, rescaled to the legacy ratios at the cutover), the community totals of the cohort demography, adult literacy (the society core's, else the
cutover value x the education core's literacy ratio). Plain run: the hazards take expectations (no campaign or protest fires; the community stock falls by the expected
halving; the expected counts are published); sim.shocks: draws on the core's own stream sim.rng("facades"). No names are generated.
Held: payroll's filled posts by community (no cadre register in v3, so society_v2's posts block stays at its cutover shares), the protest events' hand-off to politics
news, the education and land gaps (D37 section 9, held in legacy as well)."""
from __future__ import annotations

import pickle
from pathlib import Path

import numpy as np

from ..world.contract import Tick
from .cuts import DEFAULT, cache

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "facades_1961-12.pkl"
COMS = ("savarna", "avarna", "dalit", "christian", "muslim")


def load_facades(cut: str = DEFAULT) -> dict:
    path = cache("facades", cut, CACHE)
    if not path.is_file():
        from .cuts import world as world_at
        w = world_at(cut)
        c, i, s = w.by_key["community"], w.by_key["identity"], w.by_key["society_v2"]
        try:
            lit = float(w.get("society.literacy", "facades") or 0.0)
        except Exception:
            lit = 0.0
        lit = lit or float(s.st["lit_prev"])
        d = {"stock": dict(c.stock), "n": dict(i.n), "grief": dict(i.grief), "seen": sorted(i.seen), "v2": s.st, "lit0": lit}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(d, protocol=4))
    return pickle.loads(path.read_bytes())


class _Rng:
    """The plain run's generator: nothing fires (the expectation is applied after the step)."""
    def random(self):
        return 1.0


class _Gov:
    adopted_at: dict = {}
    bills: list = []


class _Pol:
    def __init__(self, pw):
        self.pw = pw


class _World:
    def __init__(self):
        self.vals: dict = {}
        self.by_key: dict = {}

    def get(self, path, key=None):
        p = path[1:] if path.startswith("~") else path
        if p not in self.vals:
            raise KeyError(path)
        return self.vals[p]

    def put(self, path, value, key=None):
        self.vals[path] = value


def _by_com(cells):
    g = np.asarray(cells.gross, float).sum(axis=(0, 1, 3))
    p = np.asarray(cells.persons, float).sum(axis=(0, 1, 3))
    return g / np.maximum(p, 1e-12), p


class FacadesCore:
    name = "facades_core"

    def calibrate(self, sim) -> None:
        from ..world.engines.community import Community
        from ..world.engines.identity import Identity
        from ..world.engines.society_v2 import SocietyV2
        d = load_facades(sim.cut)
        self.com, self.idn, self.v2 = Community(), Identity(), SocietyV2()
        self.com.stock = dict(d["stock"])
        self.idn.n, self.idn.grief, self.idn.seen = dict(d["n"]), dict(d["grief"]), set(d["seen"])
        self.v2.st = pickle.loads(pickle.dumps(d["v2"]))
        self.lit0 = float(d["lit0"])
        self.w = _World()
        inc0, p0 = _by_com(sim.state.cells)
        self.rel0 = inc0 / float((inc0 * p0).sum() / p0.sum())            # each community's income per head over the mean at the cutover
        st = self.v2.st
        gs = st["gap_s"]
        self.ratio0 = np.array([(1.0 - gs[c]) if gs[c] > 0 else (float(st["ratio_hist"][-1]) if c == "savarna" else 1.0) for c in COMS])   # the legacy ratios at the cutover

    def _literacy(self, sim) -> float:
        if getattr(sim, "society", None) is not None and "literacy" in sim.m:
            return float(sim.m["literacy"])
        from .education_core import lit_scale
        return self.lit0 * float(lit_scale(sim))

    def step(self, sim) -> None:
        if float(sim.L("facades.on")) <= 0:
            return
        s, m = sim.state, sim.m
        tick = Tick(int(s.label[:4]), int(s.label[5:7]))
        w = self.w
        gov = getattr(getattr(sim, "government", None), "gov", None)
        pol = getattr(sim, "politics", None)
        w.by_key = {"government": gov if gov is not None else _Gov()}
        if pol is not None and getattr(pol, "pw", None) is not None:
            w.by_key["politics"] = _Pol(pol.pw)
        inc, p = _by_com(s.cells)
        rel = inc / float((inc * p).sum() / p.sum()) / self.rel0
        ratio = self.ratio0 * rel
        mean = float((p / p.sum() * ratio).sum())
        w.vals["households.month"] = {"income_head_by_community": [float(x / mean) for x in ratio]}
        w.vals["society.literacy"] = self._literacy(sim)
        core = getattr(sim.demography, "core", None)
        if core is not None and getattr(core, "N", None) is not None:
            w.vals["demography.N"] = core.N
        draws = bool(sim.shocks)
        rng = sim.rng("facades") if draws else _Rng()
        cres = self.com.step(w, tick, [], rng)
        ires = self.idn.step(w, tick, [], rng)
        self.v2.step(w, tick, [], rng)
        exp_c = exp_i = 0.0
        if not draws:
            after = float(self.com.cfg["mobilisation_after_campaign"])
            for dr in cres.draws:
                pr = float(dr["p"]); exp_c += pr
                org = dr["what"].split(" ", 1)[1]
                self.com.stock[org] *= (1.0 - pr * (1.0 - after))
            exp_i = float(sum(dr["p"] for dr in ires.draws))
            w.vals["community.pressure"] = {o: round(v, 6) for o, v in self.com.stock.items()}
        keys = ("community.pressure", "community.endorse", "community.tension", "community.campaigns", "identity.pressure", "identity.state", "society_v2.month")
        ch = {k: w.vals.get(k) for k in keys if k in w.vals}
        ch["society.literacy"] = w.vals["society.literacy"]
        s.hist["facade_ch"] = ch                                           # read next month (the legacy `~` lag)
        m["society_facades"] = {"channels": ch, "campaigns": len(w.vals.get("community.campaigns") or []), "exp_campaigns": exp_c, "exp_protests": exp_i,
                                "identity_fired": len((w.vals.get("identity.state") or {}).get("fired", []))}
