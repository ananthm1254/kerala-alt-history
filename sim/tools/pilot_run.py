"""Pilot (sim/backtests/pilot-1959-1978/REPORT.md). Run from sim/: python tools/pilot_run.py out.json 1978 off|live; env PILOT_GUARDS=1 adds the pilot-only probes, PILOT_ONLY=prefix,... limits the live links.
Pilot: run the World from the approved end-1958 state, year by year, to an end year, autonomous. argv: out.json end_year scenario(off|live|p3live|all; all = every live_from lever from 1959)
Writes after every year: indicators by month, December snapshots of key channels, errors, timing."""
import sys, json, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kerala_sim.world import steer as S
from kerala_sim.world.runner import run, CanonSource
out, end_year, scen = sys.argv[1], int(sys.argv[2]), sys.argv[3]
dirs = []
if scen in ("live", "p3live"):   # the proposed dates (D26 9, D30 F3-U2, D31 C1-U6, D32 C2-U8)
    sets = {**{f"land.links.{k}.live_from": 1960 for k in ("hh_rent", "hh_class", "agri_tenure", "finance_price", "politics", "budget", "channels", "tribunals", "organisation")},
            **{f"finance_links.{k}.live_from": 1960 for k in ("F1", "F2", "F3", "F9")},
            **{f"finance_links.{k}.live_from": 1961 for k in ("F4", "F5", "F6", "F8")},
            "households_v2.live_from": 1961, "abkari.links.revenue.live_from": 1961, "abkari.links.workforce.live_from": 1961}
    import os
    if scen == "p3live":   # phase 3 (D33-D35): every built link from 1960, I1 approving its own proposals by rule
        sets.update({**{f"infra.links.{k}.live_from": 1960 for k in ("power", "plan_heads", "irrigation", "import_cap", "health_water")},
                     "infra.projects.origination.autonomous": 1, "distribution.links.ration_qty.live_from": 1960, "abroad.links.remittance.live_from": 1960})
    only = os.environ.get("PILOT_ONLY")
    if only:
        sets = {k: v for k, v in sets.items() if any(k.startswith(p) for p in only.split(","))}
    dirs = [{"id": f"P{i}", "set_param": k, "value": v, "from": "1959-01", "reason": "pilot"} for i, (k, v) in enumerate(sets.items())]
elif scen == "nolinks":   # every live_from and prod.live lever forced to 9999 from 1959 (undoes the dated changes of D42 section 8)
    from kerala_sim.world.params_tree import ParamTree
    _t = ParamTree.load()
    dirs = [{"id": f"N{i}", "set_param": k, "value": 9999, "from": "1959-01", "reason": "pilot nolinks"}
            for i, k in enumerate(k for k in _t.params if k.endswith("live_from") or k.startswith("prod.live."))]
elif scen == "all":     # experiment (user 2026-11-19): every live_from lever in the tree from 1959, I1 approving its own proposals by rule
    from kerala_sim.world.params_tree import ParamTree
    _t = ParamTree.load()
    sets = {k: 1959 for k in _t.params if k.endswith("live_from") or k.startswith("prod.live.")}   # prod's links are prod.live.<name> (D20 4)
    sets["infra.projects.origination.autonomous"] = 1
    import os as _os
    if _os.environ.get("PILOT_EXACT"):   # one-link check: only these exact levers (comma-separated)
        want = set(_os.environ["PILOT_EXACT"].split(","))
        sets = {k: v for k, v in sets.items() if k in want}
    dirs = [{"id": f"P{i}", "set_param": k, "value": v, "from": "1959-01", "reason": "pilot all"} for i, (k, v) in enumerate(sets.items())]
st = S.validate({"year": 1959, "seeds": {"canon": 1959}, "start_from": "world-1958-01_1958-12-steer-s1958/world_approved", "reseed": True,
                 "clear_halt": True, "autonomy": {"autonomous": True}, "directives": dirs})
w = S.load_world(st); w.steer = st
if scen in ("all", "nolinks"):   # the scenario sets these levers from 1959-01: clear their dated changes (D42 section 8) in memory first,
    _tree = getattr(w.by_key.get("params"), "tree", None)   # or the tree refuses an earlier change ("cannot rewrite history")
    for _d in dirs:
        if _tree is not None and _d["set_param"] in _tree.params:
            _tree.params[_d["set_param"]].changes = []
gov = w.by_key.get("government")
if gov is not None:
    gov.stop_on_fork = False     # a pilot records critical forks and lets the model's choice stand (as gate_c and phasec_smoke do)
import os
if os.environ.get("PILOT_GUARDS"):     # pilot-only probes, never committed: cap the F2 premium (degenerate as loans -> 0) and allow 300 fixed-point sweeps
    from kerala_sim.world.engines import firms_agent as _fa
    from kerala_sim.econ import production as _pr
    _cp = _fa.credit_premium
    _fa.credit_premium = lambda world, label: min(0.10, _cp(world, label))
    _st = _pr.step
    def _step(core, cal, par, rng):
        par["fixed_point"]["max_iter"] = 300
        return _st(core, cal, par, rng)
    _pr.step = _step
if os.environ.get("PILOT_DEBUG"):
    import math as _m
    from kerala_sim.world.engines import firms_agent as _fa
    class _M:
        def __getattr__(s, k): return getattr(_m, k)
        def exp(s, x):
            if abs(x) > 50: print("EXP", x, flush=True)
            return _m.exp(max(-700, min(700, x)))
    _fa.math = _M()
res = {"scenario": scen, "years": {}, "errors": [], "timing": {}}
CH = ("infra.power", "infra.month", "distribution.pds", "distribution.month", "abroad.month", "trade.bop", "society_v2.month", "justice.year", "finance.banks", "rbk_policy.policy", "rbk.sheet", "households.month", "money.month", "econ.year", "land.month", "abkari.month", "households.c1", "finance.rbk", "labour.month", "politics.approval")
def snap():
    d = {}
    for c in CH:
        try:
            v = w.get(c, "pilot")
        except Exception:
            v = (getattr(w, "shadow", {}) or {}).get(c) if hasattr(w, "shadow") else None
        if isinstance(v, dict) and isinstance(v.get("sums"), dict):
            d[c + ".sums"] = dict(v["sums"])
        if isinstance(v, dict):
            d[c] = {k: x for k, x in v.items() if isinstance(x, (int, float, str, bool)) or x is None}
    return d
for y in range(1959, end_year + 1):
    t = time.time()
    try:
        run(w, f"{y}-01", f"{y}-12", canon_source=CanonSource())
    except Exception as e:
        res["errors"].append({"year": y, "error": repr(e)[:2000], "trace": traceback.format_exc()[-3000:]})
        json.dump(res, open(out, "w"), sort_keys=True, default=str); break
    res["timing"][y] = round(time.time() - t, 1)
    res["years"][y] = {"ind": {k: v.get("indicators") for k, v in w.history.items() if k.startswith(str(y))}, "dec": snap(),
                       "shadow_ind": {k: {e: (r or {}).get("indicators") for e, r in (v.get("shadow") or {}).items()} for k, v in w.history.items() if k.startswith(str(y))},
                       "halt": getattr(w, "halt", None), "forks": [f for k, v in w.history.items() if k.startswith(str(y)) for f in (v.get("proposals") or []) if f.get("kind") == "fork"]}
    json.dump(res, open(out, "w"), sort_keys=True, default=str)
    print(y, res["timing"][y], flush=True)
