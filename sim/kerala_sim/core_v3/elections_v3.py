"""General elections in core v3 (V3-74): the minimal faithful version of the legacy World politics engine's election block
(kerala_sim/world/engines/politics.py, `step` lines ~630-720, `_campaign_election`, `_formation`, `_delimit_for_election`).

Driven only by a steering file's `elections` entry ({year: {month, system, cutoff, mmp_rule, accepted}}), so a run without one is unchanged.
* Campaign window (campaign.window, A-PO-K1): each month inside it the late momentum is the change of each party's expected share over the month
  (A-PO-K4), and the campaign transient fades (A-PO-K6). The campaign's news events (A-PO-K2/K3) are not drawn: v3 politics carries no news.
* In the election month, before the vote:
  - the electoral system from the constitution in force at the steer's cutoff (`resolve_system`; the World's constitution state at the cut);
  - the Delimitation Commission's map for that year (params/world_adapters.yaml politics.delimitations, A-PO-R5), applied by the legacy engine's
    own `_delimit_for_election` on the v3 political world, with the rolls rebuilt from v3's cohort population (demography_core);
  - the local bodies' signals on the new map (`_lb_refresh`, A-LBD-14/15);
  - government formation levers (politics.formation.* from policy/params/politics_formation.yaml, A-PO-F1/F2).
* The vote: `PoliticalWorld.run_election(year, rng, system, rule)` on the keyed stream `sim.rng("election")` (a plain run is deterministic per
  seed; an ensemble reseeds with the seed), then the J1 leader ouster after a defeat (leaders.on_election).
* After it: legislature_core rebuilds the House from the new members (its `_sync_house`, with the ministry rules) in the same month.
Held: the halt (the user accepts at the steer; v3 never halts), the MMP design proposal (no MMP before 1961 in canon), by-elections."""
from __future__ import annotations

import pickle

import numpy as np
import yaml

from .cuts import DEFAULT, cache

FORMATION = "politics_formation.yaml"


def load_poleng(cut: str = DEFAULT) -> dict:
    """The legacy politics engine at the cut (for its delimitation, rolls and local-body state) and the constitution in force, cached."""
    path = cache("poleng", cut)
    if not path.is_file():
        from .cuts import world as world_at
        w = world_at(cut)
        eng = w.by_key["politics"]
        try:
            con = w.get("~legislature.constitution", "politics") or {}
        except KeyError:
            con = {}
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(pickle.dumps({"eng": eng, "con": dict(con)}, protocol=4))
    return pickle.loads(path.read_bytes())


def formation_at(label: str) -> dict:
    """The politics.formation.* levers at `label` (default, then dated changes), as the legacy `_formation` reads them."""
    from ..paths import SIM
    d = yaml.safe_load((SIM / "policy" / "params" / FORMATION).read_text(encoding="utf-8"))

    def at(k):
        e = d[k]
        v = e.get("default")
        for c in sorted(e.get("changes") or [], key=lambda c: c["from"]):
            if str(c["from"]) <= label:
                v = c["value"]
        return v
    return {"new_ministry": float(at("politics.formation.new_ministry") or 0.0) >= 1.0,
            "approval": float(at("politics.formation.honeymoon_approval")), "blend": float(at("politics.formation.honeymoon_blend"))}


class _WorldShim:
    """The two World calls the legacy delimitation and rolls make (mode_of, get demography.N)."""
    def __init__(self, N):
        self.N = N

    def mode_of(self, name, year):
        return "native"

    def get(self, path, key=None):
        if path == "demography.N":
            return self.N
        raise KeyError(path)


def redelimit_weights(old_seats, new_seats) -> np.ndarray:
    """The seat-to-seat weights PoliticalWorld.redelimit uses (shared taluks, else the division), to carry v3's own seat arrays."""
    old_t = [set(str(x).split(",")) for x in old_seats.taluks]
    w = np.zeros((len(new_seats), len(old_seats)))
    for i, r in enumerate(new_seats.itertuples()):
        ts = set(str(r.taluks).split(","))
        for j, ot in enumerate(old_t):
            w[i, j] = len(ts & ot)
        if w[i].sum() == 0:
            w[i] = (old_seats.division == r.division).to_numpy()
    return w / w.sum(1, keepdims=True)


def reserved_lapse(sim, pw) -> bool:
    """V3-324 (1962 build P4, C15): the seats reserved for the former slave castes are in force at an election only up to the month `politics.reserved.until`
    (YYYYMM; the Constitution's lapse, 25 September 1961, moved by a renewal Act: Act 7 of 1961 took it to 25 September 1971, ten years at most each time).
    After it every seat is open; a later renewal (the lever raised) puts the reservation back on the seats it was taken from. Returns whether they are in force."""
    h = sim.state.hist
    orig = h.setdefault("reserved_orig", {})
    label = sim.state.label
    in_force = int(label[:4]) * 100 + int(label[5:7]) <= int(sim.L("politics.reserved.until"))
    res = pw.E.seats["reserved"]
    for name, v in zip(pw.E.seats["name"], res):
        if v:
            orig[name] = v
    if in_force:
        pw.E.seats["reserved"] = [(v or orig.get(n, "")) for n, v in zip(pw.E.seats["name"], res)]
    else:
        pw.E.seats["reserved"] = [""] * len(res)
    h.setdefault("reserved_log", []).append({"label": label, "in_force": bool(in_force), "seats": int(sum(1 for v in pw.E.seats["reserved"] if v))})
    return in_force


def set_pacts(sim, pw, e: dict) -> None:
    """1965 builds F5, F6: the election's `stand_down`, `alliances` and `fronts` (the steer's entry; fronts else the lever politics.formation.fronts) on the political world."""
    if "politics.alliance.on" not in sim.levers.t or float(sim.L("politics.alliance.on")) <= 0.0:
        return
    if e.get("stand_down"):
        pw.pacts = {"stand_down": list(e["stand_down"]), "alliances": [list(a) for a in e.get("alliances") or []], "transfer": float(sim.L("politics.alliance.transfer"))}
    fronts = e.get("fronts") or sim.L("politics.formation.fronts") or []
    if fronts:
        keys = set(pw.keys())
        bad = [m for f in fronts for m in f if m not in keys]
        if bad:
            raise ValueError(f"fronts: unknown parties {bad}")
        pw.declared_fronts = [{"name": f"front {i + 1}" if len(fronts) > 1 else "Opposition Front", "members": list(f)} for i, f in enumerate(fronts)]


class ElectionDriver:
    def __init__(self, entries: dict):
        self.entries = {str(k): dict(v) for k, v in (entries or {}).items() if isinstance(v, dict) and v.get("month")}
        self.done: set = set()
        self.results: list = []
        self._camp_prev = None
        self._eng = None

    def month_of(self, year: int):
        e = self.entries.get(str(year))
        return e.get("month") if e else None

    def campaign_label(self, label: str):
        from ..politics import campaign
        y = int(label[:4])
        for yy in (y, y + 1):
            mo = self.month_of(yy)
            if mo and campaign.window(label, mo):
                return mo
        return None

    def after_step(self, sim, pw) -> None:
        """After the month's sentiment step: the campaign transient fades; inside a window, the late momentum (legacy order)."""
        from ..politics import campaign
        campaign.decay(pw, 1.0 / 12.0)
        if self.campaign_label(sim.state.label) is not None:
            now = pw.intention()
            pw.momentum = campaign.momentum(self._camp_prev, now)
            self._camp_prev = now
        else:
            pw.momentum = None
            self._camp_prev = None

    def maybe_run(self, sim, core) -> dict | None:
        from ..politics import leaders
        from ..world.contract import Tick
        from ..world.engines.politics import resolve_system
        label = sim.state.label
        y, mo = int(label[:4]), int(label[5:7])
        e = self.entries.get(str(y))
        if not e or e["month"] != label or y in self.done:
            return None
        pw = core.pw
        pw.year = y + (mo - 1) / 12.0
        d = load_poleng(sim.cut)
        eng, con = d["eng"], d["con"]
        system, source = e.get("system") or pw.system, None
        if system == "constitution":
            rs = resolve_system(con, e.get("cutoff"))
            system, source = rs.system, rs.system_source
        # ---- the delimitation (A-PO-R5) and the local bodies' signals, by the legacy engine on the v3 political world
        tick = Tick(y, mo)
        eng.pw = pw
        if not hasattr(eng, "_lb_out"):                                       # the month record the legacy step builds (not saved with the engine)
            eng._lb_out = {"assumptions": []}
        N = sim.demography.core.N if getattr(sim.demography, "core", None) is not None else None
        if N is None:
            from .demography import load_core
            N = load_core(sim.cut)["core"].N
        shim = _WorldShim(np.asarray(N))
        old_seats = pw.E.seats.copy()
        gs = sim.state.cal["Gsol"]
        pw.G = np.clip(pw.G - gs[..., None], 0.0, 1.0)                     # take the v3 living-standard tilt out while the map moves
        rep = (sim.L("politics.delimit.report") if "politics.delimit.report" in sim.levers.t else None) or {}
        if str(y) in rep and label < str(rep[str(y)]):                      # V3-431 (A34): the Commission has not reported yet: this election runs on the old map
            draws = []
            sim.state.hist.setdefault("delimit_log", []).append({"label": label, "year": y, "report": str(rep[str(y)]), "map": "old (report not in)"})
        else:
            draws = eng._delimit_for_election(shim, tick, y)
        if len(pw.E.seats) != len(old_seats) or list(pw.E.seats.name) != list(old_seats.name):
            W = redelimit_weights(old_seats, pw.E.seats)
            gs = np.tensordot(W, gs, axes=(1, 0))
            sim.state.cal["Gsol"] = gs
        eng._lb_refresh(shim, tick)
        pw.G = np.clip(pw.G + gs[..., None], 0.02, 0.98)
        core.shape = pw.G.shape
        if float(sim.L("politics.reserved.lapse.on")) > 0:                  # V3-324: the reserved seats lapse on the Constitution's date unless renewed
            reserved_lapse(sim, pw)
        # ---- formation levers, the vote
        pw.formation = formation_at(label)
        seats_before = next((dict(h_.get("seats", {})) for h_ in reversed(pw.history) if h_.get("kind") == "election"), {})
        gov_before = list(pw.gov.get("parties", []))
        rng = sim.rng("election")
        set_pacts(sim, pw, e)
        res = pw.run_election(y, rng, system=system, rule=e.get("mmp_rule"))
        pw.__dict__.pop("pacts", None)
        pw.__dict__.pop("declared_fronts", None)
        self.done.add(y)
        seats = {k: int(v["seats"]) for k, v in res["parties"].items()}
        shares = {k: round(float(v["share"]), 4) for k, v in res["parties"].items()}
        ousted = leaders.on_election(pw, seats_before, seats, y, rng) if pw.leaders else []
        gov = res.get("government") or {}
        out = {"label": label, "year": y, "system": res["system"], "system_source": source, "turnout": float(res["turnout"]), "house": int(res["house"]),
               "seats": seats, "shares": shares, "government": {k: gov.get(k) for k in ("parties", "type", "seats", "hung")}, "gov_before": gov_before,
               "seats_before": seats_before, "delimitation": [x.get("text") for x in draws], "ousted": [x.get("text", str(x)) for x in ousted],
               "accepted": bool(e.get("accepted"))}
        self.results.append(out)
        sim.state.hist.setdefault("elections", []).append(out)
        sim.m["election"] = out
        return out
