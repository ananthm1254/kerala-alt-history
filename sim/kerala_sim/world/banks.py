"""D22 7 (G3): the bank register, monthly bank books, failure hazard, runs, resolution, branches, co-operative tiers and the
development-finance bodies. Pure: no World; the finance engine passes the money engine's aggregates and a private rng.

Shadow. The money engine (engines/money.py, the T-0056 kit) owns the aggregate: deposits, loans, paper, the small-bank count and the
panic. G3 splits it across the tier-A banks and the small-bank bin so that, every month, the banks' figures sum exactly to the money
engine's (A-FS-B1). A tier-A failure here is a shadow event: it moves deposits between banks inside the fixed total and changes no
number outside `finance.banks` (a live switch is a later proposal, D22 17).

Per bank: deposits D, loans L, paper P, capital K, bad loans B, connected share theta, trust T (1 = normal), branches.
Deposit shares: s_i proportional to s0_i * T_i^k_trust (k from the lever file) over tier A, which holds 1 - bin share.
Loans and paper: last month's book scaled by the bank's deposit growth, then normalised to the aggregates (the sum rule).
Bad loans: the ratio moves 1/12 of the way each month to base_i + theta_i * distress_i (distress of the owning group, from G2).
Profit: L*r_loan - D*r_dep - opex*D - provision on new bad loans (LGD); capital accumulates it.
Hazard (monthly): sigmoid(b0 + b1*capital gap + b2*theta*distress + b3*bad ratio + b4*panic), private draw.
Failure: if the bank is solvent (K > 0) and the lender-of-last-resort lever is on, the RBK lends at a penalty and the bank survives
with a trust shock; otherwise it is resolved by merger into the largest surviving bank of its division (lever) or liquidated, its
deposits passing to the other banks in the total, and the depositors' loss (bad loans less capital) reported.
"""
from __future__ import annotations

import math
from pathlib import Path

import yaml

from .. import paths
from kerala_sim import yamlcache

PARAMS_PATH = paths.SIM / "params" / "finance" / "banks_1959.yaml"
BIN = "bank:small"


def load_params(path: Path = PARAMS_PATH) -> dict:
    return yamlcache.load(Path(path))


def sigmoid(x: float) -> float:
    return 1.0 / (1.0 + math.exp(-x))


def open_book(par: dict, agg: dict) -> dict:
    """The 1959-01 book from the opening register and the money engine's aggregate (A-FS-B1, B2)."""
    D, L, P = agg["deposits"], agg["loans"], agg["paper"]
    small = float(par["small_bank_share"])
    raw = {b["id"]: float(b["share"]) for b in par["banks"]}
    tot = sum(raw.values())
    offices = float(par["total_offices_1959"])
    book = {"banks": {}, "small_open0": agg.get("small_open"), "failed": [], "events": []}
    for b in par["banks"]:
        s = raw[b["id"]] / tot * (1.0 - small)
        loans = s * L
        book["banks"][b["id"]] = {"name": b["name"], "owner": b["owner"], "division": b["division"], "community": b["community"],
                                  "s0": s, "deposits": s * D, "loans": loans, "paper": s * P, "capital": float(b["cap"]) * loans,
                                  "bad": float(b["bad"]) * loans, "bad0": float(b["bad"]), "theta": float(b["theta"]), "trust": 1.0,
                                  "branches": s * offices, "rural_branches": s * offices * float(par["rural_office_share"]),
                                  "alive": True, "profit_ytd": 0.0, "lolr": 0.0, "founded": b["founded"]}
    book["banks"][BIN] = {"name": "Small banks (bin)", "owner": "public:kerala", "division": "all", "community": "none", "s0": small,
                          "deposits": small * D, "loans": small * L, "paper": small * P, "capital": 0.10 * small * L,
                          "bad": 0.15 * small * L, "bad0": 0.15, "theta": 0.15, "trust": 1.0, "branches": small * offices,
                          "rural_branches": small * offices * 0.3, "alive": True, "profit_ytd": 0.0, "lolr": 0.0, "founded": None}
    return book


def _normalise(book: dict, key: str, weights: dict, total: float) -> None:
    w = sum(weights.values())
    for bid, x in weights.items():
        book["banks"][bid][key] = (x / w * total) if w > 0 else 0.0


def month_step(book: dict, agg: dict, lev: dict, distress: dict, rng, label: str) -> list[dict]:
    """One month. agg: deposits, loans, paper, small_open, panic, lending_rate. distress: owner id -> 0..1. Returns the events."""
    banks = book["banks"]
    events: list[dict] = []
    live = [b for b, x in banks.items() if x["alive"]]
    # the bin's share follows the money kit's count of open small banks (its failures happen there, not here)
    n0, n = book.get("small_open0"), agg.get("small_open")
    bin_s = banks[BIN]["s0"] * (float(n) / float(n0) if n0 and n is not None else 1.0)
    for x in banks.values():                                   # trust recovers toward 1
        x["trust"] += (1.0 - x["trust"]) * lev["trust_recovery"]
    att = {b: banks[b]["s0"] * banks[b]["trust"] ** lev["k_trust"] for b in live if b != BIN}
    at = sum(att.values())
    prev_dep = {b: banks[b]["deposits"] for b in live}
    dep_w = {b: a / at * (1.0 - bin_s) for b, a in att.items()}
    dep_w[BIN] = bin_s
    _normalise(book, "deposits", dep_w, agg["deposits"])
    grow = {b: (banks[b]["deposits"] / prev_dep[b]) if prev_dep[b] > 0 else 1.0 for b in live}
    _normalise(book, "loans", {b: banks[b]["loans"] * grow[b] for b in live}, agg["loans"])
    _normalise(book, "paper", {b: banks[b]["paper"] * grow[b] for b in live}, agg["paper"])
    r_l, r_d = agg["lending_rate"], lev["deposit_cost"]
    for b in live:
        x = banks[b]
        d_own = distress.get(x["owner"], 0.0)
        target = x["bad0"] + x["theta"] * d_own
        new_bad = (target * x["loans"] - x["bad"]) / 12.0
        x["bad"] += new_bad
        prof = (x["loans"] - x["bad"]) * r_l / 12 + x["paper"] * lev["r_paper"] / 12 - x["deposits"] * r_d / 12 \
            - x["deposits"] * lev["opex"] / 12 - max(0.0, new_bad) * lev["lgd"] - x["lolr"] * lev["lolr_penalty"] / 12
        x["capital"] += prof
        x["profit_ytd"] += prof
        if b == BIN:
            continue                                           # the bin's failures are the money kit's (A-BK-2)
        loans = max(x["loans"], 1e-9)
        cap_gap = max(0.0, lev["cap_req"] - x["capital"] / loans) / lev["cap_req"]
        z = lev["b0"] + lev["b_cap"] * cap_gap + lev["b_conn"] * x["theta"] * d_own + lev["b_bad"] * (x["bad"] / loans) \
            + lev["b_panic"] * float(agg.get("panic", 0.0))
        h = sigmoid(z)
        x["hazard"] = h
        if rng.random() < h:
            events += fail(book, b, lev, label)
    return events


def fail(book: dict, b: str, lev: dict, label: str) -> list[dict]:
    """A run on bank b: rescue by the lender of last resort if solvent and allowed; else merger or liquidation (D22 7.3, 7.4)."""
    banks, x = book["banks"], book["banks"][b]
    ev = {"label": label, "bank": b, "name": x["name"], "deposits": x["deposits"], "capital": x["capital"], "bad": x["bad"]}
    for y in banks.values():                                   # contagion: the same community's banks lose trust (D22 7.3)
        if y["community"] == x["community"] and x["community"] != "none":
            y["trust"] *= (1.0 - lev["contagion"])
    if x["capital"] > 0 and lev["lolr_solvent"] > 0:
        x["lolr"] += lev["run_share"] * x["deposits"]
        x["trust"] *= (1.0 - lev["run_share"])
        return [{**ev, "kind": "run_lolr", "lolr": x["lolr"]}]
    if x["capital"] <= 0 and lev["lolr_insolvent"] > 0:
        x["lolr"] += lev["run_share"] * x["deposits"]
        x["trust"] *= (1.0 - lev["run_share"])
        return [{**ev, "kind": "run_lolr_insolvent", "lolr": x["lolr"]}]
    loss = max(0.0, x["bad"] * lev["lgd"] - x["capital"])
    x["alive"] = False
    book["failed"].append(b)
    peers = [k for k, y in banks.items() if y["alive"] and k != BIN and y["division"] == x["division"]]
    if lev["resolution_merge"] > 0 and peers:
        into = max(peers, key=lambda k: banks[k]["deposits"])
        y = banks[into]
        y["s0"] += x["s0"]
        y["branches"] += x["branches"]
        y["rural_branches"] += x["rural_branches"]
        y["bad"] += x["bad"]
        y["capital"] -= loss                                   # the acquirer takes the hole
        out = {**ev, "kind": "merged", "into": into, "loss": loss}
    else:
        banks[BIN]["s0"] += 0.0                                # deposits are re-spread by the shares next month
        out = {**ev, "kind": "liquidated", "depositor_loss": loss, "branches_closed": x["branches"]}
    for k in ("deposits", "loans", "paper", "capital", "bad", "branches", "rural_branches", "s0"):
        x[k] = 0.0
    return [out]


def december(book: dict, lev: dict, year: int) -> list[dict]:
    """Branches (D22 7.5): offices grow at the lever's rate, placed by deposit share; a licence ratio sets the rural share of new ones."""
    banks = book["banks"]
    live = [b for b, x in banks.items() if x["alive"]]
    total = sum(banks[b]["branches"] for b in live)
    new = total * lev["branch_growth"]
    D = sum(banks[b]["deposits"] for b in live) or 1.0
    for b in live:
        x = banks[b]
        add = new * x["deposits"] / D
        x["branches"] += add
        x["rural_branches"] += add * lev["rural_new"]
        x["profit_ytd"] = 0.0
    return [{"label": f"{year}-12", "kind": "branches", "new": new, "total": total + new}]


def coop_dfi_step(state: dict, par: dict, lev: dict, agg: dict, year: int, month: int) -> dict:
    """Co-operative tiers (D22 7.6) as one aggregate, and the DFIs' loan books (7.7), monthly."""
    co = state.setdefault("coop", {})
    if "coop_deposits" in agg:                                 # the ledger's co-operative balances (A-FS-B6)
        co["deposits"], co["loans"] = float(agg["coop_deposits"]), float(agg["coop_loans"])
    else:                                                      # no ledger: a ratio to bank deposits
        co["deposits"] = lev["coop_dep_ratio"] * agg["deposits"]
        co["loans"] = co["deposits"] * float(par["coop"]["loans_to_deposits"])
    co.setdefault("overdue", co["loans"] * float(par["coop"]["overdue_ratio"]))
    co["overdue"] += (lev["coop_overdue"] * co["loans"] - co["overdue"]) / 12.0
    co["apex_borrowing"] = max(0.0, co["loans"] - co["deposits"])
    dfi = state.setdefault("dfi", {})
    for d in par["dfi"]:
        x = dfi.setdefault(d["id"], {"name": d["name"], "loans": float(d["opening_loans"]), "drawn": float(d["opening_loans"])})
        y0, m0 = (int(t) for t in d["line_from"].split("-"))
        end = y0 * 12 + m0 - 1 + 12 * int(d["years"])
        if year * 12 + month - 1 < end and x["drawn"] < float(d["line"]):
            draw = min(float(d["line"]) / (12 * int(d["years"])), float(d["line"]) - x["drawn"])
            x["drawn"] += draw
            x["loans"] += draw
        x["loans"] -= x["loans"] * lev["dfi_repay"] / 12.0
        x["interest_due"] = x["loans"] * float(d["rate"]) / 12.0
    return state


def sums(book: dict) -> dict:
    live = [x for x in book["banks"].values() if x["alive"]]
    return {k: sum(x[k] for x in live) for k in ("deposits", "loans", "paper", "capital", "bad", "branches")}


def distress_from_groups(groups: dict, r_ref: float) -> dict:
    """Owner id -> distress 0..1 from G2's group accounts: how far the group's return on net assets falls below r_ref."""
    out = {}
    for g, a in (groups or {}).items():
        na = float(a.get("net_assets") or 0.0)
        if na <= 0:
            out[g] = 1.0
            continue
        roa = float(a.get("profit_attributable", a.get("profit", 0.0))) / na
        out[g] = min(1.0, max(0.0, (r_ref - roa) / r_ref))
    return out
