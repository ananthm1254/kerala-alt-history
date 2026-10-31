"""D5 section 10 budget check (T-0069b item 6; a report, not a bar): re-make the ME 1126 (1950) and ME 1127 (1951) budgets from their
1949 and 1950 states with the agent's budget rule (kits/agent.envelope and allocate) and report the head-by-head differences from the
approved budgets.

State of year t-1: the approved budget heads of ME t-1 (budget_1125.json for 1949; the July month pages' budget sentences for 1950).
Revenue of year t: the approved revenue (the agent sees the forecast). The rule: envelope = deficit_gdp x GDP - (spending_{t-1} - revenue_t)
with GDP = revenue / 0.07 (A-GV15); allocation by the weak diminishing-gain rule with need = the previous head (A-GV13). Heads new in year t
(census, Games, Korea team, smallpox drive) are not in the agent's choice set and show as differences. Run from sim/:
`python -m backtests.budget_check_1950_51`; it prints a Markdown table and writes backtests/REPORT_budget_check_1950_51.md.
"""
from __future__ import annotations

import json
import re

import yaml

from kerala_sim import paths
from kerala_sim.world.kits import agent as ag

TL = paths.ROOT / "timeline"


def parse_budget(text: str) -> dict:
    m = re.search(r"budget for (ME \d+): revenue Rs ([\d,]+) lakh, expenditure Rs ([\d,]+) lakh.*?;(.*?)\(figures", text)
    heads = {}
    for part in m.group(4).split(";"):
        mm = re.match(r"\s*(.*?) Rs ([\d,\.]+) lakh", part)
        if mm:
            heads[mm.group(1).strip().replace("general administration and police", "general administration and police")] = float(mm.group(2).replace(",", ""))
    return {"label": m.group(1), "revenue": float(m.group(2).replace(",", "")), "expenditure": float(m.group(3).replace(",", "")), "heads": heads}


def approved(year: int) -> dict:
    if year == 1949:
        d = json.loads((paths.RUNS / "month-1949-s1949" / "budget_1125.json").read_text(encoding="utf-8"))
        return {"label": d["label"], "revenue": d["revenue_total"], "expenditure": d["expenditure_total"], "heads": {k: float(v) for k, v in d["expenditure"].items()}
                if isinstance(d["expenditure"], dict) else {}}
    month = {1950: "1950/07.md", 1951: "1951/07.md"}[year]
    line = next(l for l in (TL / month).read_text(encoding="utf-8").splitlines() if "presents the budget for ME" in l)
    return parse_budget(line)


def remake(year: int) -> dict:
    prev, cur = (approved(year - 1) if year > 1950 else approved(1949)), approved(year)
    cfg = ag.load_config()
    b = cfg["budget"]
    # T-0068b item 5, step 1 of D5 section 5: the baseline is E1's own rule (a head grows with nominal GDP^eps, GDP growth taken as the revenue
    # forecast's growth), and the envelope is the room above that baseline; the agent then chooses how much of the room to spend.
    eps = (yaml.safe_load((paths.SIM / "params" / "econ_fiscal.yaml").read_text(encoding="utf-8")) or {}).get("spend_eps") or {}
    g = cur["revenue"] / prev["revenue"] if prev.get("revenue") else 1.0
    scale = float(b.get("baseline_eps_scale", 1.0))        # T-0076 item 4 (A-GV30): the refit of E1's elasticities
    base = {h: v * g ** (float(eps.get(h, 1.0)) * scale) for h, v in prev["heads"].items() if h in cur["heads"] and h != "interest"}
    spending_base = sum(base.values()) + prev["heads"].get("interest", 0.0)
    gdp = cur["revenue"] / 0.07
    room = ag.envelope(cur["revenue"], spending_base, gdp, float(b["deficit_gdp"]))
    save_w = float(ag.weights_for("congress", cfg)["w_cost"]) * float(b.get("save_pressure", 0.0))
    delta = ag.allocate(room, base, dict(base), (b.get("family_priority") or {}).get("congress", {}), float(b["step_lakh"]), float(b["diminishing"]), float(b["cut_cap"]),
                        float(b.get("spend_weight", 1.0)), save_w)
    rows = []
    for h in sorted(cur["heads"]):
        made = base.get(h, 0.0) + delta.get(h, 0.0) if h in base else None
        rows.append({"head": h, "approved": cur["heads"][h], "previous": prev["heads"].get(h), "agent": made, "diff": None if made is None else round(made - cur["heads"][h], 1)})
    return {"year": year, "label": cur["label"], "envelope_lakh": round(room, 1), "approved_total": cur["expenditure"], "rows": rows}


def report() -> str:
    out = ["# D5 section 10 budget check, 1950 and 1951 (T-0069b item 6, redone in T-0068b item 5; a report, not a bar)", "",
           "The agent's rule applied to the previous year's approved heads, against the approved ME 1126 and ME 1127 heads. Step 1 is E1's own baseline "
           "(each head grows with the revenue forecast's growth to the power of its `spend_eps`); the envelope is 1.5% of GDP minus the baseline deficit; "
           "and the envelope is now a choice: a step of Rs 10 lakh is spent only while its gain in the head beats the value of saving the room "
           "(`budget.save_pressure`, A-GV24). New heads of the year are outside the choice set.", ""]
    for y in (1950, 1951):
        r = remake(y)
        out += [f"## {r['label']} ({y}): envelope Rs {r['envelope_lakh']} lakh, approved expenditure Rs {r['approved_total']:.0f} lakh", "",
                "| Head | previous | approved | agent | agent - approved |", "|---|---:|---:|---:|---:|"]
        for x in r["rows"]:
            f = lambda v: "-" if v is None else f"{v:,.1f}"
            out.append(f"| {x['head']} | {f(x['previous'])} | {f(x['approved'])} | {f(x['agent'])} | {f(x['diff'])} |")
        sh = [x for x in r["rows"] if x["agent"] is not None]
        tot_a, tot_c = sum(x["agent"] for x in sh), sum(x["approved"] for x in sh)
        out += [f"| **Total of the heads the agent can change** | | {tot_c:,.1f} | {tot_a:,.1f} | {tot_a - tot_c:+,.1f} ({100 * (tot_a / tot_c - 1):+.1f}%) |", ""]
    out += ["T-0076 item 4 (A-GV30, A-GV24): E1's elasticities are scaled by `budget.baseline_eps_scale` (0.61, the least-squares fit; run this module with `fit`) and `budget.save_pressure` is 4.0. "
            "Before, the heads were +17.2% (1950) and +15.0% (1951) over canon in total (scale 1.0, save pressure 2.0). The check re-makes the budgets; it changes no approved number.", ""]
    return "\n".join(out)


def fit() -> float:
    """The least-squares scale s on E1's spend_eps so that ln(approved head / previous head) = s x eps x ln(revenue growth), over the heads in both years."""
    import math
    eps = (yaml.safe_load((paths.SIM / "params" / "econ_fiscal.yaml").read_text(encoding="utf-8")) or {}).get("spend_eps") or {}
    xs, ys = [], []
    for y in (1950, 1951):
        prev, cur = approved(y - 1), approved(y)
        g = cur["revenue"] / prev["revenue"]
        for h, v in prev["heads"].items():
            if h in cur["heads"] and h != "interest" and v > 0 and h in eps:
                xs.append(float(eps[h]) * math.log(g))
                ys.append(math.log(cur["heads"][h] / v))
    return sum(x * y for x, y in zip(xs, ys)) / sum(x * x for x in xs)


if __name__ == "__main__":
    import sys
    if sys.argv[1:] == ["fit"]:
        print(round(fit(), 3))
        raise SystemExit
    t = report()
    (paths.SIM / "backtests" / "REPORT_budget_check_1950_51.md").write_text(t, encoding="utf-8")
    print(t)
