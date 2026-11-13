"""D17 W1: the world delta vector, alternate minus twin (design D17 section 4.2). Pure functions; the engine collects the inputs.

`alt` and `twin` are {quantity: value} in the engines' units; `exports_lakh` is a {good: value} dict. A quantity missing on either side is a
named gap, not a zero. With the twin fed in as the alternate Kerala every delta is zero (check V1).
"""
from __future__ import annotations

# Channels of D17 section 4.2 and what W1 can fill. A gap is named, never silently zero.
CHANNEL_GAPS = {
    "goods.imports": "no twin series of Kerala's imports by good before 2018 (the research holds two interstate points)",
    "goods.exports.<other goods>": "twin exports exist only for tea, coffee and fish (A-WD-X1); coir, rubber, pepper, cashew, cardamom, spices, timber, minerals have no Kerala-specific yearly series",
    "goods.exports.by_partner": "no twin export destinations except coir (two shares) and marine fish (shares to 2018)",
    "people.emigrants_flow": "the Kerala engines publish no emigrant count; the twin holds the stock (emigrants_stock) from 1973",
    "people.destinations": "twin destination shares exist for 1998-2018 only and the Kerala engines publish none",
    "money.reserves_abroad": "the twin had none",
    "money.borrowing_aid": "the twin's central transfers are not borrowing or aid; the Kingdom's own are not yet read",
    "state": "memberships, votes, treaties, ports and bases: the twin had none, so the Kingdom's values are the whole delta (not computed in W1)",
}
SCALARS = ("population", "gsdp_lakh", "remittances_lakh", "emigrants_stock")


def compute_delta(alt: dict, twin: dict, alt_at_1956_prices: bool = False) -> dict:
    """Alternate minus twin for each quantity both sides hold (`real_1956`: the flows again with the twin deflated to 1956 prices, for an alternate read at 1956 prices); returns the channels and the list of quantities missing on a side."""
    missing: list[str] = []
    d: dict = {}
    for q in SCALARS:
        if q in alt and alt[q] is not None and q in twin:
            d[q] = float(alt[q]) - float(twin[q])
        else:
            missing.append(q)
    ex: dict = {}
    for good in sorted(set((alt.get("exports_lakh") or {})) | set((twin.get("exports_lakh") or {}))):
        a = (alt.get("exports_lakh") or {}).get(good)
        t = (twin.get("exports_lakh") or {}).get(good)
        if a is None or t is None:
            missing.append(f"exports_lakh.{good}")
        else:
            ex[good] = float(a) - float(t)
    real: dict = {}
    if alt_at_1956_prices and twin.get("deflator_1956"):
        z = float(twin["deflator_1956"])
        for q in ("gsdp_lakh", "remittances_lakh"):
            if alt.get(q) is not None and q in twin:
                real[q] = float(alt[q]) - float(twin[q]) / z
        for good, tv in (twin.get("exports_lakh") or {}).items():
            av = (alt.get("exports_lakh") or {}).get(good)
            if av is not None:
                real[f"exports_lakh.{good}"] = float(av) - float(tv) / z
    channels = {
        "goods": {"exports_lakh": ex, "exports_total_lakh": sum(ex.values()) if ex else None},
        "people": {"population": d.get("population"), "emigrants_stock": d.get("emigrants_stock")},
        "money": {"remittances_lakh": d.get("remittances_lakh"), "gsdp_lakh": d.get("gsdp_lakh")},
    }
    return {"channels": channels, "missing": missing, "real_1956": real}


def persons_channel(in_office: list[dict], absent_in_alt) -> dict:
    """P-2: real Kerala-born people in an office outside Kerala who are absent from it in the alternate history. `absent_in_alt(person)` says so;
    W1 passes a rule that treats every listed person as absent (the default of P-2: they are the Kingdom's nationals); an event fate may change it."""
    absent = [p for p in in_office if absent_in_alt(p)]
    return {"absent": absent, "count": len(absent), "in_office": len(in_office)}
