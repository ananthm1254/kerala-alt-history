"""Growth probe (user 2026-11-21: "shape an economic miracle, short-lived, for the next 5-6 years ... see if revenue, engines and
household/business wealth keep up"). Not canon. From the approved end-1959 World, autonomous, one seed (C3: seeds do not move the economy),
1960 to an end year. Nothing on disk changes: lever changes are steer directives; engine probes are in-memory patches.
Run from sim/: python tools/miracle_probe.py out.json 1966 B|L|T|LT
  B   the drafted 1960 steer (status quo)
  L   levers only (what a 1960 halt can set today): Plan pace 1.5 from 1960-07, borrowing 0.45, foreign credit 0.30, tilts to industry,
      power and transport, a successor Plan of 8% of GDP, the taxation engine's budget link live (revenue follows the tax base)
  T   engine probe: +2 points a year of TFP growth in every active sector from 1961 (a stand-in for the missing export/investment-led
      productivity mechanism: today TFP grows at India's frontier rate less 0.65 points, with no catch-up in sovereign mode, gap0 = 0)
  LT  both
"""
import copy, json, sys, time, traceback
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
out, end_year, scen = sys.argv[1], int(sys.argv[2]), sys.argv[3]

if "T" in scen:
    from kerala_sim.econ import production as _pr
    _lp = _pr.load_params
    def _load():
        p = copy.deepcopy(_lp())
        return p
    _pr.load_params = _load
    _step = _pr.step
    def step(core, cal, par, rng, drv=None):                     # +0.02 on top of whatever trend_add the World sets, from 1961
        if core.year + 1 >= 1961:
            par = copy.deepcopy(par)
            tp = par["tfp"]
            base = float(tp.get("trend_add", 0.0)) if core.year + 1 >= int(tp.get("trend_add_from", 9999)) else 0.0
            for y0, v in tp.get("trend_add_steps") or []:
                if core.year + 1 >= int(y0):
                    base = float(v)
            tp["trend_add"], tp["trend_add_from"], tp["trend_add_steps"] = base + 0.02, 0, []
        return _step(core, cal, par, rng, drv)
    _pr.step = step

from kerala_sim.world import steer as S
from kerala_sim.world.runner import run, CanonSource

dirs = []
if "L" in scen:
    L = [("fiscal.plan.pace", 1.5, "1960-07"), ("fiscal.plan.borrow_share", 0.45, "1960-07"), ("fiscal.plan.credit_share", 0.30, "1960-07"),
         ("fiscal.plan.tilt.industry", 1.6, "1960-07"), ("fiscal.plan.tilt.power", 1.4, "1960-07"), ("fiscal.plan.tilt.transport", 1.3, "1960-07"),
         ("fiscal.plan.successor_share_of_gdp", 0.08, "1960-07"), ("tax.links.budget.live_from", 1960, "1960-01")]
    dirs = [{"id": f"L{i}", "set_param": k, "value": v, "from": m, "reason": "miracle probe"} for i, (k, v, m) in enumerate(L)]

st = S.validate({"year": 1960, "seeds": {"canon": 1960}, "start_from": "world-1959-01_1959-12-steer-s1959/world_approved", "reseed": True,
                 "clear_halt": True, "autonomy": {"autonomous": True}, "directives": dirs,
                 "elections": {"1961": {"month": "1961-02", "system": "constitution", "cutoff": "1960-12", "mmp_rule": None},
                               "1966": {"month": "1966-02", "system": "constitution", "cutoff": "1965-12", "mmp_rule": None}}})
w = S.load_world(st); w.steer = st
_tree = getattr(w.by_key.get("params"), "tree", None)
for d in dirs:                                    # a lever with a later dated change: clear it in memory (pilot_run's rule)
    if _tree is not None and d["set_param"] in _tree.params and d["set_param"].endswith("live_from"):
        _tree.params[d["set_param"]].changes = []
gov = w.by_key.get("government")
if gov is not None:
    gov.stop_on_fork = False

CH = ("econ.year", "trade.bop", "rbk.sheet", "households.month", "money.month", "labour.month", "politics.approval", "finance.banks",
      "investment.year", "firms_agent.spend", "tax.year", "tax.month", "government.budget", "econ.budget")
def snap():
    d = {}
    for c in CH:
        try:
            v = w.get(c, "pilot")
        except Exception:
            v = None
        if isinstance(v, dict):
            d[c] = {k: x for k, x in v.items() if isinstance(x, (int, float, str, bool)) or x is None}
            if isinstance(v.get("sums"), dict):
                d[c + ".sums"] = dict(v["sums"])
    return d

res = {"scenario": scen, "years": {}, "errors": [], "timing": {}}
for y in range(1960, end_year + 1):
    t = time.time()
    try:
        run(w, f"{y}-01", f"{y}-12", canon_source=CanonSource())
    except Exception as e:
        res["errors"].append({"year": y, "error": repr(e)[:2000], "trace": traceback.format_exc()[-3000:]})
        json.dump(res, open(out, "w"), sort_keys=True, default=str); break
    res["timing"][y] = round(time.time() - t, 1)
    res["years"][y] = {"ind": {k: v.get("indicators") for k, v in w.history.items() if k.startswith(str(y))}, "dec": snap(),
                       "halt": getattr(w, "halt", None)}
    json.dump(res, open(out, "w"), sort_keys=True, default=str)
    print(y, res["timing"][y], flush=True)
