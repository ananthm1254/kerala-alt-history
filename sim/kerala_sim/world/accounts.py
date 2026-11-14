"""The national accounts of one month, built from the month's ledger posts (T-0094, D15 phase 0, section 6).

Pure functions on plain dicts: no World, no random draws, no file reads, no imports from the engines. Money is in
Rs lakh. `is_current` is the rule that separates a current flow from a financial leg; every post is placed by the
`KIND_BLOCK` table below, and a post kind the table does not know is reported in `unclassified` (never dropped).

Blocks
------
output       value by sector, from `econ_m.sector_month` (None without the channel)
income       wages, transfers, remittances, interest received, direct tax and the households' posted balance
government   the budget: revenue and spending by kind, net lending, borrowing and repayments
external     the balance of payments: trade, remittances, interest abroad, grants, current and capital accounts
stocks       reserves, notes and bank/debt stocks, from `rbk.sheet` and `ledger.balances`
welfare      poverty, Gini, the deprived share, unemployment and population, from the published channels
expenditure  GDP by spending: consumption, government, exports and imports, against output, and what is not posted yet
financial_other  financial legs that belong to no report block above
unclassified every post of a kind the table does not know

The two identities this module is built around (checked on the approved 1955 run):
- current posts to `gov` less current posts from `gov` = the ledger's `ledger_gov_net_lending_lakh`;
- everything the rest of the world (`row`) pays less everything it is paid = the month's change in
  `ledger_rbk_reserves_lakh` (the balance of payments, current plus capital).
"""
from __future__ import annotations

from . import balances as goods_balances

# -------------------------------------------------------------------------------------------------- the kind table
# One line per post kind, or per longest prefix (a trailing ":"). `_blocks` returns the report blocks a kind feeds;
# a kind absent here is `unclassified`. A new post kind is one line.
KIND_BLOCK: dict[str, tuple[str, ...]] = {
    # --- current flows
    "export": ("external",),
    "import": ("external",),
    "transfer:remittance": ("income", "external"),
    "transfer:": ("income",),
    "wage:": ("income",),
    "interest:": ("income", "external"),
    "tax:": ("income", "government"),
    "gov_purchase:": ("government",),
    "investment:": ("expenditure",),         # T-0113 (D16 phase 5): the investment register's purchases, an investor paying a selling sector
    "sales:firms_agent": ("income",),        # T-0075a: a household payment (the firms' agent's sales receipt)
    "consumption:": ("income", "expenditure"),   # T-0095: the cells' consumption, a household payment to a firm
    "profit:": ("income",),                  # T-0095: the profit drawings the firms pay the households
    "sales:ration": ("income", "government"),   # T-0099: households pay the food department (the treasury) for the ration
    "trade:": ("government",),               # T-0099: the food department's purchase of home-grown rice (not government consumption)
    "aid_grant": ("external",),
    # --- financial legs: the budget's financing, the balance of payments' capital account, or financial_other
    "loan": ("government", "external"),
    "repay": ("government", "external"),
    "loan:private_credit": ("financial_other",),
    "repay:private_credit": ("financial_other",),
    "bank_credit": ("financial_other",),
    "bank_repay": ("financial_other",),
    "bank_failure_loss": ("financial_other",),
    "currency": ("financial_other",),
    "default:private_credit": ("financial_other",),
    "dev_deposit:": ("financial_other",),
    "fund": ("financial_other",),
    "fund_release": ("financial_other",),
    "rebase:": ("financial_other",),         # T-0096: the money-stock re-basing (financial transfers and their capital posts)
}

GOV_DEBT = ("gov_debt_dom", "gov_debt_ext")     # the instruments of the government's own borrowing

GAPS = ["household consumption is not posted (D15 phase 1)", "private investment is not posted (D15 phase 5)"]

SOURCES = {
    "output": "econ_m.sector_month.sectors[*].value_lakh",
    "income": "posts wage:*, transfer:*, interest:* to hh, tax:* from hh, and every current post to/from hh",
    "government": "current posts to/from gov; loan and repay of instrument gov_debt_dom and gov_debt_ext",
    "external": "every post touching row: export, import, transfer:remittance, interest:*, aid_grant, loans and repayments",
    "expenditure": "consumption: posts and every current hh payment (consumption), gov_purchase:* and wage:public (government), "
                   "export and import (external), and econ_m.sector_month for output",
    "stocks": "rbk.sheet (reserves, notes, cover, backing) and ledger.balances (debt, deposits, loans)",
    "welfare": "households.month (poverty, Gini, persons, deprived), labour.month (unemployment) and indicators[demog_pop_m]",
    "financial_other": "financial legs that belong to no report block and do not touch row",
    "unclassified": "post kinds not in KIND_BLOCK",
}


def blocks_of(kind: str) -> tuple[str, ...] | None:
    """The report blocks a post kind feeds, or None when the table does not know it (the longest prefix wins)."""
    if kind in KIND_BLOCK:
        return KIND_BLOCK[kind]
    best: str | None = None
    for key in KIND_BLOCK:
        if key.endswith(":") and kind.startswith(key) and (best is None or len(key) > len(best)):
            best = key
    return KIND_BLOCK[best] if best is not None else None


def is_current(post: dict) -> bool:
    """A post is a current flow when it has no `instrument` key and no truthy `capital` key; else it is a financial leg."""
    return "instrument" not in post and not post.get("capital")


def _amt(post: dict) -> float:
    return float(post.get("amount_lakh", 0.0))


def _row_net(posts) -> float:
    """Net into Kerala: what row pays less what it is paid (a post from row is +, a post to row is -)."""
    out = 0.0
    for p in posts:
        if p.get("frm") == "row":
            out += _amt(p)
        elif p.get("to") == "row":
            out -= _amt(p)
    return out


def _channel(channels: dict | None, path: str):
    return (channels or {}).get(path)


# ---------------------------------------------------------------------------------------------------- one month
def month_accounts(record: dict, channels: dict | None = None, prev_reserves_lakh: float | None = None) -> dict:
    """One month's accounts, Rs lakh. `record` is a month record (`posts`, `indicators`); `channels` is an optional dict
    of published values keyed by path; a block whose channel is absent is None or empty (never an exception)."""
    channels = channels or {}
    posts = list(record.get("posts") or [])
    indicators = record.get("indicators") or {}
    label = record.get("label", indicators.get("label"))

    current = [p for p in posts if is_current(p)]

    def touches_row(p) -> bool:
        return p.get("frm") == "row" or p.get("to") == "row"

    def is_gov_debt(p) -> bool:
        return p.get("kind") in ("loan", "repay") and p.get("instrument") in GOV_DEBT

    # ---- output (econ_m.sector_month)
    output = None
    sm = _channel(channels, "econ_m.sector_month")
    if sm:
        by_sector = {s: float(v["value_lakh"]) for s, v in (sm.get("sectors") or {}).items()
                     if v.get("value_lakh") is not None}
        output = {"by_sector": by_sector, "total": sum(by_sector.values())}

    # ---- income (households)
    wages_private = {p.get("sector"): 0.0 for p in current if p.get("kind") == "wage:private"}
    wages_public = 0.0
    wages_other = 0.0
    transfers: dict[str, float] = {}
    remittances_income = 0.0
    interest_received = 0.0
    direct_tax = 0.0
    consumption: dict[str, float] = {}
    consumption_total = 0.0
    drawings = 0.0
    receipts = payments = 0.0
    hh_physical = hh_shares = 0.0                     # A-HH-S1 (T-0121): households' investment (dwellings, own businesses) and share purchases are saving, not spending
    for p in current:
        kind = p.get("kind", "")
        amount = _amt(p)
        if kind == "wage:private":
            wages_private[p.get("sector")] += amount
        elif kind == "wage:public":
            wages_public += amount
        elif kind.startswith("wage:"):
            wages_other += amount
        elif kind.startswith("transfer:"):
            if kind == "transfer:remittance":
                remittances_income += amount
            else:
                transfers[kind] = transfers.get(kind, 0.0) + amount
        elif kind.startswith("interest:") and p.get("to") == "hh":
            interest_received += amount
        elif kind.startswith("tax:") and p.get("frm") == "hh":
            direct_tax += amount
        elif kind.startswith("consumption:"):
            consumption[kind] = consumption.get(kind, 0.0) + amount
        elif kind.startswith("profit:") and p.get("to") == "hh":
            drawings += amount
        if p.get("frm") == "hh" and not kind.startswith(("tax:", "investment:")):
            consumption_total += amount
        if p.get("to") == "hh":
            receipts += amount
        if p.get("frm") == "hh":
            payments += amount
            if kind.startswith("investment:") and "instrument" not in p:
                hh_physical += amount
            elif kind == "share_issue":
                hh_shares += amount
    income = {
        "wages_private_by_sector": wages_private,
        "wages_private": sum(wages_private.values()),
        "wages_public": wages_public,
        "wages_other": wages_other,
        "transfers": transfers,
        "remittances": remittances_income,
        "interest_received": interest_received,
        "direct_tax": direct_tax,
        "consumption": consumption,
        "consumption_total": consumption_total,
        "drawings": drawings,
        "household_receipts": receipts,
        "household_payments": payments,
        "household_balance": receipts - payments,
    }
    if hh_physical or hh_shares:                      # only from D16 phase 5 live (1957): before it the dict is as approved
        income["household_investment"] = hh_physical
        income["household_share_purchases"] = hh_shares
        income["household_saving_financial"] = receipts - payments + hh_shares
        income["household_saving_gross"] = receipts - payments + hh_shares + hh_physical

    # ---- government (the budget)
    revenue: dict[str, float] = {}
    spending: dict[str, float] = {}
    borrowing: dict[str, float] = {}
    repayments: dict[str, float] = {}
    for p in current:
        kind = p.get("kind", "")
        amount = _amt(p)
        if p.get("to") == "gov":
            revenue[kind] = revenue.get(kind, 0.0) + amount
        if p.get("frm") == "gov":
            spending[kind] = spending.get(kind, 0.0) + amount
    for p in posts:
        if not is_gov_debt(p):
            continue
        kind = p.get("kind")
        amount = _amt(p)
        if kind == "loan":                     # the lender is the payer
            lender = p.get("frm")
            borrowing[lender] = borrowing.get(lender, 0.0) + amount
        else:                                  # a repayment runs from the government to the lender it repays
            lender = p.get("to")
            repayments[lender] = repayments.get(lender, 0.0) + amount
    revenue_total = sum(revenue.values())
    spending_total = sum(spending.values())
    government = {
        "revenue": revenue,
        "spending": spending,
        "revenue_total": revenue_total,
        "spending_total": spending_total,
        "net_lending": revenue_total - spending_total,
        "borrowing": borrowing,
        "repayments": repayments,
    }

    # ---- external (the balance of payments)
    exports_by_sector: dict[str, float] = {}
    imports_by_payer: dict[str, float] = {}
    for p in current:
        kind = p.get("kind")
        if kind == "export":
            exports_by_sector[p.get("sector")] = exports_by_sector.get(p.get("sector"), 0.0) + _amt(p)
        elif kind == "import":
            imports_by_payer[p.get("frm")] = imports_by_payer.get(p.get("frm"), 0.0) + _amt(p)
    exports = sum(exports_by_sector.values())
    imports = sum(imports_by_payer.values())
    services_paid = sum(_amt(p) for p in current if p.get("kind", "").startswith("services:") and p.get("to") == "row")      # A-FL-4: current account, not trade
    remittances_ext = _row_net(p for p in current if p.get("kind") == "transfer:remittance")
    interest_paid_abroad = sum(_amt(p) for p in current if p.get("kind", "").startswith("interest:") and p.get("to") == "row")
    grants = _row_net(p for p in current if p.get("kind") == "aid_grant")
    current_row = [p for p in current if touches_row(p)]
    grants_posts = [p for p in current if p.get("kind") == "aid_grant"]
    current_account = _row_net(p for p in current_row if p.get("kind") != "aid_grant")
    capital_posts = [p for p in posts if not is_current(p) and touches_row(p)]
    capital_account = _row_net(capital_posts) + _row_net(grants_posts)
    overall = _row_net(posts)
    reserves = indicators.get("ledger_rbk_reserves_lakh")
    reserves_change = None
    if reserves is not None and prev_reserves_lakh is not None:
        reserves_change = float(reserves) - float(prev_reserves_lakh)
    live = goods_balances.live_goods(posts, channels)
    external = {
        "exports_by_good": {g: c["exports"] for g, c in live["goods"].items() if c["exports"]},
        "imports_by_good": {g: c["imports"] for g, c in live["goods"].items() if c["imports"]},
        "exports_by_partner": live["by_partner"]["exports"],
        "imports_by_partner": live["by_partner"]["imports"],
        "exports_by_sector": exports_by_sector,
        "exports": exports,
        "imports_by_payer": imports_by_payer,
        "imports": imports,
        "trade_balance": exports - imports,
        "services_paid": services_paid,
        "remittances": remittances_ext,
        "interest_paid_abroad": interest_paid_abroad,
        "grants": grants,
        "current_account": current_account,
        "capital_account": capital_account,
        "overall": overall,
        "reserves_change": reserves_change,
        "residual": None if reserves_change is None else reserves_change - overall,
    }

    # ---- expenditure (T-0095, D15 phase 1 item 8: GDP by spending beside output)
    consumption_by_sector: dict[str, float] = {}
    for p in current:
        if p.get("kind", "").startswith("consumption:"):
            sector = p.get("sector")
            consumption_by_sector[sector] = consumption_by_sector.get(sector, 0.0) + _amt(p)
    government_exp = sum(_amt(p) for p in current if p.get("kind", "").startswith("gov_purchase:"))
    government_exp += sum(_amt(p) for p in current if p.get("kind") == "wage:public")
    # T-0113 (D16 phase 5): from the month the register is live its purchases are spending: the investment: posts, the Development Fund works and the state enterprises' capex
    # (already posted as gov_purchase:development / gov_purchase:firms_agent: the same money, labelled investment) and the imported machinery the imports engine pays.
    inv_ch = _channel(channels, "investment.month") or {}
    inv_live = bool(inv_ch.get("live"))
    investment = {"live": inv_live, "register_lakh": inv_ch.get("total_lakh"), "posted": 0.0, "works_and_state": 0.0, "imported_machinery": 0.0}
    if inv_live:
        investment["posted"] = sum(_amt(p) for p in current if p.get("kind", "").startswith("investment:"))
        investment["works_and_state"] = sum(_amt(p) for p in current if p.get("kind") in ("gov_purchase:development", "gov_purchase:firms_agent"))
        investment["imported_machinery"] = float((live["goods"].get("machinery") or {}).get("imports", 0.0))
        government_exp -= investment["works_and_state"]
    investment_total = investment["posted"] + investment["works_and_state"] + investment["imported_machinery"]
    posted_demand = consumption_total + government_exp + investment_total + exports - imports
    output_total = None if output is None else output["total"]
    expenditure = {
        "consumption": consumption_total,
        "consumption_by_sector": consumption_by_sector,
        "government": government_exp,
        "investment": investment_total,
        "investment_detail": {k: v for k, v in investment.items() if k not in ("live", "register_lakh")},
        "investment_register": investment["register_lakh"] if investment["register_lakh"] is not None else 0.0,
        "exports": exports,
        "imports": imports,
        "posted_demand": posted_demand,
        "output": output_total,
        "not_posted": None if output_total is None else output_total - posted_demand,
    }

    # ---- stocks (rbk.sheet and ledger.balances)
    sheet = _channel(channels, "rbk.sheet") or {}
    balances = _channel(channels, "ledger.balances") or {}

    def stock(institution: str, sub: str, instrument: str):
        got = balances.get(institution) or {}
        got = got.get(sub) or {}
        return got.get(instrument)

    stocks = {
        "reserves_lakh": sheet.get("reserves_lakh"),
        "notes_lakh": sheet.get("notes_lakh"),
        "cover_months": sheet.get("cover_months"),
        "backing_pct": sheet.get("backing_pct"),
        "debt_domestic": stock("gov", "main", "gov_debt_dom"),
        "debt_external": stock("gov", "main", "gov_debt_ext"),
        "bank_deposits": stock("bank", "main", "deposits"),
        "bank_loans": stock("bank", "main", "loans"),
    }

    # ---- welfare (households.month, labour.month, demography)
    hh = _channel(channels, "households.month") or {}
    lb = _channel(channels, "labour.month") or {}
    persons, deprived = hh.get("persons"), hh.get("deprived_persons")
    rate = lb.get("unemployment_rate")
    welfare = {
        "poverty_pct": hh.get("poverty_pct"),
        "gini": hh.get("gini"),
        "deprived_pct": (100.0 * float(deprived) / float(persons)) if (persons and deprived is not None) else None,
        "unemployment_pct": (100.0 * float(rate)) if rate is not None else None,
        "population_m": indicators.get("demog_pop_m"),
    }

    # ---- unclassified and financial_other (every post is placed exactly once)
    unclassified: dict[str, float] = {}
    financial_other: dict[str, float] = {}
    for p in posts:
        kind = p.get("kind", "")
        amount = _amt(p)
        if blocks_of(kind) is None:
            unclassified[kind] = unclassified.get(kind, 0.0) + amount
        elif not is_current(p) and not touches_row(p) and not is_gov_debt(p):
            financial_other[kind] = financial_other.get(kind, 0.0) + amount

    # ---- gaps: what is still not posted (T-0095: the consumption line goes once a month posts a `consumption:` kind)
    gaps = list(GAPS)
    if consumption:
        gaps = [g for g in gaps if not g.startswith("household consumption")]
    if inv_live:                                                          # T-0113: the register posts it; what is left is stock changes, which are not modelled
        gaps = [g for g in gaps if not g.startswith("private investment")] + ["stock changes and the investment register's rounding are not modelled (the named residual)"]

    return {
        "label": label,
        "output": output,
        "income": income,
        "government": government,
        "external": external,
        "goods_balance": live["goods"],
        "expenditure": expenditure,
        "stocks": stocks,
        "welfare": welfare,
        "unclassified": unclassified,
        "financial_other": financial_other,
        "gaps": gaps,
        "sources": dict(SOURCES),
    }


# ---------------------------------------------------------------------------------------------------- one year
def _merge_sum(dst: dict, src: dict) -> None:
    """Add every number of `src` into `dst`, descending into nested dicts; None is skipped (kept as None if nothing
    numeric ever arrives for the key)."""
    for key, val in src.items():
        if isinstance(val, dict):
            if not isinstance(dst.get(key), dict):
                dst[key] = {}
            _merge_sum(dst[key], val)
        elif isinstance(val, bool):
            dst.setdefault(key, val)
        elif isinstance(val, (int, float)):
            cur = dst.get(key)
            dst[key] = (cur if isinstance(cur, (int, float)) and not isinstance(cur, bool) else 0) + val
        else:                                   # None or a string: the first month's value stays
            dst.setdefault(key, val)


def _mean_skip_none(months: list[dict], key: str):
    vals = [m.get(key) for m in months if isinstance(m, dict) and isinstance(m.get(key), (int, float))
            and not isinstance(m.get(key), bool)]
    return sum(vals) / len(vals) if vals else None


def year_accounts(months: list[dict]) -> dict:
    """One year's accounts from the list of `month_accounts` results, in order: flows summed (nested dicts included),
    stocks at the last month, welfare as the year's mean and the December value."""
    months = list(months)
    out: dict = {"label": None, "months": len(months)}
    for m in reversed(months):
        lab = m.get("label")
        if lab:
            out["label"] = str(lab).split("-")[0]
            break
    for block in ("output", "income", "government", "external", "expenditure", "unclassified", "financial_other"):
        out[block] = {}
        for m in months:
            _merge_sum(out[block], m.get(block) or {})
    last = months[-1] if months else {}
    out["stocks"] = dict(last.get("stocks") or {})
    welfare_months = [m.get("welfare") or {} for m in months]
    keys = []
    for w in welfare_months:
        for k in w:
            if k not in keys:
                keys.append(k)
    out["welfare"] = {
        "mean": {k: _mean_skip_none(welfare_months, k) for k in keys},
        "december": dict(welfare_months[-1]) if welfare_months else {},
    }
    if out["label"] and str(out["label"]).isdigit() and int(out["label"]) >= 1956:       # T-0112 G5: from 1956 the year page uses the 12-month mean
        out["welfare"]["annual"] = {
            "poverty_pct": out["welfare"]["mean"].get("poverty_pct"),
            "basis": "the 12-month mean of the monthly headcount",
            "series_break": "to 1955 the year's figure was a single December-like reading that swung between 41% and 60% within a year; from 1956 it is the mean of the twelve monthly headcounts, so the series breaks between 1955 and 1956",
        }
    out["gaps"] = list(last.get("gaps") or GAPS)
    out["sources"] = dict(last.get("sources") or SOURCES)
    return out
