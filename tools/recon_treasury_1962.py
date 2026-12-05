"""Milestone 9C: the 1962 Treasury, head by head, Core v3 (econ_rs.mode 0, fiscal.py, every `gov` post of the month) against the Rust
engine (econ_rs.mode 2, MonthlyOutput's fiscal heads). Neutral 1962, politics, legislature and government on; Rs lakh a month, the
1962 mean.

    python tools/recon_treasury_1962.py [--months 12] [--out PATH]
"""
from __future__ import annotations

import argparse
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "sim"))
PYMODULE = ROOT / "rust" / "kerala_econ" / "target" / "pymodule"
if PYMODULE.is_dir():
    sys.path.append(str(PYMODULE))
from kerala_sim.core_v3 import econ_rs_core  # noqa: E402
from kerala_sim.core_v3.levers import Levers  # noqa: E402
from kerala_sim.core_v3.tick import build  # noqa: E402

RS_REV = ("rev_hh_tax", "rev_sales_tax", "rev_ration", "rev_tariff", "export_duty_revenue", "slide_duty_revenue", "rev_corp_tax", "rev_soe_dividends",
          "ext_aid_grant", "rbk_remit", "rev_excise")
RS_EXP = ("public_wage_bill", "gov_goods", "plan_purchases", "gov_procurement", "stab_subsidy_paid", "gov_interest", "gov_grants",
          "nationalisation_comp", "gov_works", "gov_transfers", "gov_inkind_paid")


def v3_year(months: int, sets=()) -> tuple[dict, list]:
    lv = Levers.load()
    for k, v, at in sets:
        lv.set(k, v, at)
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
    acc, nl = defaultdict(float), []
    for _ in range(months):
        r = sim.step()
        for flow, frm, to, a in sim.m["posts"]:
            if frm == "gov" and to != "gov":
                acc[f"out  {flow.split('|')[0]} -> {to}"] += a / months
            elif to == "gov" and frm != "gov":
                acc[f"in   {flow.split('|')[0]} <- {frm}"] += a / months
        nl.append(float(r["gov_nl"]))
    return dict(acc), nl


def rs_year(months: int, sets=()) -> tuple[dict, list]:
    lv = Levers.load()
    lv.set("econ_rs.mode", 2, "1962-01")
    for k, v, at in sets:
        lv.set(k, v, at)
    sim = build(seed=1962, levers=lv, politics=True, legislature=True, government=True)
    raw = []
    orig = econ_rs_core._write

    def keep(s, eng, out):
        raw.append((dict(out), dict(s.m.get("econ_rs_input") or {})))
        orig(s, eng, out)
    econ_rs_core._write = keep
    nl = []
    try:
        for _ in range(months):
            r = sim.step()
            nl.append(float(r["gov_nl"]))
    finally:
        econ_rs_core._write = orig
    acc = defaultdict(float)
    for out, inp in raw:
        for k in RS_REV + RS_EXP:
            acc[k] += float(out.get(k, 0.0) or 0.0) / months
        acc["input: abkari_excise_lakh"] += float(inp.get("abkari_excise_lakh") or 0.0) / months
        acc["input: gov_transfers"] += float(inp.get("gov_transfers") or 0.0) / months
        acc["input: gov_extra_spend"] += sum(float(v) for _, v in (inp.get("gov_extra_spend") or [])) / months
        for k in ("fiscal_revenue", "fiscal_expenditure", "fiscal_balance", "ext_aid_loan", "ext_interest", "rbk_bond_interest", "nominal_gdp"):
            acc[k] += float(out.get(k, 0.0) or 0.0) / months
    return dict(acc), nl


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--months", type=int, default=12)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    v3, nl0 = v3_year(a.months)
    rs, nl2 = rs_year(a.months)
    lines = ["## Core v3 (mode 0): every Treasury post, 1962 mean, Rs lakh a month", "", "| Head | Lakh/mo |", "|---|---:|"]
    lines += [f"| {k} | {v:.1f} |" for k, v in sorted(v3.items())]
    tin = sum(v for k, v in v3.items() if k.startswith("in"))
    tout = sum(v for k, v in v3.items() if k.startswith("out"))
    lines += [f"| **in - out** | **{tin - tout:.1f}** |", f"| gov_nl (ledger) | {np.mean(nl0):.1f} |", ""]
    lines += ["## Rust (mode 2): fiscal heads, 1962 mean", "", "| Head | Lakh/mo |", "|---|---:|"]
    lines += [f"| {k} | {v:.1f} |" for k, v in rs.items()]
    lines += [f"| gov_nl (fiscal_balance) | {np.mean(nl2):.1f} |", ""]
    text = "\n".join(lines)
    print(text)
    if a.out:
        Path(a.out).write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
