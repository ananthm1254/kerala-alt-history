"""V6, the locality report (D17 section 5): each year a table of the largest deltas by country and series, each with its chain of causes; a delta with no cause is a fault.

    python tools/locality_report.py <run.json> [--top 10]

`run.json` holds, by December label, the shadow blocks of a run: {"1957-12": {"worldresponse": {...}, "worldtrade": {...}, "worldmarkets": {...}}, ...}
(`tools/locality_run.py` writes it). Importable: `report(blocks, top)` returns (rows, faults)."""
from __future__ import annotations

import json
import sys

TOL = 1e-12


def rows_for(year: str, b: dict, top: int = 10) -> tuple[list, list]:
    rows, faults = [], []
    wr, wt, wm = b.get("worldresponse") or {}, b.get("worldtrade") or {}, b.get("worldmarkets") or {}
    for g, p in (wm.get("mean_price_delta") or {}).items():
        rows.append({"year": year, "country": "WORLD", "series": f"price:{g}", "delta": p, "chain": "Kerala's shipments of the good against the twin's -> world price (worldmarkets, A-WD4/M2)"})
    if wt.get("income_change"):
        for n, d in sorted(wt["income_change"].items(), key=lambda kv: -abs(kv[1]))[:top]:
            rows.append({"year": year, "country": n, "series": "income (trade solver, first round)", "delta": d,
                         "chain": f"Kerala's income ratio {wt.get('A_KL'):.4f} and the border cost -> hat algebra (worldtrade, theta {wt.get('theta')})"})
    for n, v in (wr.get("response") or {}).items():
        d = v["level_dev"]
        parts = {"Kerala": v["from_kerala"], "rest of India": v["from_india_rest"], "own lag": v["own_lag"], "terms of trade": v["tot"]}
        chain = "; ".join(f"{k} {x:+.2e}" for k, x in parts.items() if abs(x) > TOL) or "none"
        rows.append({"year": year, "country": n, "series": f"growth deviation (tier {v['tier']}); level deviation {d:+.2e}", "delta": v["growth_dev"], "chain": chain})
        if abs(v["growth_dev"]) > TOL and chain == "none":
            faults.append({"year": year, "country": n, "delta": v["growth_dev"]})
    top_rows = sorted(rows, key=lambda r: -abs(r["delta"]))[:top]
    return top_rows, faults


def report(blocks: dict, top: int = 10) -> tuple[list, list]:
    out, faults = [], []
    for lab in sorted(blocks):
        r, f = rows_for(lab[:4], blocks[lab], top)
        out += r
        faults += f
    return out, faults


def markdown(rows: list, faults: list) -> str:
    L = ["| Year | Country | Series | Delta | Chain of causes |", "|---|---|---|---|---|"]
    L += [f"| {r['year']} | {r['country']} | {r['series']} | {r['delta']:+.3e} | {r['chain']} |" for r in rows]
    L.append("")
    L.append(f"Deltas with no cause (faults): {len(faults)}" + ("" if not faults else " " + json.dumps(faults)))
    return "\n".join(L)


if __name__ == "__main__":
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    top = int(sys.argv[sys.argv.index("--top") + 1]) if "--top" in sys.argv else 10
    print(markdown(*report(data, top)))
