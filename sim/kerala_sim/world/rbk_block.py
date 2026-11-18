"""D22 G5: the Reserve Bank of Kerala's domestic block (10.3), supervision (10.4), its income statement (10.5), the government paper market
(11.2), repression revenue (11.3) and named external lenders (11.4). Pure: the finance engine passes the World's figures. Shadow: the
block's instrument settings are its own (`finance.rbk`); the RBK engine's bank rate and the money kit's rates are untouched until a live
switch (D22 17).

Domestic block, each quarter (March, June, September, December): the menu is the moves whose era gate is open and whose result stays in the
legal range (params/finance/rbk.yaml). Two rules (lever finance.rbk.rule): 0 = the ladder (A-FS-R3), 1 = the loss rule: for each move,
the staff model E (A-FS-R1) predicts each target a year on, and the move with the least
    L = sum_k w_k (gap_k / scale_k)^2 + lambda * units^2
wins; ties go to the earlier move (hold first). Deterministic: no draw. A move outside the usual (reserve ratio +3 points or more in a
year, a selective control) is flagged a fork for the run review.
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import yaml

from .. import paths
from . import finance_era
from kerala_sim import yamlcache

PARAMS_PATH = paths.SIM / "params" / "finance" / "rbk.yaml"
POINT = ("bank_rate", "reserve_ratio", "liquidity_ratio")   # instruments measured in rate points (0.01)
TARGETS = ("inflation", "cover", "credit_gap", "stress", "financing", "speculation")


def load_params(path: Path = PARAMS_PATH) -> dict:
    return yamlcache.load(Path(path))


def units(move: dict) -> float:
    """Size of a move in instrument units: rate points for ratios and rates, steps for the rest."""
    if move["instrument"] == "none":
        return 0.0
    return move["step"] / 0.01 if move["instrument"] in POINT else float(move["step"])


def menu(par: dict, inst: dict, label: str, ctx: dict | None = None) -> list[dict]:
    out = []
    for m in par["menu"]:
        g = m.get("gate")
        if g and not finance_era.gate_open(g, label, ctx):
            continue
        if "range" in m:
            new = inst.get(m["instrument"], 0.0) + m["step"]
            lo, hi = m["range"]
            if new < lo - 1e-12 or new > hi + 1e-12:
                continue
        out.append(m)
    return out


def predict(gaps: dict, move: dict, staff: dict) -> dict:
    """The targets a year on if `move` is made (gaps today + E x units). Inflation, credit, stress, financing, speculation move in points."""
    if move["instrument"] == "none":
        return dict(gaps)
    e, u = staff[move["instrument"]], units(move)
    out = dict(gaps)
    for k in TARGETS:
        d = e.get(k, 0.0) * u
        out[k] = gaps[k] + (d if k == "cover" else d * 0.01)
    return out


def loss(pred: dict, move: dict, par: dict, w: dict) -> float:
    sc = par["scales"]
    terms = {"inflation": pred["inflation"], "cover": min(0.0, pred["cover"]), "credit_gap": pred["credit_gap"],
             "stress": max(0.0, pred["stress"]), "financing": max(0.0, pred["financing"]), "speculation": max(0.0, pred["speculation"])}
    return sum(w[k] * (terms[k] / sc[k]) ** 2 for k in TARGETS) + w["move"] * units(move) ** 2


def weights(par: dict, money_financing_lakh: float, stance: float = 1.0) -> dict:
    """The mandate (A-FS-R2) with fiscal dominance: w_f rises when money financing exceeds the canon cap; `stance` scales w_inflation
    (the Governor, D14 A-NE5 hook)."""
    w = dict(par["weights"])
    fd = par["fiscal_dominance"]
    if money_financing_lakh > float(fd["deficit_cap_lakh"]):
        w["financing"] *= float(fd["w_f_mult"])
    w["inflation"] *= stance
    return w


def gaps_from(x: dict, target_inflation: float, cover_target: float) -> dict:
    """Targets as gaps: inflation over target, cover over its target (months), credit growth over nominal output growth, stress index,
    financing shortfall share, speculation index."""
    return {"inflation": x["inflation"] - target_inflation, "cover": x["cover"] - cover_target, "credit_gap": x["credit_gap"],
            "stress": x["stress"], "financing": x["financing"], "speculation": x.get("speculation", 0.0)}


def choose_loss(gaps: dict, options: list[dict], par: dict, w: dict) -> tuple[dict, list[dict]]:
    scored = [(loss(predict(gaps, m, par["staff"]), m, par, w), i, m) for i, m in enumerate(options)]
    best = min(scored, key=lambda t: (round(t[0], 12), t[1]))
    return best[2], [{"move": m["id"], "loss": round(L, 6)} for L, _, m in scored]


def choose_ladder(x: dict, gaps: dict, options: list[dict], par: dict) -> dict:
    avail = {m["id"]: m for m in options}
    vals = dict(gaps, inflation_gap=gaps["inflation"], cover=x["cover"])
    ops = {"<": lambda a, b: a < b, ">": lambda a, b: a > b}
    for r in par["ladder"]:
        if all(ops[op](vals[v], c) for v, op, c in r["when"]) and r["move"] in avail:
            return avail[r["move"]]
    return avail["hold"]


def apply(inst: dict, move: dict) -> dict:
    out = dict(inst)
    if move["instrument"] not in ("none", "suasion"):
        out[move["instrument"]] = round(out.get(move["instrument"], 0.0) + move["step"], 6)
    return out


def is_fork(move: dict, year_moves: list[dict]) -> bool:
    if move["instrument"] == "selective" and move["step"] > 0:
        return True
    crr = sum(m["step"] for m in year_moves + [move] if m["instrument"] == "reserve_ratio")
    return crr >= 0.03 - 1e-12


def fit_staff(impulses: dict[str, list[tuple[float, dict]]]) -> dict:
    """Refit E from impulse runs (D22 10.3): for each instrument, pairs (units moved, response of each target a year on relative to the
    unmoved run) over seeds; E = the least-squares slope through the origin. Used once the block is live; tested on a synthetic system."""
    out = {}
    for instr, pairs in impulses.items():
        u = np.array([p[0] for p in pairs], dtype=float)
        out[instr] = {}
        for k in TARGETS:
            y = np.array([p[1].get(k, 0.0) for p in pairs], dtype=float)
            out[instr][k] = float(u @ y / (u @ u)) if (u @ u) > 0 else 0.0
    return out


# ------------------------------------------------------------------------------------------------------------- supervision (10.4)
def supervise(book: dict, lev: dict, rng, year: int) -> list[dict]:
    """Each December: each tier-A bank is inspected with probability 1/inspect_years; an inspection finds connected lending above the
    line with probability detect_p and orders it cut to the line over two years; a bank under min capital gets prompt action."""
    ev = []
    for bid, x in sorted(book["banks"].items()):
        if not x["alive"] or bid == "bank:small":
            continue
        order = x.get("order")
        if order:                                              # an order in force: theta moves half way to the line each year
            x["theta"] = max(order["line"], x["theta"] - (x["theta"] - order["line"]) / 2.0)
            if x["theta"] - order["line"] < 1e-3:
                x.pop("order")
        if rng.random() < 1.0 / lev["inspect_years"]:
            found = x["theta"] > lev["conn_line"] and rng.random() < lev["detect_p"]
            ev.append({"label": f"{year}-12", "kind": "inspection", "bank": bid, "found_connected": bool(found)})
            if found:
                x["order"] = {"line": lev["conn_line"], "from": year}
                ev.append({"label": f"{year}-12", "kind": "order_connected_lending", "bank": bid, "theta": x["theta"], "line": lev["conn_line"],
                           "owner": x["owner"]})
        if x["loans"] > 0 and x["capital"] / x["loans"] < lev["min_capital"]:
            x["prompt_action"] = True
            ev.append({"label": f"{year}-12", "kind": "prompt_action", "bank": bid, "capital_ratio": x["capital"] / x["loans"],
                       "measures": ["dividend ban", "growth cap"]})
        else:
            x["prompt_action"] = False
    return ev


# ------------------------------------------------------------------------------------------------------------- paper market (11.2)
def paper_market(f: dict, lev: dict, inst: dict, label: str) -> dict:
    """market capacity = captive + voluntary + RBK purchases; devolvement = what the market loan does not raise at its coupon.
    f: ask (the budget's market borrowing), coupon, yield, bank_deposits, d_bank_deposits, bank_paper, d_coop_deposits, output."""
    lr = inst.get("liquidity_ratio", 0.0)
    captive = {"banks": max(0.0, lr * f["bank_deposits"] - f["bank_paper"]),
               "coops": lev["coop_stat"] * max(0.0, f["d_coop_deposits"]),
               "insurance_pf": lev["ins_pf_flow"] if (finance_era.gate_open("state_insurer", label)
                                                      or finance_era.gate_open("provident_fund", label)) else 0.0,
               "small_savings": lev["small_savings"] * f["output"] if finance_era.gate_open("small_savings", label) else 0.0}
    pull = max(0.0, 1.0 + lev["yield_elasticity"] * (f["coupon"] - f["yield"]) / 0.01)
    voluntary = {"banks": lev["v_bank"] * max(0.0, f["d_bank_deposits"]) * pull, "households": lev["v_hh"] * f["output"] * pull}
    cap = sum(captive.values()) + sum(voluntary.values()) + lev["omo"]
    return {"ask": f["ask"], "coupon": f["coupon"], "yield": f["yield"], "captive": captive, "voluntary": voluntary,
            "omo": lev["omo"], "capacity": cap, "raised": min(f["ask"], cap), "devolvement": max(0.0, f["ask"] - cap),
            "shortfall_share": (max(0.0, f["ask"] - cap) / f["deficit"]) if f.get("deficit") else 0.0}


def repression(f: dict) -> dict:
    """Giovannini and de Melo (11.3): (market yield - coupon) x paper held outside the RBK, the yield on unremunerated reserves at the RBK,
    and the inflation tax on currency. Shares of revenue and output."""
    paper = max(0.0, f["yield"] - f["coupon"]) * f["paper_outside_rbk"]
    reserves = f["yield"] * f["bank_reserves"]
    infl = max(0.0, f["inflation"]) * f["currency"]
    tot = paper + reserves + infl
    return {"paper": paper, "reserve_requirement": reserves, "inflation_tax": infl, "total": tot,
            "share_revenue": tot / f["revenue"] if f["revenue"] else None, "share_output": tot / f["output"] if f["output"] else None}


def rbk_income(f: dict, lev: dict) -> dict:
    """The RBK's income statement (10.5): coupon on its government paper, the foreign yield on reserves, the penalty rate on last-resort
    loans, less costs; the surplus goes to the treasury."""
    inc = {"securities": f["coupon"] * f["rbk_paper"], "reserves": lev["foreign_yield"] * f["rbk_reserves"],
           "lolr": lev["lolr_penalty"] * f["lolr"]}
    cost = lev["cost_share"] * (f["rbk_paper"] + f["rbk_reserves"])
    return {"income": inc, "costs": cost, "surplus_to_treasury": sum(inc.values()) - cost}


# ------------------------------------------------------------------------------------------------------------- external lenders (11.4)
def lender_shares(par: dict, relations: dict, label: str) -> dict:
    y, m = (int(t) for t in label.split("-"))
    raw = {}
    for L in par["lenders"]:
        fy, fm = (int(t) for t in L["from"].split("-"))
        if (y, m) < (fy, fm):
            continue
        rel = float(relations.get(L["country"], 0.0)) if L.get("country") else 0.0
        raw[L["id"]] = float(L["base"]) * max(0.0, 0.5 + rel)
    t = sum(raw.values())
    return {k: v / t for k, v in raw.items()} if t > 0 else {}


def external_year(tranches: list[dict], par: dict, draw: float, relations: dict, year: int) -> dict:
    """Split the year's external financing across the lenders; add tranches; service every tranche (interest on the outstanding, equal
    principal after grace). Grants have no service."""
    lab = f"{year}-12"
    shares = lender_shares(par, relations, lab)
    terms = {L["id"]: L for L in par["lenders"]}
    for lid, s in shares.items():
        if draw * s > 0:
            L = terms[lid]
            tranches.append({"lender": lid, "year": year, "amount": draw * s, "outstanding": 0.0 if L.get("grant") else draw * s,
                             "rate": float(L["rate"]), "years": int(L["years"]), "grace": int(L["grace"]), "grant": bool(L.get("grant"))})
    by = {}
    for t in tranches:
        r = by.setdefault(t["lender"], {"drawn": 0.0, "outstanding": 0.0, "interest": 0.0, "principal": 0.0, "grant": 0.0})
        if t["year"] == year:
            r["grant" if t["grant"] else "drawn"] += t["amount"]
        if t["grant"]:
            continue
        if t["year"] == year:                                  # service starts the year after the draw
            r["outstanding"] += t["outstanding"]
            continue
        r["interest"] += t["rate"] * t["outstanding"]
        if year - t["year"] >= t["grace"] and t["outstanding"] > 0:
            p = min(t["outstanding"], t["amount"] / max(1, t["years"] - t["grace"]))
            t["outstanding"] -= p
            r["principal"] += p
        r["outstanding"] += t["outstanding"]
    return {"shares": shares, "by_lender": by, "draw": draw,
            "service": sum(r["interest"] + r["principal"] for r in by.values()),
            "outstanding": sum(r["outstanding"] for r in by.values())}
