"""D16 phase 5 (T-0113): the investment register. Pure functions on plain dicts: no World, no random draw, no file read.

Each month every investment decision is collected into one table of rows. A row: the investor, the asset sector (one of the 13), the goods bought (construction,
machinery made in the state, imported machinery, planting), the amount (Rs lakh) and how it is financed. `post_rows` turns the rows the register itself pays into ledger
posts `investment:<investor>` (current flows: no `instrument`, no `capital` key); the Development Fund works and the state enterprises' capex are already posted by their
own engines as `gov_purchase:*` and are only counted here ("the same money, labelled investment"); imported machinery is paid by the imports engine as `import`.

A row's `finance` always sums to its amount (test). In this step every row is financed by `own_funds` (the investor's own saving or retained profit) or the `budget`;
the bank-credit and share-issue sources arrive with D16 4.2.
"""
from __future__ import annotations

PUBLIC = ("treasury", "development_fund", "state_enterprises")
PAYER = {"treasury": "gov", "development_fund": "gov", "state_enterprises": "gov", "large_firms": "firm", "light_mfg": "firm", "planting": "firm",
         "small_enterprise": "hh", "housing": "hh"}
EXISTING = ("development_fund", "state_enterprises")        # posted as gov_purchase:development / gov_purchase:firms_agent by their own engines
BUDGET_FINANCED = PUBLIC
NOT_IN_K = ("light_mfg",)      # A-IN-10: a light unit's capital is not added to K because phase 4 already counts its jobs' output (one path, no double count). A-IN-14b (validator, T-0119): planting IS added to plantations' K: the vintage engine's trees did not replace the annual model's plantation capital, which otherwise ran down 5% a year and cut plantation exports
GOODS = ("construction", "machinery_home", "machinery_import", "planting")


def _split(investor: str, amount: float, goods_cfg: dict, asset_default: str, asset_cfg: dict, seller: dict, asset_override: str | None = None, sources: dict | None = None) -> list[dict]:
    """One investor's amount split by goods into rows (zero rows left out). The asset sector: the investor's own (`asset_override`, a large firm's sector), else the
    config's, else construction_utilities; planting always adds to plantations (the vintage engine's trees, not the annual model's capital)."""
    shares = goods_cfg.get(investor) or {"construction": 1.0}
    tot = sum(shares.values()) or 1.0
    rows = []
    for g, sh in shares.items():
        amt = amount * float(sh) / tot
        if amt <= 0.0:
            continue
        asset = asset_override or asset_cfg.get(investor) or asset_default
        if g == "planting":
            asset = "plantations"
        elif g == "machinery_home" or g == "machinery_import":
            asset = asset_override or asset_cfg.get(investor) or "modern_mfg"
        src = (sources or {}).get(investor)
        if src:                                                    # D16 4.2 (A-IN-9): the finance shares of the investor, summing to one
            tot_s = sum(float(x) for x in src.values()) or 1.0
            fin = {k: amt * float(x) / tot_s for k, x in src.items() if float(x) > 0.0}
        else:
            fin = {"budget": amt} if investor in BUDGET_FINANCED else {"own_funds": amt}
        rows.append({"investor": investor, "goods": g, "asset_sector": asset, "amount_lakh": amt, "finance": fin,
                     "seller": None if g == "machinery_import" else seller.get(g, seller.get("construction", "construction_utilities")),
                     "payer": PAYER[investor], "posted_by": "existing" if investor in EXISTING else "register"})
    return rows


def month_rows(inp: dict, cfg: dict) -> list[dict]:
    """The month's register, Rs lakh. `inp`: development_lakh, state_lakh (the month's posted gov_purchase amounts), treasury_capital_lakh (the plan's capital heads / 12, gross),
    large_spend (sector -> Rs lakh a month), light_new_units, light_jobs_per_unit, planting_lakh, surplus (sector -> Rs lakh a month, after retention), credit_rel (bank credit
    index over its opening value), new_persons (net births and migration of the month). `cfg`: params/phase567.yaml phase5."""
    goods, asset, seller = cfg["goods"], cfg.get("asset_sector") or {}, cfg["seller"]
    src = (cfg.get("finance") or {}).get("sources")
    dflt = "construction_utilities"
    rows: list[dict] = []
    dev, state = float(inp.get("development_lakh", 0.0)), float(inp.get("state_lakh", 0.0))
    treasury = float(inp.get("treasury_capital_lakh", 0.0))
    if cfg.get("treasury_net_of_posted", True):
        treasury = max(treasury - dev - state, 0.0)
    treasury += float(inp.get("treasury_plan_lakh", 0.0))       # D21 F3: the Annual Plan's capital, already net of the Development Fund
    rows += _split("treasury", treasury, goods, dflt, asset, seller, sources=src)
    rows += _split("development_fund", dev, goods, dflt, asset, seller, sources=src)
    rows += _split("state_enterprises", state, goods, dflt, asset, seller, sources=src)
    for sector, amt in sorted((inp.get("large_spend") or {}).items()):
        rows += _split("large_firms", float(amt), goods, dflt, asset, seller, asset_override=sector, sources=src)
    units = float(inp.get("light_new_units", 0.0))
    if units > 0:
        rows += _split("light_mfg", units * float(inp.get("light_jobs_per_unit", 30.0)) * float(cfg["light_capital_rs_per_job"]) / 1.0e5, goods, dflt, asset, seller, sources=src)
    rows += _split("planting", float(inp.get("planting_lakh", 0.0)), goods, dflt, asset, seller, sources=src)
    credit = (float(inp.get("credit_rel", 1.0))) ** float(cfg["credit_elasticity"])
    credit *= float(inp.get("lend_rel", 1.0)) ** float(cfg.get("rate_elasticity", 0.0))          # A-IN-4c: the dearer credit is, the less of the surplus is reinvested
    scale = float(cfg.get("residual_scale", 1.0))                  # A-IN-4/5: the one calibration that fixes the two residual rows' level (tools/calibrate_investment.py)
    for sec, r in sorted(cfg["reinvest_share"].items()):          # A-IN-14 (validator F1): each surplus sector's reinvestment adds to that sector's own capital
        amt = max(float(inp.get("surplus", {}).get(sec, 0.0)), 0.0) * float(r) * credit * scale
        rows += _split("small_enterprise", amt, goods, dflt, asset, seller, asset_override=sec, sources=src)
    h = cfg["housing"]
    dwellings = max(float(inp.get("new_persons", 0.0)), 0.0) / float(h["persons_per_dwelling"])
    new_build = dwellings * float(h["cost_rs"]) / 1.0e5
    rows += _split("housing", new_build * (1.0 + float(h["repair_share"])) * scale, goods, dflt, asset, seller, sources=src)
    return apply_window(rows, float(inp.get("window_cut", 0.0)))


def post_rows(rows: list[dict]) -> list[dict]:
    """The ledger posts of the rows the register pays itself (current flows from the investor to the selling sector's firms). Existing posts and imported machinery post nothing here."""
    agg: dict[tuple, float] = {}
    for r in rows:
        if r["posted_by"] != "register" or r["goods"] == "machinery_import":
            continue
        key = (r["investor"], r["payer"], r["seller"], r["asset_sector"], r["goods"])
        agg[key] = agg.get(key, 0.0) + float(r["amount_lakh"])
    return [{"kind": f"investment:{inv}", "frm": payer, "to": "firm", "sector": seller, "goods": goods, "asset_sector": asset, "amount_lakh": round(a, 6)}
            for (inv, payer, seller, asset, goods), a in sorted(agg.items()) if a > 0.0]


def summarise(rows: list[dict]) -> dict:
    """Totals of a month's (or a year's) rows: by investor, goods, asset sector and class (public/private); the finance totals; what the register posts itself."""
    out = {"total_lakh": 0.0, "by_investor": {}, "by_goods": {}, "by_asset_sector": {}, "by_class": {"public": 0.0, "private": 0.0}, "finance": {}, "posted_new_lakh": 0.0,
           "k_total_lakh": 0.0, "k_by_asset_sector": {}}
    for r in rows:
        a = float(r["amount_lakh"])
        out["total_lakh"] += a
        for k, key in (("by_investor", r["investor"]), ("by_goods", r["goods"]), ("by_asset_sector", r["asset_sector"])):
            out[k][key] = out[k].get(key, 0.0) + a
        out["by_class"]["public" if r["investor"] in PUBLIC else "private"] += a
        if r["investor"] not in NOT_IN_K:                                  # D16 4.3: what adds to the annual model's capital K
            out["k_total_lakh"] += a
            out["k_by_asset_sector"][r["asset_sector"]] = out["k_by_asset_sector"].get(r["asset_sector"], 0.0) + a
        for f, v in r["finance"].items():
            out["finance"][f] = out["finance"].get(f, 0.0) + float(v)
        if r["posted_by"] == "register" and r["goods"] != "machinery_import":
            out["posted_new_lakh"] += a
    return out


def merge_months(months: list[dict]) -> dict:
    """The year's register from the months' `summarise` dicts: every number summed, nested dicts too."""
    year: dict = {}

    def add(dst, src):
        for k, v in src.items():
            if isinstance(v, dict):
                add(dst.setdefault(k, {}), v)
            elif isinstance(v, (int, float)) and not isinstance(v, bool):
                dst[k] = dst.get(k, 0.0) + v
    for m in months:
        add(year, {k: v for k, v in m.items() if k not in ("label", "live", "rows")})
    year["months"] = len(months)
    return year


def window_cut(cfg: dict | None, cover_months: float | None) -> float:
    """D16 4.5 (A-IN-12): the share by which the capital-goods import window lowers the machinery rows' cost; 0 when the mode is none or the cover is under the threshold."""
    if not cfg or cfg.get("mode", "none") != "capital_goods_window" or cover_months is None:
        return 0.0
    return float(cfg.get("cost_cut", 0.0)) if float(cover_months) >= float(cfg.get("above_months", 15.0)) else 0.0


def apply_window(rows: list[dict], cut: float) -> list[dict]:
    """The machinery rows (home-made and imported) cost `cut` less: amount and finance scale together."""
    if cut <= 0.0:
        return rows
    for r in rows:
        if r["goods"] in ("machinery_home", "machinery_import"):
            f = 1.0 - cut
            r["amount_lakh"] *= f
            r["finance"] = {k: v * f for k, v in r["finance"].items()}
    return rows


def share_posts(rows: list[dict]) -> list[dict]:
    """The share issues of the month (D16 4.2): the `share_issue` part of every row's finance, bought by households (hh to firm, instrument equity; the legs are the deposits moving)."""
    amt = sum(float(r["finance"].get("share_issue", 0.0)) for r in rows)
    return [{"kind": "share_issue", "frm": "hh", "to": "firm", "amount_lakh": round(amt, 6), "instrument": "equity", "direction": "increase"}] if amt > 1e-9 else []


def bank_financed(rows: list[dict]) -> float:
    """Rs lakh of the month's register financed by bank credit (it builds the term loans the banks are asked for)."""
    return sum(float(r["finance"].get("bank_credit", 0.0)) for r in rows)


def share_posts(rows: list[dict]) -> list[dict]:
    """The share issues of the month (D16 4.2): the `share_issue` part of every row's finance, bought by households (hh to firm, instrument equity; the legs are the deposits moving)."""
    amt = sum(float(r["finance"].get("share_issue", 0.0)) for r in rows)
    return [{"kind": "share_issue", "frm": "hh", "to": "firm", "amount_lakh": round(amt, 6), "instrument": "equity", "direction": "increase"}] if amt > 1e-9 else []


def bank_financed(rows: list[dict]) -> float:
    """Rs lakh of the month's register financed by bank credit (it builds the term loans the banks are asked for)."""
    return sum(float(r["finance"].get("bank_credit", 0.0)) for r in rows)


def close_inputs(months: list[dict], sectors: list[str]) -> dict | None:
    """D16 4.3: the annual model's inputs from the register's months (a year, or the 12 months to November): `weights` (the 13 sectors' shares of what adds to K), `k_share` (that over
    the whole register), `total_crore` (the whole register scaled to a year, Rs crore). None if there is no month or nothing adds to K."""
    if not months:
        return None
    n = len(months)
    tot = sum(float(m["total_lakh"]) for m in months)
    k = sum(float(m.get("k_total_lakh", 0.0)) for m in months)
    if tot <= 0.0 or k <= 0.0:
        return None
    by: dict[str, float] = {}
    for m in months:
        for s, a in (m.get("k_by_asset_sector") or {}).items():
            by[s] = by.get(s, 0.0) + float(a)
    return {"weights": [by.get(s, 0.0) / k for s in sectors], "k_share": k / tot, "total_crore": tot * 12.0 / n / 100.0, "months": n}
