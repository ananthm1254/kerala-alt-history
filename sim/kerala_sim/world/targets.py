"""D16 phase 7 step A (T-0113): the target table and its command (`python -m kerala_sim.world targets RUN`).

`params/targets_1950s.yaml` lists indicators with a band and a status (anchor: a real Kerala figure; guide: Ceylon or India, order of magnitude).
`measures(state, months)` computes each indicator from one run's saved World state (`accounts.year`, `econ.year`, `investment.year` when phase 5 posts it,
`households.balance` when phase 6A is built) and the run's indicator months. A measure that cannot be computed returns None and prints "n/a".
Nothing here changes a run. `anchor_findings(run)` feeds section 9 of review.md: an anchor outside its band is a finding, a guide never is.
"""
from __future__ import annotations

import json
from pathlib import Path

from .. import paths, yamlcache

STATE_YEAR_MONTHS = 12


def rows() -> list[dict]:
    return list(yamlcache.load(paths.SIM / "params" / "targets_1950s.yaml")["rows"])


def _g(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def _pct(a, b):
    return None if a is None or not b else 100.0 * float(a) / float(b)


def _ctx(state: dict, months: dict | None) -> dict:
    acc = _g(state, "accounts", "year") or {}
    out = _g(acc, "output", "total")
    imp = _g(acc, "external", "imports_by_good") or {}
    ind: dict = {}
    if months:
        labels = sorted(months)[-STATE_YEAR_MONTHS:]
        ind = {"labels": labels, "rec": [months[k].get("indicators") or {} for k in labels]}
    return {"state": state, "acc": acc, "out": out, "imp": imp, "ind": ind,
            "inv": _g(state, "investment", "year") or {}, "hb": _g(state, "households", "balance") or {}}


def _sum_ind(c, key):
    recs = c["ind"].get("rec") or []
    vals = [r.get(key) for r in recs if isinstance(r.get(key), (int, float))]
    return sum(vals) if len(vals) == len(recs) and vals else None


def _import_share(c, goods):
    tot = _g(c["acc"], "external", "imports")
    if tot is None:
        return None
    return _pct(sum(c["imp"].get(g, 0.0) for g in goods), tot)


def _money(c):
    st = c["acc"].get("stocks") or {}
    if st.get("notes_lakh") is None or st.get("bank_deposits") is None:
        return None, None
    return float(st["notes_lakh"]), float(st["bank_deposits"])


def _wage_total(c):
    inc = c["acc"].get("income") or {}
    return sum(float(inc.get(k) or 0.0) for k in ("wages_private", "wages_public", "wages_other")) or None


def _investment_total(c):
    inv = c["inv"]
    if inv.get("total_lakh") is not None:
        return float(inv["total_lakh"])
    return None


MEASURES = {
    "exports_row_crore": lambda c: (_g(c["acc"], "external", "exports_by_partner", "rest_of_world") or 0.0) / 100.0 if c["acc"] else None,
    "exports_gdp": lambda c: _pct(_g(c["acc"], "external", "exports"), c["out"]),
    "imports_gdp": lambda c: _pct(_g(c["acc"], "external", "imports"), c["out"]),
    "trade_balance_gdp": lambda c: _pct(_g(c["acc"], "external", "trade_balance"), c["out"]),
    "import_food": lambda c: _import_share(c, ("rice", "sugar", "other_food")),
    "import_cloth": lambda c: _import_share(c, ("cloth",)),
    "import_fuel": lambda c: _import_share(c, ("kerosene_fuel", "fuel_inputs")),
    "import_machinery": lambda c: _import_share(c, ("machinery",)),
    "reserve_cover": lambda c: _g(c["acc"], "stocks", "cover_months"),
    "money_gdp": lambda c: _pct(sum(_money(c)), c["out"]) if _money(c)[0] is not None else None,
    "currency_share": lambda c: _pct(_money(c)[0], sum(_money(c))) if _money(c)[0] is not None else None,
    "deposits_gdp": lambda c: _pct(_money(c)[1], c["out"]) if _money(c)[0] is not None else None,
    "credit_deposit": lambda c: _pct(_g(c["acc"], "stocks", "bank_loans"), _g(c["acc"], "stocks", "bank_deposits")),
    # A-HH-S1 (T-0121): gross household saving (financial plus dwellings and own-business investment, the national-accounts definition the
    # band's source uses); before phase 5 is live the two are equal
    "saving_rate": lambda c: _pct(_g(c["acc"], "income", "household_saving_gross") if _g(c["acc"], "income", "household_saving_gross") is not None
                                  else _g(c["acc"], "income", "household_balance"), c["out"]),
    "saving_rate_financial": lambda c: _pct(_g(c["acc"], "income", "household_saving_financial") if _g(c["acc"], "income", "household_saving_financial") is not None
                                            else _g(c["acc"], "income", "household_balance"), c["out"]),
    "investment_rate": lambda c: _pct(_investment_total(c), c["out"]) if _investment_total(c) is not None else (
        100.0 * float(_g(c["state"], "econ", "year", "investment_share")) if _g(c["state"], "econ", "year", "investment_share") is not None else None),
    "investment_public_share": lambda c: _pct(_g(c["inv"], "by_class", "public"), c["inv"].get("total_lakh")) if c["inv"] else None,
    "investment_construction_share": lambda c: _pct(_g(c["inv"], "by_goods", "construction"), c["inv"].get("total_lakh")) if c["inv"] else None,
    "capital_output": lambda c: c["inv"].get("capital_over_output") if c["inv"] else None,
    "consumption_share": lambda c: _pct(_g(c["acc"], "expenditure", "consumption"), c["out"]),
    "government_share": lambda c: _pct(_g(c["acc"], "expenditure", "government"), c["out"]),
    "wage_share": lambda c: _pct(_wage_total(c), c["out"]),
    "poverty_pct": lambda c: _g(c["acc"], "welfare", "annual", "poverty_pct"),
    "rubber_t": lambda c: _sum_ind(c, "rubber_output_t"),
    "tea_t": lambda c: _sum_ind(c, "tea_output_t"),
    "debt_incidence": lambda c: c["hb"].get("debt_incidence_pct") if c["hb"] else None,
    "tenant_share": lambda c: c["hb"].get("tenant_share_pct") if c["hb"] else None,
}


def measures(state: dict, months: dict | None = None) -> dict:
    c = _ctx(state, months)
    out = {}
    for r in rows():
        try:
            v = MEASURES[r["measure"]](c)
        except (TypeError, ZeroDivisionError, KeyError):
            v = None
        out[r["id"]] = None if v is None else float(v)
    return out


def verdict(row: dict, v: float | None) -> str:
    if v is None:
        return "n/a"
    lo, hi = row["band"]
    return "in" if lo <= v <= hi else ("below" if v < lo else "above")


def load_run(run: Path) -> tuple[dict, dict | None, str]:
    run = Path(run)
    for sub in ("world_approved", "world"):
        p = run / sub / "world.json"
        if p.is_file():
            state = json.loads(p.read_text(encoding="utf-8"))["state"]
            mp = run / "months.json"
            months = json.loads(mp.read_text(encoding="utf-8")) if mp.is_file() else None
            year = (_g(state, "accounts", "year") or {}).get("label", "?")
            return state, months, str(year)
    raise FileNotFoundError(f"no saved World under {run}")


def table(vals: dict, year: str = "") -> str:
    lines = [f"Target table, year {year}: anchors are real Kerala figures (an anchor outside its band is a finding); guides are Ceylon/India order of magnitude.", "",
             "| Indicator | Sim | Band | Unit | Status | Verdict | Source |", "|---|---|---|---|---|---|---|"]
    for r in rows():
        v = vals.get(r["id"])
        lo, hi = r["band"]
        lines.append(f"| {r['label']} | {'n/a' if v is None else f'{v:,.2f}'} | {lo:g} to {hi:g} | {r['unit']} | {r['status']} | {verdict(r, v)} | {r['source'][:90]} |")
    return "\n".join(lines)


def anchor_findings(run: Path) -> list[dict]:
    try:
        state, months, _ = load_run(run)
    except FileNotFoundError:
        return []
    vals = measures(state, months)
    return [{"id": r["id"], "indicator": r["label"], "sim": round(vals[r["id"]], 3), "band": r["band"], "verdict": verdict(r, vals[r["id"]])}
            for r in rows() if r["status"] == "anchor" and vals.get(r["id"]) is not None and verdict(r, vals[r["id"]]) != "in"]
