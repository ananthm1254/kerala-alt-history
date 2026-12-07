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
        flag_only = "gov.flag_only" in sim.levers.t and float(sim.L("gov.flag_only")) > 0.0     # V3-395 (A27): the engine flags, the user decides
        month_flags: list[dict] = []
        for f in res.bus:
            k = f.get("kind")
            if leg is None or not f.get("policy"):
                continue
            if flag_only and k in ("bill_introduced", "policy_adopted"):
                fl = self._flag(tick, f, k, choices)
                if fl is not None:
                    month_flags.append(fl)
                    continue
            if k == "bill_introduced":
                self._introduce_bill(leg, tick, f)
            elif k == "policy_adopted":
                leg.enact_catalogue(sim, f["policy"])
                self.adopted.append({"label": tick.label, "id": f["policy"], "kind": "executive"})
        if month_flags:
            sim.state.hist.setdefault("gov_flags", []).extend(net_flags(month_flags))
        sim.state.hist["gov_proposals"] = len(self.proposed)

    def _introduce_bill(self, leg, tick, f: dict) -> None:
        spec = {"catalogue": f["policy"], "title": f.get("title"), "introduce": tick.label, "earliest": f.get("earliest"),
                "controversy": f.get("controversy", 0.2), "urgency": f.get("urgency", 0.5), "priority": f.get("priority", 2),
                "shift": f.get("shift") or {}, "clauses": (f.get("size") or {}).get("clauses", 12)}
        leg.introduce(spec)
        self.proposed.append({"label": tick.label, "id": f["policy"], "kind": "bill"})

    def _flag(self, tick, f: dict, k: str, choices: list) -> dict | None:
        """V3-395 (A27): a bill or an executive adoption whose catalogue entry has effects is queued, not enacted. None = a routine paper item (no effects): it goes on as before."""
        from ..world.catalogue import Catalogue
        from ..world import acts_contract as ac
        e = Catalogue.load().by_id.get(f["policy"])
        if e is None:
            return None
        effs = ac.effects_of(e)
        if not effs:
            return None
        iss = e.get("issue") or e.get("domain")
        sal = self.gov.salience.get(iss) if iss else None
        rec = next((c for c in reversed(choices) if c.get("id") == f["policy"]), None)
        why = (f"the agent chose it (score {rec['score']:.2f}, probability {rec['prob']:.2f})" if rec and rec.get("score") is not None
               else "the agent's executive measure came due after its lead months")
        return {"id": f["policy"], "title": e.get("title") or f.get("title"), "month": tick.label, "kind": "bill" if k == "bill_introduced" else "executive",
                "reason": f"{why}; domain {e.get('domain')}, issue {iss}", "salience": None if sal is None else round(float(sal), 4), "status": "open",
                "effects": [{x: v for x, v in fx.items() if x in ("type", "param", "value", "delta", "relative", "at")} for fx in effs],
                "spec": {"earliest": f.get("earliest"), "controversy": f.get("controversy", 0.2), "urgency": f.get("urgency", 0.5), "priority": f.get("priority", 2),
                         "shift": f.get("shift") or {}, "clauses": (f.get("size") or {}).get("clauses", 12), "title": f.get("title")}}


def _delta_map(fl: dict):
    """The flag's effects as {(param, relative): [deltas]}, or None if any effect is not a plain set_param step."""
    out: dict = {}
    for fx in fl.get("effects") or []:
        if fx.get("type") != "set_param" or "delta" not in fx:
            return None
        out.setdefault((fx["param"], bool(fx.get("relative"))), []).append(float(fx["delta"]))
    return out


def net_flags(flags: list) -> list:
    """V3-395 (A27): a step and its reversal in the same month cancel and never reach the list: two flags whose effects are set_param deltas on the same
    parameters that sum to nothing (additive: a + b = 0; relative: (1 + a)(1 + b) = 1)."""
    keep = list(flags)
    for i, a in enumerate(flags):
        ma = _delta_map(a)
        if a not in keep or ma is None:
            continue
        for b in flags[i + 1:]:
            if b not in keep:
                continue
            mb = _delta_map(b)
            if mb is None or set(ma) != set(mb):
                continue
            ok = True
            for key in ma:
                net, add = 1.0, 0.0
                for d in ma[key] + mb[key]:
                    net *= 1.0 + d
                    add += d
                ok = ok and (abs(net - 1.0) < 1e-6 if key[1] else abs(add) < 1e-9)
            if ok:
                keep.remove(a)
                keep.remove(b)
                break
    return keep


def gov_flags(sim_or_hist, month: str | None = None, year: int | str | None = None, status: str | None = None) -> list:
    """V3-395 (A27): the flags for a halt card or data pack: all, or those of one month (YYYY-MM) or one year, optionally by status ('open', 'adopted')."""
    h = sim_or_hist.state.hist if hasattr(sim_or_hist, "state") else sim_or_hist
    out = list(h.get("gov_flags") or [])
    if month:
        out = [x for x in out if x["month"] == month]
    if year is not None:
        out = [x for x in out if str(x["month"])[:4] == str(year)]
    if status:
        out = [x for x in out if x.get("status") == status]
    return out


def adopt_flag(sim, flag_id: str) -> str:
    """V3-395 (A27): the user adopts a flag (steer `adopt_flag`): a bill is introduced from the catalogue, an executive measure enacted, a private member's bill
    taken up by the Government. Returns a note; raises KeyError if no open flag has the id."""
    h = sim.state.hist
    fl = next((x for x in (h.get("gov_flags") or []) if x["id"] == flag_id and x.get("status") == "open"), None)
    if fl is None:
        raise KeyError(f"no open flag {flag_id!r}")
    leg = sim.legislature
    if fl["kind"] == "executive":
        leg.enact_catalogue(sim, flag_id)
    elif fl["kind"] == "bill":
        spec = {"catalogue": flag_id, "introduce": sim.state.label, **{k: v for k, v in (fl.get("spec") or {}).items() if v is not None}}
        leg.introduce(spec)
    else:
        b = leg.leg.bills.get(flag_id)
        if b is None or b.status != "open":
            raise KeyError(f"private member's bill {flag_id!r} is no longer open")
        b.kind = "government"
        b.notes = "private member's bill adopted by the government (the user, from a flag)"
    fl["status"] = "adopted"
    fl["adopted"] = sim.state.label
    return f"{fl['kind']} {flag_id} adopted in {sim.state.label}"
