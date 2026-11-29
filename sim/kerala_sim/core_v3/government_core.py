"""government_core (domain 3a): wraps the legacy government agent (kerala_sim.world.engines.government.Government, weights in params/government.yaml)
as a library behind a small facade of the World. Only its decision passes are run (the problem channels, the issue salience, the executive pass every
month, the legislative pass in the months of params/government.yaml passes.legislative_months, and release of executive measures after their lead
months); its budget and finance passes are replaced by fiscal_core. Its bills go to legislature_core.introduce (with the catalogue id, so the Act
carries the catalogue entry effects); its executive adoptions are enacted at once through legislature_core.enact_catalogue (policy:<id>).
The agent state at 1961-12 (in force list, adopted dates, salience, bias, family) is cached from the approved World (core_v3_out/gov_1961-12.pkl).
Channels it cannot read from v3 are left out, so conditions on them are false (held: land channels, community pressure, firms, infra)."""
from __future__ import annotations

import pickle
from pathlib import Path

from ..world.contract import Result, Tick
from .cuts import DEFAULT, cache

CACHE = Path(__file__).resolve().parents[2] / "core_v3_out" / "gov_1961-12.pkl"


def load_gov(cut: str = DEFAULT):
    path = cache("gov", cut, CACHE)                                        # V3-73: keyed by the cut
    if not path.is_file():
        from .cuts import world as world_at
        g = world_at(cut).by_key["government"]
        g.cat = None
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps(g, protocol=4))
    g = pickle.loads(path.read_bytes())
    g.stop_on_fork = False
    return g


class _Pol:
    def __init__(self, pw):
        self.pw = pw


class _Leg:
    def __init__(self, leg):
        self.leg = leg


class Facade:
    """The parts of the World the agent decision passes read."""
    def __init__(self):
        self.vals: dict = {}
        self.by_key: dict = {}
        self.steer = None
        self.halt = None
        self.lag: dict = {}
        self.tick = None

    def get(self, path, key=None):
        if path not in self.vals:
            raise KeyError(path)
        return self.vals[path]

    def put(self, *a, **k):
        pass

    def param(self, name, label=None):
        raise KeyError(name)


class GovernmentCore:
    name = "government_core"

    def calibrate(self, sim) -> None:
        self.gov = load_gov(sim.cut)
        self.fac = Facade()
        self.proposed: list[dict] = []
        self.adopted: list[dict] = []

    def _facade(self, sim) -> Facade:
        s, h, m = sim.state, sim.state.hist, sim.m
        f = self.fac
        pol = getattr(sim, "politics", None)
        f.by_key = {}
        if pol is not None and getattr(pol, "pw", None) is not None:
            f.by_key["politics"] = _Pol(pol.pw)
        if getattr(sim, "legislature", None) is not None:
            f.by_key["legislature"] = _Leg(sim.legislature.leg)
        fy = (h.get("fy") or [])[-12:]
        v = {}
        if m.get("unrest") is not None:
            v["politics.unrest"] = float(m["unrest"])
        v["labour.month"] = {"active": True, "unemployment_rate": float(m.get("unemp_rate", 0.0)), "striking": bool((m.get("labour") or {}).get("striking", False))}
        v["rbk.sheet"] = {"cover_months": float(m.get("cover", 0.0))}
        fy_rs = h.get("fy_rs") if m.get("econ_rs_fiscal") is not None else None   # Milestone 7, econ_rs.mode 2: the Rust Treasury
        if fy_rs is not None and len(fy_rs) >= 6:
            v["econ.budget"] = {"revenue": float(sum(x[0] for x in fy_rs)), "expenditure": float(sum(x[1] for x in fy_rs))}
        elif len(fy) >= 6:
            v["econ.budget"] = {"revenue": float(sum(x[0] for x in fy)), "expenditure": float(sum(x[1] for x in fy))}
        if m.get("econ_rs_fiscal") is not None:
            v["econ_rs.fiscal"] = dict(m["econ_rs_fiscal"])
        v.update(h.get("facade_ch") or {})                                        # V3-200: community.pressure, identity.pressure ... (lagged a month, like the legacy `~` reads)
        f.vals = v
        return f

    def step(self, sim) -> None:
        s = sim.state
        g = self.gov
        tick = Tick(int(s.label[:4]), int(s.label[5:7]))
        w = self._facade(sim)
        w.tick = tick
        res = Result()
        rng = sim.rng("government")
        if not g.in_force:
            g.in_force = sorted(g._cat().in_force(tick.label))
        gr = getattr(sim, "groups", None)
        if gr is not None and float(sim.L("groups.on")) > 0:        # V3-57: the interest groups' clout as a steering weight on the agent's bill choice (off by default)
            g._steer_bias = gr.bias(sim)
        g._ch = g._channels(w, tick)
        g._salience_update(w, tick, g._ch)
        g._ch.update({f"salience_{i}": val for i, val in g.salience.items()})
        g._release_exec(tick, res, None)
        choices, forks = [], []
        fb = getattr(self, "forbid", None)                                       # V3-75: the steer's forbid directives (legacy B2), this month
        if fb:
            g._steer_forbid = tuple(k for k, until in fb if not until or tick.label < until)
        g._executive(w, tick, rng, res, choices, forks)
        if tick.month in g.cfg["passes"]["legislative_months"]:
            g._legislative(w, tick, rng, res, choices, forks)
        leg = getattr(sim, "legislature", None)
        for f in res.bus:
            k = f.get("kind")
            if leg is None or not f.get("policy"):
                continue
            if k == "bill_introduced":
                spec = {"catalogue": f["policy"], "title": f.get("title"), "introduce": tick.label, "earliest": f.get("earliest"),
                        "controversy": f.get("controversy", 0.2), "urgency": f.get("urgency", 0.5), "priority": f.get("priority", 2),
                        "shift": f.get("shift") or {}, "clauses": (f.get("size") or {}).get("clauses", 12)}
                leg.introduce(spec)
                self.proposed.append({"label": tick.label, "id": f["policy"], "kind": "bill"})
            elif k == "policy_adopted":
                leg.enact_catalogue(sim, f["policy"])
                self.adopted.append({"label": tick.label, "id": f["policy"], "kind": "executive"})
        sim.state.hist["gov_proposals"] = len(self.proposed)
