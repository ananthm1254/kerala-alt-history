"""Commodity balances (T-0103, D15 phase 2 part 1): output + imports = home use + exports, per traded good, stated from what a month's
posts and indicators already carry. Pure and read-only: no engine imports this yet and nothing is posted or changed.

A cell is a number or None. None means "no source", never zero; a residual is only given when every cell it needs is known
(`residual_complete`), and `missing` names the cells that are not. Exports are split from each sector's posted export over the
sector's live lines by the weights of econ_external.yaml (sector_share x export_share, gated by `active_from`, `late` applied):
a derived split, not a posted one. Imports other than rice have no good and land in `unmapped`.
"""
from __future__ import annotations

import yaml

from ..paths import SIM

SPEC_PATH = SIM / "params" / "commodity_balances.yaml"
EXTERNAL_PATH = SIM / "params" / "econ_external.yaml"


def load_spec(path=None, external_path=None) -> dict:
    """The goods map plus, for each export line, its sector weight inputs read from econ_external.yaml."""
    spec = yaml.safe_load((path or SPEC_PATH).read_text(encoding="utf-8"))
    ext = yaml.safe_load((external_path or EXTERNAL_PATH).read_text(encoding="utf-8"))
    lines = {**ext["commodities"], **(ext.get("extra_commodities") or {})}
    late = ext.get("late") or {}
    spec["_lines"] = {k: {"sector": v["sector"], "w": float(v["sector_share"]) * float(v["export_share"]),
                          "active_from": int(v.get("active_from", 0) or 0),
                          "late_from": int(late[k]["from"]) if k in late else None,
                          "w_late": float(late[k].get("sector_share", v["sector_share"])) * float(late[k]["export_share"]) if k in late else None}
                      for k, v in lines.items()}
    return spec


def _weight(line: dict, year) -> float:
    if year is None:
        return line["w"]
    if year < line["active_from"]:
        return 0.0
    if line["late_from"] is not None and year >= line["late_from"]:
        return line["w_late"]
    return line["w"]


def _line_shares(spec: dict, sector: str, year) -> dict[str, float]:
    """{export line: share of the sector's posted exports}, over the lines live in `year`; {} if none."""
    w = {k: _weight(v, year) for k, v in spec["_lines"].items() if v["sector"] == sector}
    tot = sum(w.values())
    return {k: x / tot for k, x in w.items() if x > 0} if tot > 0 else {}


def _add(a, b):
    """None-aware sum: None only if both are None."""
    return b if a is None else (a if b is None else a + b)


def month_balances(posts, indicators, spec, year=None) -> dict:
    """One month. `year` (model year) gates the export lines; None counts every line at its base weight."""
    ind = indicators or {}
    pk = spec["posts"]
    goods_by_line = {g["export_line"]: n for n, g in spec["goods"].items() if g.get("export_line")}
    goods_by_basket = {g["basket_good"]: n for n, g in spec["goods"].items() if g.get("basket_good")}
    users = spec["home_use_users"]
    rice_good = pk["import_good"]["good"]
    cells = {n: {"output": None, "output_t": None, "imports": None, "imports_t": None, "exports": None,
                 "home_use": {u: None for u in users}, "source": {}} for n in spec["goods"]}
    unmapped, totals = [], {"exports": 0.0, "imports": 0.0, "remittances": 0.0}
    for p in posts or []:
        kind, amt = p.get("kind"), float(p.get("amount_lakh", 0.0))
        if kind == pk["export"]["kind"]:
            totals["exports"] += amt
            shares = _line_shares(spec, p.get("sector"), year)
            if not shares:
                unmapped.append({"kind": kind, "sector": p.get("sector"), "engine": p.get("engine"), "amount_lakh": amt,
                                 "reason": "no export line live in this sector"})
            for line, s in shares.items():
                c = cells[goods_by_line[line]]
                c["exports"] = (c["exports"] or 0.0) + amt * s
                c["source"]["exports"] = f"post export, sector {p.get('sector')}, split by econ_external weights"
        elif kind == pk["import_good"]["kind"]:
            totals["imports"] += amt
            if p.get("engine") == pk["import_good"]["engine"]:
                c = cells[rice_good]
                c["imports"] = (c["imports"] or 0.0) + amt
                c["source"]["imports"] = "post import (engine agriculture)"
            else:
                unmapped.append({"kind": kind, "frm": p.get("frm"), "engine": p.get("engine"), "ref": p.get("ref"),
                                 "amount_lakh": amt, "reason": "import post carries no good"})
        elif isinstance(kind, str) and kind.startswith(pk["consumption_prefix"]):
            g = goods_by_basket.get(kind[len(pk["consumption_prefix"]):])
            if g:
                h = cells[g]["home_use"]
                h["households"] = (h["households"] or 0.0) + amt
                cells[g]["source"]["home_use.households"] = f"post {kind}"
            else:
                unmapped.append({"kind": kind, "amount_lakh": amt, "reason": "basket good has no traded good"})
        elif kind == pk["remittance"]["kind"]:
            totals["remittances"] += amt
    t = spec["goods"][rice_good].get("tonnes_indicator") or pk["import_good"]["tonnes_indicator"]
    if t in ind:
        cells[rice_good]["imports_t"] = float(ind[t])
        cells[rice_good]["source"]["imports_t"] = f"indicator {t}"
    for n, g in spec["goods"].items():
        c = cells[n]
        if g.get("indicator") and g["indicator"] in ind:
            c["output_t"] = float(ind[g["indicator"]])
            c["source"]["output_t"] = f"indicator {g['indicator']}"
            if g.get("unit_value_lakh_per_t") is not None:
                c["output"] = c["output_t"] * float(g["unit_value_lakh_per_t"])
                c["source"]["output"] = "indicator tonnes x unit_value_lakh_per_t"
        if c["exports"] is None and posts:
            c["exports"] = 0.0
            c["source"]["exports"] = ("no export line in COMMODITIES" if not g.get("export_line")
                                      else "no export posted for this line's sector or line not live (active_from)")
        _finish(c, users)
    totals["trade_balance"] = totals["exports"] - totals["imports"]
    return {"goods": cells, "totals": totals, "unmapped": unmapped}


def _finish(c: dict, users) -> None:
    """Residual and the missing list for one good; None cells are never zero."""
    h = c["home_use"]
    known = [v for v in h.values() if v is not None]
    c["home_use_total"] = sum(known) if known else None
    miss = [k for k in ("output", "imports", "exports") if c[k] is None] + [f"home_use.{u}" for u in users if h[u] is None]
    c["missing"] = miss
    c["residual_complete"] = not miss
    c["residual"] = (c["output"] + c["imports"] - c["home_use_total"] - c["exports"]) if not miss else None


def year_balances(months, spec) -> dict:
    """Sum the months of `months` ({label: {"posts", "indicators"}}); None-aware per cell. Year from the label's first four digits."""
    out, unmapped = None, []
    totals = {"exports": 0.0, "imports": 0.0, "remittances": 0.0}
    users = spec["home_use_users"]
    for label in sorted(months):
        m = month_balances(months[label].get("posts"), months[label].get("indicators"), spec, year=int(str(label)[:4]))
        for k in totals:
            totals[k] += m["totals"][k]
        unmapped += [{**u, "label": label} for u in m["unmapped"]]
        if out is None:
            out = m["goods"]
            continue
        for n, c in m["goods"].items():
            a = out[n]
            for k in ("output", "output_t", "imports", "imports_t", "exports"):
                a[k] = _add(a[k], c[k])
            for u in users:
                a["home_use"][u] = _add(a["home_use"][u], c["home_use"][u])
            a["source"].update(c["source"])
    out = out or {}
    for c in out.values():
        _finish(c, users)
    totals["trade_balance"] = totals["exports"] - totals["imports"]
    return {"goods": out, "totals": totals, "unmapped": unmapped, "n_months": len(months),
            "unmapped_lakh": sum(u["amount_lakh"] for u in unmapped)}


# ---------------------------------------------------------------------------------------------- live balances (T-0105 step 4)
def live_goods(posts, channels: dict | None = None) -> dict:
    """The month's balance of every good that trades, from the posts that now carry `good` and `partner` (1956 on): exports (econ_m), imports (the
    imports engine, agriculture's rice), home use, output where an engine gives it. For each good
        output + imports - home_use - exports = residual
    with `complete` true only when every term is known: an import good is complete by construction (it is bought for the use that drives it: home use =
    imports); rice closes in tonnes through agriculture.food (harvest - handling loss + imports - consumption - clamped = change of stock); an export good
    has exports and, for the plantation crops, output tonnes, but no value of output (`complete` false: the unit values of the sim are 2-5x the real ones,
    T-0103, so output is not turned into rupees). Also the month's exports and imports by partner. Rs lakh; tonnes where known."""
    channels = channels or {}
    goods: dict[str, dict] = {}
    by_partner = {"exports": {}, "imports": {}}

    def cell(g):
        return goods.setdefault(g, {"output": None, "output_t": None, "imports": 0.0, "home_use": None, "exports": 0.0, "complete": False,
                                    "partners": {"exports": {}, "imports": {}}})

    for p in posts or []:
        if p.get("kind") not in ("export", "import") or not p.get("good"):
            continue
        amt, part = float(p["amount_lakh"]), p.get("partner")
        side = "exports" if p["kind"] == "export" else "imports"
        c = cell(p["good"])
        c[side] += amt
        c["partners"][side][part] = c["partners"][side].get(part, 0.0) + amt
        by_partner[side][part] = by_partner[side].get(part, 0.0) + amt
    food = channels.get("agriculture.food") or {}
    pl = channels.get("plantations.output") or {}
    for g, c in goods.items():
        if c["exports"] == 0.0 and c["imports"] > 0.0:
            c["home_use"], c["complete"] = c["imports"], True                       # an import good: by construction
        if g == "rice" and food:
            c["tonnes"] = {"harvest": food.get("harvest_t"), "losses": food.get("losses_t"), "imports": food.get("imports_t"),
                           "consumption": food.get("consumption_t"), "clamped": food.get("clamped_t"), "stock": food.get("stock_t")}
            c["complete"] = True                                                    # closes through the stock identity of agriculture's ledger (I-4)
        if g in (pl.get("tonnes") or {}):
            c["output_t"] = float(pl["tonnes"][g])
    return {"goods": goods, "by_partner": by_partner}
