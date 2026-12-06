"""The June halt card's budget under econ_rs.mode 2 (V3-340; 1963 builds A9).

Under mode 2 v3's own budget (`fy`, `gov_*`, the tax step) does not run, so the old card showed revenue 0 and spending 0. The Treasury is the Rust
engine's. This module reads it without touching the sim: a pickled copy of the halt state is stepped `months` months (the levers as they stand, no new
steer), each month's Rust outputs captured by wrapping `econ_rs_core._write` (read-only: the wrapper only copies `out`), and summed into the draft
budget of the next medium-term (ME) year, July to June, with the reserve-cover look-ahead.

Heads: revenue `rev_hh_tax`, `rev_sales_tax`, `rev_tariff`, `rev_corp_tax` (which carries the residual heads, 1963 builds A7), `rev_soe_dividends`,
`rev_excise`, and the rest of `fiscal_revenue` as "grants and other". `rev_ration` is the Food Security Corporation's sales, off the Treasury from
April 1962, and is shown as a memo. Spending is the Treasury's economic types (`public_wage_bill`, `gov_goods`, `gov_works`, `gov_transfers`,
`gov_interest`); the Plan's purchases fall inside goods and works (memo)."""
from __future__ import annotations

import pickle

import numpy as np

from . import econ_rs_core

REV_HEADS = (("rev_tariff", "Customs (tariff)"), ("rev_corp_tax", "Corporation tax and residual heads (land revenue, stamps, other indirect)"),
             ("rev_sales_tax", "Sales tax"), ("rev_hh_tax", "Household direct taxes (income and agricultural income tax)"),
             ("rev_excise", "Excise (abkari)"), ("rev_resid", "Stamps, vehicles, land revenue and other duties"), ("rev_soe_dividends", "State companies' dividends"))
SPEND_HEADS = (("public_wage_bill", "Public wage bill (all cadres)"), ("gov_goods", "Goods and services"), ("gov_works", "Works"),
               ("gov_transfers", "Transfers to households"), ("gov_interest", "Interest"))
FSC_KEYS = ("fsc_grant", "fsc_result", "fsc_interest", "fsc_borrowed", "fsc_repaid", "fsc_takeover")


def capture(sim, months: int = 12) -> list[dict]:
    """The Rust outputs of the next `months` months, from a copy of `sim`; the sim itself is untouched."""
    cp = pickle.loads(pickle.dumps(sim, protocol=4))
    cap: list[dict] = []
    orig = econ_rs_core._write

    def wrapped(s, eng, out):
        cap.append({k: (float(v) if isinstance(v, (int, float, np.floating, np.integer)) else v) for k, v in dict(out).items()
                    if isinstance(v, (int, float, np.floating, np.integer))})
        return orig(s, eng, out)
    econ_rs_core._write = wrapped
    try:
        for _ in range(int(months)):
            cp.m.pop("halts", None)
            cp.step()
    finally:
        econ_rs_core._write = orig
    return cap


def summarise(cap: list[dict], start_label: str = "") -> dict:
    """The draft budget and the cover look-ahead from the captured months."""
    def tot(k):
        return float(sum(c.get(k, 0.0) for c in cap))
    rev = {k: tot(k) for k, _ in REV_HEADS}
    revenue = tot("fiscal_revenue")
    rev["other"] = revenue - sum(rev.values())
    spend = {k: tot(k) for k, _ in SPEND_HEADS}
    expend = tot("fiscal_expenditure")
    cover = [float(c["reserve_cover_months"]) for c in cap]
    return {"start": start_label, "months": len(cap), "revenue": revenue, "revenue_heads": rev, "spending": expend, "spending_heads": spend,
            "spending_other": expend - sum(spend.values()), "deficit": expend - revenue, "plan_purchases": tot("plan_purchases"),
            "ext_aid_loan": tot("ext_aid_loan"), "ext_aid_grant": tot("ext_aid_grant"), "ext_debt_service": tot("ext_debt_service"),
            "ext_interest": tot("ext_interest"), "monetised": tot("monetised_this_month"),
            "ration_sales_offbudget": tot("rev_ration"), "fsc": {k: tot(k) for k in FSC_KEYS}, "fsc_debt_end": float(cap[-1].get("fsc_debt", 0.0)) if cap else 0.0,
            "cover_path": cover, "cover_min": min(cover) if cover else None, "cover_min_month": (int(np.argmin(cover)) + 1) if cover else None,
            "cover_end": cover[-1] if cover else None, "reserves_end": float(cap[-1]["fx_reserves"]) if cap else None,
            "gdp": tot("nominal_gdp"), "cpi_end_yoy": float(cap[-1]["cpi_yoy"]) if cap else None,
            "public_debt_end": float(cap[-1]["public_debt"]) if cap else None}


def preview(sim, months: int = 12) -> dict:
    return summarise(capture(sim, months), start_label=str(sim.state.label))


def card_lines(b: dict) -> list[str]:
    """The halt card's budget block (markdown)."""
    names = dict(REV_HEADS)
    snames = dict(SPEND_HEADS)
    n = b["months"]
    out = [f"## Draft budget, the next {n} months from the Rust Treasury (Rs lakh; levers as they stand, no new steer)",
           f"Revenue Rs {b['revenue']:,.0f}; spending Rs {b['spending']:,.0f}; deficit Rs {b['deficit']:,.0f}.", "", "| Revenue head | Rs lakh |", "|---|---|"]
    out += [f"| {names[k]} | {b['revenue_heads'][k]:,.0f} |" for k, _ in REV_HEADS] + [f"| External grants and other | {b['revenue_heads']['other']:,.0f} |", ""]
    out += ["| Spending type | Rs lakh |", "|---|---|"] + [f"| {snames[k]} | {b['spending_heads'][k]:,.0f} |" for k, _ in SPEND_HEADS]
    if abs(b["spending_other"]) > 0.5:
        out.append(f"| Other | {b['spending_other']:,.0f} |")
    f = b["fsc"]
    out += ["", f"- The Plan's purchases Rs {b['plan_purchases']:,.0f} fall inside goods and works.",
            f"- External credit drawn Rs {b['ext_aid_loan']:,.0f}; external debt service Rs {b['ext_debt_service']:,.0f} (interest Rs {b['ext_interest']:,.0f}); monetised by the Reserve Bank Rs {b['monetised']:,.0f}.",
            f"- Food Security Corporation (off budget): sales Rs {b['ration_sales_offbudget']:,.0f}; result Rs {f['fsc_result']:,.0f}; Treasury grant Rs {f['fsc_grant']:,.0f}; "
            f"debt at the end Rs {b['fsc_debt_end']:,.0f}.",
            f"- Reserve cover over the {n} months: first {b['cover_path'][0]:.2f}, lowest {b['cover_min']:.2f} (month {b['cover_min_month']}), last {b['cover_end']:.2f} months; "
            f"reserves at the end Rs {b['reserves_end']:,.0f}. Prices: CPI {100 * b['cpi_end_yoy']:+.1f}% on the year at the end; public debt Rs {b['public_debt_end']:,.0f}."]
    return out
