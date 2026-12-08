"""local_polls_v3 (V3-438, 1964 builds A34 rest): the five-yearly local-body elections (the legacy engine's `politics_lb.py`: `_lb_election_year`, `_lb_hold`, `run_local`) in core v3.

The legacy engine runs on a World; v3 has none, so `_Shim` answers the few World calls it makes (`mode_of`, `get('demography.N')`, `param`, `by_key`, `seed`, `steer`) from v3's cohort
array, the `localgov.*` levers (`policy/params/local_government.yaml`, read here as the legacy params engine does) and the year's steering file. Switch `localpolls.on` (0 before 1965-01).
* Cycle: the legacy config (`world_adapters.yaml` politics.local_bodies: first_election 1960, period 5, month 11) gives November 1965. The election runs once, in the election month.
* Campaign halt: `localpolls.campaign_halt` 1 and `localpolls.campaign_lead` (3) months before the poll the run halts ('local_campaign') unless the year's steer already carries `campaign: {"1965-local": {accepted: true,
  effort: {party: x}, stand_down: [{party, division}]}}`, which `_lb_hold` reads (the legacy campaign stop, A-LBD-21). The engine never answers for the user.
* Bodies: the 1961 list (`localbodies.load_bodies`, 1,402 rows). `localpolls.corporations` ({name: [member bodies]}) turns the named municipalities into corporations on the 1961 census figures: Kozhikode
  (148,705 people; Corporation 1962 in real history) and Cochin (Ernakulam 60,711 + Fort Cochin 39,566, merged as one unit; Corporation 1967 in real history; the user's canon puts it in 1965). Trivandrum is the
  list's own corporation. Municipalities and corporations poll from `localpolls.towns_year` (1965; the legacy default 9999 had only panchayats voting).
* Output: `hist['local_polls'][year]` (the text, councils by party, turnout, councils without a majority, bodies polled by kind, the campaign answer used) and `sim.m['local_polls']` in the month;
  the legacy `_lb_feedback` moves the political world's signals as it does in the World."""
from __future__ import annotations

import numpy as np
import yaml


def _on(sim) -> bool:
    return "localpolls.on" in sim.levers.t and float(sim.L("localpolls.on")) > 0.0


def localgov_at(label: str, towns_year: int | None = None) -> dict:
    """`localgov.*` at `label` from the params file (default, then dated changes), keyed without the prefix as the legacy `_lg` expects."""
    from ..paths import SIM
    d = yaml.safe_load((SIM / "policy" / "params" / "local_government.yaml").read_text(encoding="utf-8"))
    out = {}
    for k, e in d.items():
        v = e.get("default")
        for c in sorted(e.get("changes") or [], key=lambda c: str(c["from"])):
            if str(c["from"]) <= label:
                v = c["value"]
        out[k.split("localgov.", 1)[1]] = v
    if towns_year is not None:
        out["election.towns_year"] = int(towns_year)
    return out


class _Shim:
    """The World calls `politics_lb` makes."""
    def __init__(self, N, seed: int, steer: dict, towns_year: int):
        self.N, self.seed, self.steer, self.towns_year = N, int(seed), steer, towns_year
        self.by_key = {"params": object()}
        self.run_id = "v3"

    def mode_of(self, name, year):
        return "native"

    def get(self, path, key=None):
        if path == "demography.N":
            return self.N
        raise KeyError(path)

    def param(self, path, label):
        return localgov_at(label, self.towns_year)[path.split("localgov.", 1)[1]]


def cycle_month(sim) -> str | None:
    """The election month without loading the engine (the legacy config's first_election, period, month)."""
    from ..world.engines.politics import _load_adapters
    c = (_load_adapters().get("politics", {}) or {}).get("local_bodies") or {}
    first, period, mo = int(c.get("first_election", 1960)), int(c.get("period", 5)), int(c.get("month", 11))
    y = int(sim.state.label[:4])
    for yy in (y, y + 1):
        if yy >= first and (yy - first) % period == 0:
            return f"{yy}-{mo:02d}"
    return None


def _shift(label: str, n: int) -> str:
    t = int(label[:4]) * 12 + int(label[5:7]) - 1 + n
    return f"{t // 12:04d}-{t % 12 + 1:02d}"


def _steer(year: int) -> dict:
    try:
        from .year import load_steer
        return load_steer(year) or {}
    except (SystemExit, Exception):
        return {}


def make_corporations(bodies, corps: dict) -> list:
    """Reclassify the named municipalities as corporations (members of a name merge into one unit); returns the names applied."""
    for c in ("unit_id", "unit_name"):
        if c not in bodies.columns:
            bodies[c] = ""
    done = []
    for name, members in (corps or {}).items():
        rows = bodies[(bodies.name.isin(list(members))) & (bodies.kind != "panchayat")]
        if len(rows) == 0:
            continue
        bodies.loc[rows.index, "kind"] = "corporation"
        bodies.loc[rows.index, "unit_name"] = name
        bodies.loc[rows.index, "unit_id"] = str(rows.body_id.iloc[0])
        done.append(name)
    return done


def step(sim, core) -> None:
    """End of the political step: the campaign halt, then the poll in the election month."""
    if not _on(sim):
        return
    h, label = sim.state.hist, sim.state.label
    em = cycle_month(sim)
    if em is None:
        return
    y = int(em[:4])
    polls = h.setdefault("local_polls", {})
    if str(y) in polls:
        return
    key = f"{y}-local"
    lead = int(sim.L("localpolls.campaign_lead"))
    if label == _shift(em, -lead) and float(sim.L("localpolls.campaign_halt")) > 0.0:
        ans = ((_steer(int(label[:4])).get("campaign") or {}).get(key))
        if not (isinstance(ans, dict) and ans.get("accepted")):
            sim.m.setdefault("halts", []).append(("local_campaign", f"the campaign stop of the {y} local-body elections ({em}): answer in the steer `campaign: {{\"{key}\": {{accepted: true, effort: {{party: x}}, stand_down: [...]}}}}` "
                                                    "(party effort, seats to stand down) or accept the default; the engine does not choose for the user"))
    if label != em:
        return
    from ..world.contract import Tick
    from ..politics import localbodies as lb
    from .elections_v3 import load_poleng
    eng = load_poleng(sim.cut)["eng"]
    eng.pw = core.pw
    tick = Tick(y, int(label[5:7]))
    towns = int(sim.L("localpolls.towns_year"))
    N = sim.demography.core.N if getattr(sim.demography, "core", None) is not None else None
    if N is None:
        from .demography import load_core
        N = load_core(sim.cut)["core"].N
    steer = _steer(int(label[:4]))
    shim = _Shim(np.asarray(N), sim.seed, steer, towns)
    eng._lb_out = {"indicators": {}, "events": [], "draws": [], "assumptions": [], "proposals": []}
    bodies = eng._lb_df()
    applied = make_corporations(bodies, sim.L("localpolls.corporations") or {})
    if hasattr(core, "lp_last") and core.lp_last is not None:
        eng._lb_last = core.lp_last
    expected = core.pw.intention()                                                # 1965 builds F2: what the parties stood at as the polls were held
    eng._lb_hold(shim, tick)
    res = eng._lb_results.get(y)
    if res is None:
        polls[str(y)] = {"label": label, "held": False}
        return
    core.lp_last = res
    summ = lb.summarise(res)
    ev = eng._lb_out["events"][-1] if eng._lb_out["events"] else {}
    top = {k: int(v) for k, v in res.party_control.value_counts().items()}
    seats = (getattr(eng, "_lb_seats", {}) or {}).get(y) or {}
    polls[str(y)] = {"label": label, "held": True, "text": ev.get("text", ""), "councils": top, "bodies": int(len(res)), "wards": int(res.wards.sum()),
                     "turnout": float((res.turnout * res.electorate).sum() / res.electorate.sum()), "no_majority": int(summ["no_majority"]),
                     "polled_kinds": seats.get("polled_kinds"), "corporations": applied, "campaign_answer": seats.get("campaign_answer"),
                     "corporation_rows": {str(r.name): {"wards": int(r.wards), "electorate": int(r.electorate)} for r in res[res.kind == "corporation"].itertuples()} if "name" in res.columns else {}}
    if "localpolls.signal_weight" in sim.levers.t and float(sim.L("localpolls.signal_weight")) > 0.0:
        swing = gov_swing(core.pw, res, expected)
        h["local_poll_signal"] = {"label": label, "swing": swing}
        polls[str(y)]["gov_swing"] = round(swing, 4)
    sim.m["local_polls"] = polls[str(y)]


def gov_swing(pw, res, expected: dict) -> float:
    """The governing parties' share of the local party vote less their share of the expected party vote (independents left out of both)."""
    parties = [p.key for p in pw.parties if p.pos is not None and p.active]
    gov = set(pw.gov.get("parties", []))
    w = res.electorate.to_numpy(float)
    local = {k: float((res[f"v_{k}"].fillna(0.0).to_numpy() * w).sum()) for k in parties if f"v_{k}" in res.columns}
    tot_l, tot_e = sum(local.values()), sum(expected.get(k, 0.0) for k in parties)
    if tot_l <= 0.0 or tot_e <= 0.0:
        return 0.0
    return sum(local.get(k, 0.0) for k in gov) / tot_l - sum(expected.get(k, 0.0) for k in gov) / tot_e
