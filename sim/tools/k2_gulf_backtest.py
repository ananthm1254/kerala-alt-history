"""K2-2 standalone backtest (sim/design/D35-migration.md section 6): the Gulf stock of Kerala nationals, real mode (access 1, air 1, the
Kuwait 1990 forced return), from the 1959 opening to 2010, against the sourced anchors. Fits k0, network and stay_years on 1980-1990 by a
grid, reports in and out of sample. Run from sim/: python tools/k2_gulf_backtest.py [--write]  (writes backtests/k2-gulf-1972-2010/)."""
import itertools
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from kerala_sim import yamlcache                      # noqa: E402
from kerala_sim.world.kits import abroad as ka         # noqa: E402

P = yamlcache.load(Path(__file__).resolve().parents[1] / "params" / "abroad.yaml")
# anchors [S] research/real-phase3-infra-distribution-migration.md: Gulf stock, persons
FIT = {1980: 130000.0, 1985: 242000.0, 1990: 509000.0}          # 1980: the middle of the sourced band 79,000-186,000 (KR-U2)
CHECK = {1995: 963000.0, 2000: 1411000.0, 2005: 1752000.0, 2009: 1973000.0}   # Kannan-Hari Gulf
FORCED = {1990: 88000.0}                                       # Kuwait: about 176,000 Indians evacuated, about half from Kerala (A-K2-9)


def run(g, y0=1959, y1=2010):
    s, out = float(P["opening"]["gulf"]), {}
    for y in range(y0, y1 + 1):
        r = ka.gulf_year(s, y, g, forced=FORCED.get(y, 0.0))
        s = r["stock"]
        out[y] = r
    return out


def err(out, anchors):
    return {y: math.log(max(out[y - 1]["stock"], 1.0) / v) for y, v in anchors.items()}     # the surveys count the stock at the start of the year


def fit():
    best = None
    base = dict(P["gulf"])
    for k0, n, stay in itertools.product([i / 1000 for i in range(2, 61, 2)], [0, 2, 5, 10, 15, 20, 30, 40, 60, 80], [5, 6, 6.2, 7, 8, 10, 12, 15]):
        g = {**base, "k0": k0, "network": n, "stay_years": stay}
        e = err(run(g, y1=1990), FIT)
        sse = sum(v * v for v in e.values())
        if best is None or sse < best[0]:
            best = (sse, g)
    return best[1]


if __name__ == "__main__":
    g = fit() if "--fit" in sys.argv else dict(P["gulf"])
    out = run(g)
    rows = [{"year": y, "stock": round(out[y]["stock"]), "departures": round(out[y]["departures"]), "share": round(out[y]["share"], 4),
             "anchor_next_jan": FIT.get(y + 1) or CHECK.get(y + 1)} for y in sorted(out)]
    print("params", {k: g[k] for k in ("k0", "network", "stay_years")})
    for r in rows:
        if r["year"] % 5 == 0 or r["anchor_next_jan"]:
            print(r)
    ein, eout = err(out, FIT), err(out, CHECK)
    print("log error in sample", {y: round(v, 3) for y, v in ein.items()}, "out of sample", {y: round(v, 3) for y, v in eout.items()})
    if "--write" in sys.argv:
        d = Path(__file__).resolve().parents[1] / "backtests" / "k2-gulf-1972-2010"
        d.mkdir(parents=True, exist_ok=True)
        (d / "run.json").write_text(json.dumps({"params": {k: g[k] for k in g}, "rows": rows, "log_error_in": ein, "log_error_out": eout}, indent=1), encoding="utf-8")
