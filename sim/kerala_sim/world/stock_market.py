"""D22 G6: the stock market (D22 13). Pure: dicts and floats in, dicts out; the finance engine passes the register, the G2 accounts, the
exchanges kit's listing count, the bond yield and a private rng.

Shares: each named listed company in the register (G1 `listed` flag) and one remainder basket for the kit's other listings (A-FS-M2).
  price  = fundamental x exp(x), x the market mood common to all shares;
  fundamental (A-FS-M1) = next year's dividend / (bond yield + equity premium - dividend growth), floored at min_spread;
  mood (A-FS-M3): Brock-Hommes switching between fundamentalists and trend-followers, plus an exogenous crash channel (A-FS-M4);
  index: value-weighted, chain-linked month to month over the shares present in both months, so issues and new listings do not move it;
  issues (A-FS-M5): the year's `issued` equity becomes new shares at the issue price (Controller's discount under capital issues control);
  float, holders, turnover (A-FS-M6) and scandal or corner hazards (A-FS-M7).
Units: Rs lakh. Share counts are in "units" whose opening price is 1 (so the opening value is the opening market value).
"""
from __future__ import annotations

import math
from pathlib import Path

import yaml

from .. import paths
from kerala_sim import yamlcache

PARAMS_PATH = paths.SIM / "params" / "finance" / "market.yaml"
BASKET = "basket:other-listings"


def load_params(path: Path = PARAMS_PATH) -> dict:
    return yamlcache.load(Path(path))


def fundamental(dividend: float, bond_yield: float, premium: float, growth: float, min_spread: float) -> float:
    """Gordon / Campbell-Shiller value of next year's dividend (A-FS-M1)."""
    k = max(bond_yield + premium - growth, min_spread)
    return dividend * (1.0 + growth) / k


def expected_dividend(acc: dict, payout: float, par: dict) -> float:
    """The dividend the fundamental capitalises (A-FS-M1): the company's Lintner target, payout x profit after tax, not the smoothed
    dividend it pays this year (G2's dividends start at zero in 1959 and climb toward the target; that climb is not news). Before the
    first year's profit: own equity x the basket's return on equity x payout."""
    E = float(acc.get("profit") or 0.0)
    if E == 0.0:                                               # the opening balance sheet: no year's profit yet
        E = float(acc.get("own_equity") or 0.0) * float(par["basket"]["roe"])
    return max(0.0, payout * E)


def basket_dividend(listings: int, par: dict) -> float:
    b = par["basket"]
    return max(listings, 0) * float(b["book_per_listing"]) * float(b["roe"]) * float(b["payout"])


def mood_step(m: dict, par: dict, eps: float, crash_u: float, crash_size_u: float, lev: dict | None = None) -> dict:
    """One month of Brock-Hommes switching (A-FS-M3) and the exogenous crash (A-FS-M4). m: {x, x_prev, f_f, f_c, U_f, U_c}. Returns the
    new mood with the trend-following share n_c and whether a crash fell."""
    p, c = dict(par["mood"]), par["crash"]
    if lev:
        p.update({k: v for k, v in lev.items() if k in p})
    x, xp = m["x"], m["x_prev"]
    # fitness: last month's forecasts (made at t-1 for t) against the realised x
    U_f = p["eta"] * m["U_f"] - (x - m["f_f"]) ** 2
    U_c = p["eta"] * m["U_c"] - (x - m["f_c"]) ** 2
    z = max(-50.0, min(50.0, p["beta"] * (U_c - U_f)))
    n_c = 1.0 / (1.0 + math.exp(-z))
    f_f = p["v"] * x
    f_c = x + p["gamma"] * (x - xp)
    x_new = (1.0 - n_c) * f_f + n_c * f_c + p["sigma"] * eps
    haz = min(float(c["cap"]), float(c["base"]) + float(c["slope"]) * max(0.0, x))
    crashed = crash_u < haz
    fall = 0.0
    if crashed:
        lo, hi = c["fall"]
        fall = lo + (hi - lo) * crash_size_u
        x_new += math.log(1.0 - fall)
    cap = float(p["x_cap"])
    x_new = max(-cap, min(cap, x_new))
    return {"x": x_new, "x_prev": x, "f_f": f_f, "f_c": f_c, "U_f": U_f, "U_c": U_c, "n_c": n_c, "hazard": haz,
            "crash": crashed, "fall": fall}


def new_mood() -> dict:
    return {"x": 0.0, "x_prev": 0.0, "f_f": 0.0, "f_c": 0.0, "U_f": 0.0, "U_c": 0.0, "n_c": 0.5, "hazard": 0.0, "crash": False, "fall": 0.0}


def open_book(reg, accounts: dict, kit_listings: int, kit_index: float, bond_yield: float, lev: dict, par: dict,
              payouts: dict | None = None) -> dict:
    """The opening book (1959-01): every named listed company and the basket, each with its fundamental; units so each share's opening
    price is its fundamental x exp(x0) with x0 = 0 (the kit's index level carried over as the base)."""
    shares = {}
    named = [e for e, v in reg.entities.items() if v.get("listed")]
    for e in named:
        acc = dict(accounts.get(e) or {"own_equity": reg.entities[e].get("capital", 0.0)})
        d = expected_dividend(acc, (payouts or {}).get(e, float(par["basket"]["payout"])), par)
        shares[e] = {"name": reg.entities[e].get("name", e), "sector": reg.entities[e].get("sector"), "dividend": d, "units": None}
    n_basket = max(0, int(kit_listings) - len(named))
    shares[BASKET] = {"name": "Other listed companies", "sector": "mixed", "dividend": basket_dividend(n_basket, par), "units": None,
                      "listings": n_basket}
    for s in shares.values():
        s["fund"] = fundamental(s["dividend"], bond_yield, lev["premium"], lev["growth"], float(par["fundamental"]["min_spread"]))
        s["units"] = max(s["fund"], 1e-9)                      # price 1 a unit at the opening
        s["price"] = 1.0
    return {"shares": shares, "mood": new_mood(), "index": float(kit_index), "hist": [float(kit_index)], "named": named,
            "issues": [], "events": [], "turnover_12m": []}


def value(book: dict) -> float:
    return sum(s["units"] * s["price"] for s in book["shares"].values())


def reprice(book: dict, bond_yield: float, lev: dict, par: dict) -> None:
    """Each share's price per unit = its fundamental now / its units x exp(x). Issues and new basket listings scale units and dividend
    together, so they leave the price per unit unchanged."""
    x = book["mood"]["x"]
    for s in book["shares"].values():
        f = fundamental(s["dividend"], bond_yield, lev["premium"], lev["growth"], float(par["fundamental"]["min_spread"]))
        s["fund"] = f
        s["price"] = f / max(s["units"], 1e-12) * math.exp(x)


def month_step(book: dict, bond_yield: float, lev: dict, par: dict, eps: float, crash_u: float, crash_size_u: float) -> dict:
    """One month: mood, prices and the chain-linked index. Returns the month's record."""
    before = {k: s["units"] * s["price"] for k, s in book["shares"].items()}
    gm = (1.0 + lev["growth"]) ** (1.0 / 12.0)
    for s in book["shares"].values():                          # expected dividends grow at g between Decembers
        s["dividend"] *= gm
    book["mood"] = mood_step(book["mood"], par, eps, crash_u, crash_size_u, lev.get("mood"))
    reprice(book, bond_yield, lev, par)
    after = {k: s["units"] * s["price"] for k, s in book["shares"].items()}
    common = [k for k in before if k in after and before[k] > 0]
    ratio = sum(after[k] for k in common) / max(sum(before[k] for k in common), 1e-12)
    book["index"] *= ratio
    book["hist"] = (book["hist"] + [book["index"]])[-36:]
    return {"index": book["index"], "ratio": ratio, "value": value(book), "n_c": book["mood"]["n_c"], "x": book["mood"]["x"],
            "crash": book["mood"]["crash"], "fall": book["mood"]["fall"], "hazard": book["mood"]["hazard"]}


def set_dividends(book: dict, accounts: dict, kit_listings: int, par: dict, payouts: dict | None = None) -> None:
    """December: the year's accounts give each named company's expected dividend (Lintner target); the basket follows the kit's listing
    count. A company that issued shares this year keeps its units' claim: the new figure replaces the old for all units."""
    lam = float(par["fundamental"]["learn"])
    for e in book["named"]:
        if e in book["shares"] and e in accounts:
            sh = book["shares"][e]
            target = expected_dividend(accounts[e], (payouts or {}).get(e, float(par["basket"]["payout"])), par)
            sh["dividend"] += lam * (target - sh["dividend"])      # adaptive: half the year's surprise is believed
    b = book["shares"][BASKET]
    n = max(0, int(kit_listings) - len(book["named"]))
    if n != b["listings"]:                                    # new basket listings enter at the current price per unit
        old_div = b["dividend"]
        new_div = basket_dividend(n, par)
        if old_div > 0:
            b["units"] *= new_div / old_div
        b["dividend"], b["listings"] = new_div, n


def issue(book: dict, eid: str, amount: float, controlled: bool, lev: dict, par: dict) -> dict | None:
    """A share issue (A-FS-M5): `amount` Rs lakh raised at the issue price; new units = amount / issue price; the fundamental's dividend
    rises in proportion (the new capital earns like the old), so the market price per unit is unchanged and the index does not move."""
    s = book["shares"].get(eid)
    if s is None or amount <= 0:
        return None
    disc = lev["controller_discount"] if controlled else float(par["issues"]["free_discount"])
    price = s["price"] * (1.0 - disc)
    new_units = amount / max(price, 1e-12)
    old_units = s["units"]
    s["units"] += new_units
    s["dividend"] *= s["units"] / old_units
    over = (1.0 / (1.0 - disc)) * (1.0 + book["mood"]["n_c"])
    rec = {"entity": eid, "name": s["name"], "raised": amount, "issue_price": price, "market_price": s["price"], "discount": disc,
           "oversubscription": over, "controlled": controlled}
    book["issues"].append(rec)
    return rec


def float_shares(reg_integrated: dict, par: dict, basket_float: float) -> dict:
    """The Cochin float of each share: the integrated stake of the dispersed Kerala public (A-FS-M6)."""
    out = {}
    for e, U in reg_integrated.items():
        out[e] = sum(v for o, v in U.items() if o in par["cochin_float"])
    out[BASKET] = basket_float
    return out


def holders(book: dict, reg_integrated: dict, par: dict, basket_float: float) -> dict:
    """Market value held by owner kind (A-FS-M6)."""
    kinds = par["owner_kinds"]
    out: dict[str, float] = {}
    for k, s in book["shares"].items():
        v = s["units"] * s["price"]
        if k == BASKET:
            out["kerala_public"] = out.get("kerala_public", 0.0) + v * basket_float
            out["groups"] = out.get("groups", 0.0) + v * (1.0 - basket_float)
            continue
        U = reg_integrated.get(k, {})
        tot = sum(U.values()) or 1.0
        for o, w in U.items():
            kind = kinds.get(o, kinds.get(o.split(":")[0], "other"))
            out[kind] = out.get(kind, 0.0) + v * w / tot
    return out


def turnover(book: dict, floats: dict, base: float, k: float) -> float:
    """Turnover in the month, Rs lakh: base x float value x (1 + k n_c) / 12."""
    fv = sum(s["units"] * s["price"] * floats.get(e, 0.0) for e, s in book["shares"].items())
    return base * fv * (1.0 + k * book["mood"]["n_c"]) / 12.0


def drawdown_12m(hist: list[float]) -> float:
    """The largest fall from a peak within the last 13 index values (a 12-month window), as a positive share."""
    h = hist[-13:]
    worst, peak = 0.0, h[0] if h else 0.0
    for v in h:
        peak = max(peak, v)
        worst = max(worst, 1.0 - v / peak if peak > 0 else 0.0)
    return worst
