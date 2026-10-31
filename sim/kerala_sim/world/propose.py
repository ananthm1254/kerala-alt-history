"""`propose <year>`: the generated year proposal from the year's kickoff (D6 §3). Sections 1, 3 and 5 are built from
the kickoff's files (ensemble.csv, decisions.json, seeds.json, alarms.json) and the calendar; sections 2, 4 and 6 are
stubs until phase C (forks, arc progress, new assumptions). Every number cites the kickoff run. The section is
printed by default and written into timeline/<year>/_year.md only with --write (Claude reviews it before the user)."""
from __future__ import annotations

import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

from .. import calendar, paths
from . import steer as S

SECTION = "## Year proposal (generated)"
# headline indicators (monthly World indicators): the stocks are read at the year's last month, the flows are summed
# over the year's months per seed
HEADLINE = [
    "population_m", "cdr", "cpi_yoy", "rice_stock_months", "rice_imports_t", "stabilisation_fund_lakh",
    "fund_transfer_lakh", "govt_approval_pct", "intention_ksc", "intention_cpk", "unrest", "hazards_fired", "news_active",
    "leg_acts", "leg_no_confidence", "leg_disorder", "dev_spent_lakh", "dev_running_cost_lakh", "dev_projects_open",
    "power_supply_mw", "power_factor", "dev_jobs", "private_credit_capital_lakh", "dev_debt_outstanding_lakh",
    "econ_gdp_crore", "adult_literacy",
]
FLOWS = {"rice_imports_t", "fund_transfer_lakh", "hazards_fired", "leg_acts", "leg_no_confidence", "leg_disorder",
         "dev_spent_lakh"}
SCHEDULED_LAYERS = ("S", "D", "L")


def kickoff_dir(year: int) -> Path:
    steer = S.load(year)
    return paths.RUNS / f"kickoff-{year}-s{steer['seeds']['canon']}"


def _fmt(x: float) -> str:
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    return f"{x:,.0f}" if abs(x) >= 1000 else f"{x:,.2f}"


def _band(vals) -> tuple:
    v = np.asarray([x for x in vals if x is not None and not np.isnan(x)], dtype=float)
    if v.size == 0:
        return None, None, None
    return tuple(float(np.percentile(v, q)) for q in (10, 50, 90))


def section_bands(ens: pd.DataFrame, year: int) -> list[str]:
    months = sorted(m for m in ens["month"].unique() if m.startswith(f"{year}-"))
    last = months[-1]
    lines = ["| Indicator | basis | 10th | 50th | 90th |", "|---|---|---:|---:|---:|"]
    present = set(ens["indicator"])
    for ind in HEADLINE:
        if ind not in present:
            continue
        sub = ens[(ens["indicator"] == ind) & ens["month"].isin(months)]
        if ind in FLOWS:
            vals = sub.groupby("seed")["value"].sum().tolist()
            basis = f"{year} total"
        else:
            vals = sub[sub["month"] == last].set_index("seed")["value"].reindex(sorted(sub["seed"].unique())).tolist()
            basis = last
        p10, p50, p90 = _band(vals)
        lines.append(f"| {ind} | {basis} | {_fmt(p10)} | {_fmt(p50)} | {_fmt(p90)} |")
    return lines


def section_scheduled(year: int) -> list[str]:
    lines = []
    for m, dues in calendar.year_schedule(year).items():
        items = [d for d in dues if d.item.get("layer") in SCHEDULED_LAYERS]
        for d in items:
            lines.append(f"- {year}-{m:02d}: {d.line()}")
    if not lines:
        lines.append("- No scheduled (S, D, L) calendar items fall in this year.")
    lines.append("- Real dated events with their fate (MONTHLY.md §3): not yet built into the proposal.")
    return lines


def section_alarms(alarms: list, seeds: list, year: int) -> list[str]:
    halted = [s["seed"] for s in seeds if s.get("halt")]
    nonconv = sum(int(s.get("nonconvergence", 0)) for s in seeds)
    lines = [
        "- No plausibility envelopes exist yet (sim/params/envelopes.yaml is not built), so no indicator is checked: "
        f"alarms: {len(alarms)}.",
        f"- Non-convergence: {nonconv} sweep(s) not converged across {len(seeds)} seeds.",
    ]
    if halted:
        lines.append(f"- Seeds that halted in {year}: {halted}.")
    return lines


def section_forks(kd: Path) -> list[str]:
    """Section 2 (T-0069, D5 9 / D6 4): the government agent's forks. Reads `forks.json` of the kickoff, a list of per-seed
    records {seed, choices: [ids], forks: [{id, importance, reasons, stop, prob}]}. Lists every flagged fork with the share of
    seeds that raised it, and the choices whose modal outcome holds in under 60% of seeds."""
    from .kits import agent as ag
    p = Path(kd) / "forks.json"
    if not p.is_file():
        return ["No forks file in the kickoff (`forks.json`); the government agent writes none before 1952."]
    recs = json.loads(p.read_text(encoding="utf-8"))
    n = max(1, len(recs))
    flagged: dict = {}
    for r in recs:
        for f in r.get("forks", []):
            d = flagged.setdefault(f["id"], {"n": 0, "importance": f["importance"], "reasons": set(), "stop": False})
            d["n"] += 1
            d["reasons"].update(f.get("reasons", []))
            d["stop"] = d["stop"] or bool(f.get("stop"))
    out = ["| Choice | importance | seeds | reasons | stops the run |", "|---|---|---:|---|---|"]
    for i, d in sorted(flagged.items()):
        out.append(f"| {i} | {d['importance']} | {d['n']}/{n} | {'; '.join(sorted(d['reasons']))} | {'yes' if d['stop'] else 'no'} |")
    unstable = ag.ensemble_unstable([r.get("choices", []) for r in recs], float(ag.load_config()["forks"]["ensemble_modal_below"]))
    out += ["", "Choices whose modal outcome holds in under 60% of seeds: " + (", ".join(f"{i} ({s:.0%})" for i, s in unstable.items()) or "none") + "."]
    return out


def build(year: int) -> str:
    """The generated proposal text (the section, without the file it goes into)."""
    kd = kickoff_dir(year)
    ens = pd.read_csv(kd / "ensemble.csv")
    alarms = json.loads((kd / "alarms.json").read_text(encoding="utf-8"))
    seeds = json.loads((kd / "seeds.json").read_text(encoding="utf-8"))
    n = len(seeds)
    out = [
        SECTION,
        "",
        f"Generated by `python -m kerala_sim.world propose {year}` from `runs/{kd.name}` "
        f"({n} seeds). Nothing here is canon until the user approves it.",
        "",
        "### 1. The year in the ensemble",
        "Bands across the seeds (10th, 50th and 90th percentile). Stocks are read at the year's last month; flows are "
        "summed over the year.",
        "",
        *section_bands(ens, year),
        "",
        "### 2. Forks",
        "The government agent's flagged choices and the choices the ensemble splits on (Claude adds the knock-on differences and a recommendation).",
        "",
        *section_forks(kd),
        "",
        "### 3. Scheduled events",
        *section_scheduled(year),
        "",
        "### 4. Arc progress",
        "After phase C: the long-range arcs' soft targets against the ensemble.",
        "",
        "### 5. Alarms",
        *section_alarms(alarms, seeds, year),
        "",
        "### 6. New assumptions and catalogue entries",
        "After phase C.",
        "",
    ]
    return "\n".join(out)


def write_section(year: int, text: str) -> Path:
    """Put the section into timeline/<year>/_year.md: replace an existing generated section (up to the next level-2
    heading) or append it."""
    target = paths.ROOT / "timeline" / str(year) / "_year.md"
    target.parent.mkdir(parents=True, exist_ok=True)
    old = target.read_text(encoding="utf-8") if target.is_file() else ""
    block = text.rstrip("\n") + "\n"
    if SECTION in old:
        pattern = re.compile(re.escape(SECTION) + r".*?(?=\n## |\Z)", re.S)
        new = pattern.sub(lambda _m: block.rstrip("\n"), old, count=1)
    else:
        new = old.rstrip("\n") + "\n\n" + block if old else block
    target.write_text(new, encoding="utf-8")
    return target


def propose(year: int, write: bool = False) -> str:
    text = build(year)
    if write:
        print(f"written: {write_section(year, text)}")
    return text
