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
GOODS = ("construction", "machinery_home", "machinery_import", "planting")


def _split(investor: str, amount: float, goods_cfg: dict, asset_default: str, asset_cfg: dict, seller: dict, asset_override: str | None = None) -> list[dict]:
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
    dflt = "construction_utilities"
    rows: list[dict] = []
    dev, state = float(inp.get("development_lakh", 0.0)), float(inp.get("state_lakh", 0.0))
    treasury = float(inp.get("treasury_capital_lakh", 0.0))
    if cfg.get("treasury_net_of_posted", True):
        treasury = max(treasury - dev - state, 0.0)
    rows += _split("treasury", treasury, goods, dflt, asset, seller)
    rows += _split("development_fund", dev, goods, dflt, asset, seller)
    rows += _split("state_enterprises", state, goods, dflt, asset, seller)
    for sector, amt in sorted((inp.get("large_spend") or {}).items()):
        rows += _split("large_firms", float(amt), goods, dflt, asset, seller, asset_override=sector)
    units = float(inp.get("light_new_units", 0.0))
    if units > 0:
        rows += _split("light_mfg", units * float(inp.get("light_jobs_per_unit", 30.0)) * float(cfg["light_capital_rs_per_job"]) / 1.0e5, goods, dflt, asset, seller)
    rows += _split("planting", float(inp.get("planting_lakh", 0.0)), goods, dflt, asset, seller)
    credit = (float(inp.get("credit_rel", 1.0))) ** float(cfg["credit_elasticity"])
    small = sum(max(float(inp.get("surplus", {}).get(s, 0.0)), 0.0) * float(r) for s, r in cfg["reinvest_share"].items()) * credit
    scale = float(cfg.get("residual_scale", 1.0))                  # A-IN-4/5: the one calibration that fixes the two residual rows' level (tools/calibrate_investment.py)
    rows += _split("small_enterprise", small * scale, goods, dflt, asset, seller)
    h = cfg["housing"]
    dwellings = max(float(inp.get("new_persons", 0.0)), 0.0) / float(h["persons_per_dwelling"])
    new_build = dwellings * float(h["cost_rs"]) / 1.0e5
    rows += _split("housing", new_build * (1.0 + float(h["repair_share"])) * scale, goods, dflt, asset, seller)
    return rows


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
    out = {"total_lakh": 0.0, "by_investor": {}, "by_goods": {}, "by_asset_sector": {}, "by_class": {"public": 0.0, "private": 0.0}, "finance": {}, "posted_new_lakh": 0.0}
    for r in rows:
        a = float(r["amount_lakh"])
        out["total_lakh"] += a
        for k, key in (("by_investor", r["investor"]), ("by_goods", r["goods"]), ("by_asset_sector", r["asset_sector"])):
            out[k][key] = out[k].get(key, 0.0) + a
        out["by_class"]["public" if r["investor"] in PUBLIC else "private"] += a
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
