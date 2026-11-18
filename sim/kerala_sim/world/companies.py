"""D22 G2 (sections 5.5, 5.7, 6): company accounts, dividends, finance of investment, consolidation, promotion and naming.

Pure functions over the register (world/register.py) and plain dicts; the `finance` engine calls them each December. No World, and
the only randomness is a private generator the caller passes (the engine seeds it from the World's seed and the year, so no shared
stream is consumed: shadow phases must not move any other engine's draws).

Accounts of an entity (Rs lakh, current prices), A-FS-C1..C2:
  P&L      sales = capital x turnover x activity; materials, wages = shares of sales; depreciation = fixed x delta;
           interest = loans x r; agency fee = fee share x profit before fee (when a `manages` link is valid); tax = t x max(0, PBT);
           E = profit after tax. Dividends: Lintner, D = D_prev + s (p E - D_prev), never below 0 (p, s by owner class; levers).
  balance  fixed, working (inventories and receivables = wc x sales), cash, investments (holdings in other entities at the equity
           value of the target) | loans (banks), debentures, own equity (paid-up + reserves excluding investments).
           total equity = own equity + investments; assets = fixed + working + cash + investments = loans + debentures + total equity.
  invest   capex = fixed x (delta + g) with g the sector's nominal output growth (capped); financed in D22's order: retained profit,
           bank credit up to a leverage cap, a share issue (listed, market gate open, Controller's cap), the controlling owner (a state
           entity: the state; a house or foreign parent: up to a share), and the rest is not built (`unfinanced`, an event).
Consolidation (D22 5.5): members are entities whose controlling owner holds a majority of votes; equity method for 0.20-0.50 of
cash-flow rights; holdings and dividends between members are eliminated; minority interest = sum over members of (1 - U) x own equity.
"""
from __future__ import annotations

import math
import re

import numpy as np
import yaml

from .. import paths
from . import register as rg
from kerala_sim import yamlcache

PARAMS_PATH = paths.SIM / "params" / "finance" / "companies.yaml"


def load_params() -> dict:
    return yamlcache.load(PARAMS_PATH)


# ------------------------------------------------------------------------------------------------------------- opening
def controller_class(reg: rg.Register, an: dict, eid: str) -> str:
    by = an["controller"][eid]["by"]
    if by and by in reg.owners:
        return reg.owners[by]["class"]
    # dispersed: the class of the largest holder
    o = an["owners"]
    k = an["entities"].index(eid)
    if len(o):
        i = int(np.argmax(an["U"][:, k]))
        if an["U"][i, k] > 0:
            return reg.owners[o[i]]["class"]
    return "public"


def opening_accounts(reg: rg.Register, an: dict, par: dict, lev: dict) -> dict:
    """Opening balance sheet of every operating entity (capital > 0), A-FS-C2."""
    acc = {}
    for eid in an["entities"]:
        e = reg.entities[eid]
        cap = float(e.get("capital", 0.0))
        if cap <= 0:
            continue
        s = par["sectors"][e["sector"]]
        loans = cap * float(par["opening_leverage"][controller_class(reg, an, eid)])
        wc = cap * (1 - s["fixed"])
        acc[eid] = {"fixed": cap * s["fixed"], "working": wc * 0.85, "cash": wc * 0.15, "loans": loans, "debentures": 0.0,
                    "own_equity": cap - loans, "dividend": 0.0, "sales": cap * s["turnover"], "profit": 0.0,
                    "issued": 0.0, "parent_funds": 0.0, "state_funds": 0.0, "unfinanced": 0.0}
    return acc


def equity_values(an: dict, acc: dict) -> dict:
    """Total equity E_tot = (I - A)^-1 own (each entity's own equity plus its holdings at the targets' equity value)."""
    ents = an["entities"]
    own = np.array([acc.get(e, {}).get("own_equity", 0.0) for e in ents])
    A = an.get("A")
    if A is None or len(ents) == 0:
        return {e: float(own[i]) for i, e in enumerate(ents)}
    tot = np.linalg.solve(np.eye(len(ents)) - A, own)
    return {e: float(tot[i]) for i, e in enumerate(ents)}


def balance_check(a: dict, investments: float = 0.0) -> float:
    """assets - (liabilities + equity); zero when the accounts balance."""
    assets = a["fixed"] + a["working"] + a["cash"] + investments
    return assets - (a["loans"] + a["debentures"] + a["own_equity"] + investments)


# ------------------------------------------------------------------------------------------------------------- one year
def year_step(reg: rg.Register, an: dict, acc: dict, par: dict, lev: dict, activity: dict, market_open: bool, year: int) -> dict:
    """Advance every entity's accounts by one year. `activity[sector]` = this year's sector output / last year's (nominal).
    Returns {"accounts": acc (updated in place), "events": [...], "dividends_paid": {(holder, payer): amount}}."""
    events = []
    paid = {}
    managed = {ln["dst"]: ln["src"] for ln in reg.valid(f"{year}-12", "manages")}
    for eid, a in acc.items():
        e = reg.entities[eid]
        sp = par["sectors"][e["sector"]]
        cls = controller_class(reg, an, eid)
        act = float(activity.get(e["sector"], 1.0))
        cap = a["fixed"] + a["working"] + a["cash"]
        sales = cap * sp["turnover"] * act
        dep = a["fixed"] * lev["delta"]
        interest = a["loans"] * lev["r_loan"] + a["debentures"] * lev["r_debenture"]
        pbf = sales * (1 - sp["materials"] - sp["wages"]) - dep - interest
        fee = lev["fee_share"] * max(0.0, pbf) if eid in managed else 0.0
        pbt = pbf - fee
        tax = lev["tax"] * max(0.0, pbt)
        E = pbt - tax
        p, s = par["lintner"][cls]["payout"], par["lintner"][cls]["speed"]
        D = max(0.0, a["dividend"] + s * (p * E - a["dividend"]))
        if a["own_equity"] + E - D < 0:                      # no dividend out of capital
            D = max(0.0, a["own_equity"] + E)
        retained = E - D
        # pay dividends to holders (register links): recorded for consolidation and for owners' income
        for ln in reg.valid(f"{year}-12", "holds"):
            if ln["dst"] == eid:
                paid[(ln["src"], eid)] = paid.get((ln["src"], eid), 0.0) + D * ln["share"]
        # finance of investment (D22 5.5)
        g = min(lev["capex_growth_cap"], max(0.0, act - 1.0))
        capex = a["fixed"] * (lev["delta"] + g)
        need = capex
        internal = retained + dep                             # internal funds: retained profit plus depreciation (non-cash)
        use_ret = min(need, max(0.0, internal))
        need -= use_ret
        cash_ret = internal - use_ret                         # internal funds beyond capex add to cash (or a loss draws it down)
        own = a["own_equity"] + retained
        room = max(0.0, lev["leverage_cap"] * max(own, 0.0) - a["loans"])
        borrow = min(need, room)
        need -= borrow
        issue = 0.0
        if need > 0 and market_open and e.get("listed"):
            issue = min(need, lev["issue_cap"] * max(own, 0.0))
            need -= issue
        parent = state = 0.0
        if need > 0:
            if cls == "state":
                state = need
            elif cls in ("kerala_private", "foreign_sterling", "foreign_indian", "foreign_other", "cooperative"):
                parent = need * lev["parent_share"]
            need -= state + parent
        unfin = need
        built = capex - unfin
        if unfin > 1e-9:
            events.append({"kind": "unfinanced", "entity": eid, "year": year, "capex": round(capex, 3), "short": round(unfin, 3)})
        # working capital follows sales
        wc_new = sales * (a["working"] / a["sales"]) if a["sales"] > 1e-9 else a["working"]
        d_wc = wc_new - a["working"]
        a["fixed"] += built - dep
        a["working"] = wc_new
        a["loans"] += borrow
        a["own_equity"] = own + issue + parent + state
        a["cash"] += cash_ret + borrow + issue + parent + state + use_ret - built - d_wc
        if a["cash"] < 0:                                     # an overdraft: short-term bank credit
            a["loans"] += -a["cash"]
            a["cash"] = 0.0
        a.update({"sales": sales, "materials": sales * sp["materials"], "wages": sales * sp["wages"], "depreciation": dep,
                  "interest": interest, "agency_fee": fee, "tax": tax, "profit": E, "dividend": D, "retained": retained,
                  "capex": capex, "built": built, "borrowed": borrow, "issued": issue, "parent_funds": parent,
                  "state_funds": state, "unfinanced": unfin})
    return {"accounts": acc, "events": events, "dividends_paid": {f"{h}->{p}": v for (h, p), v in paid.items()}}


# ------------------------------------------------------------------------------------------------------------- consolidation
def consolidate(reg: rg.Register, an: dict, acc: dict, label: str) -> dict:
    """Group accounts per controlling owner (D22 5.5). Members: entities where the owner's votes exceed 0.5; associates: 0.20-0.50 of
    cash-flow rights (equity method). Holdings between members are eliminated by construction (own equity only), and so are dividends
    between members (only dividends to the group owner and to outsiders leave the group)."""
    owns, ents, U, V = an["owners"], an["entities"], an["U"], an["V"]
    out = {}
    for g in an["groups"]:
        if g not in owns:
            continue
        gi = owns.index(g)
        members = [e for k, e in enumerate(ents) if V[gi, k] > 0.5 and e in acc]
        assoc = [e for k, e in enumerate(ents) if 0.2 <= U[gi, k] <= 0.5 and V[gi, k] <= 0.5 and e in acc]
        if not members and not assoc:
            continue
        mset = set(members)
        sales = sum(acc[e]["sales"] for e in members)
        profit = sum(acc[e]["profit"] for e in members)
        own_eq = sum(acc[e]["own_equity"] for e in members)
        attributable = sum(U[gi, ents.index(e)] * acc[e]["own_equity"] for e in members)
        minority = sum((1 - U[gi, ents.index(e)]) * acc[e]["own_equity"] for e in members)
        assoc_val = sum(U[gi, ents.index(e)] * acc[e]["own_equity"] for e in assoc)
        assoc_profit = sum(U[gi, ents.index(e)] * acc[e]["profit"] for e in assoc)
        intra = [(ln["src"], ln["dst"]) for ln in reg.valid(label, "holds")
                 if ln["src"] in mset and ln["dst"] in mset]
        out[g] = {"members": sorted(members), "associates": sorted(assoc), "sales": sales,
                  "profit": profit + assoc_profit, "profit_attributable": sum(U[gi, ents.index(e)] * acc[e]["profit"] for e in members) + assoc_profit,
                  "assets": sum(acc[e]["fixed"] + acc[e]["working"] + acc[e]["cash"] for e in members) + assoc_val,
                  "loans": sum(acc[e]["loans"] + acc[e]["debentures"] for e in members),
                  "net_assets": own_eq + assoc_val, "attributable": attributable + assoc_val, "minority": minority,
                  "eliminated_holdings": len(intra)}
    return out


# ------------------------------------------------------------------------------------------------------------- promotion and names
def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


class Namer:
    """D22 6.3: one generator for company and house names; never repeats a name in the register; refuses real names (blocklist)."""

    def __init__(self, reg: rg.Register, par: dict):
        from ..names import NAMES, CANARA
        self.par, self.NAMES, self.CANARA = par, NAMES, CANARA
        self.used = {x["name"].lower() for x in list(reg.entities.values()) + list(reg.owners.values()) if x.get("name")}
        self.block = [b.lower() for b in par["blocklist"]]

    def ok(self, name: str) -> bool:
        n = name.lower()
        return n not in self.used and not any(b in n for b in self.block)

    def _sur(self, rng, key: str) -> str:
        if key == "konkani":
            return str(rng.choice(self.CANARA["sur"]))
        if key == "other":
            return str(rng.choice(self.NAMES["savarna"]["sur"]))
        return str(rng.choice(self.NAMES[key]["sur"]))

    def company(self, rng, sector: str, community: str = "other", foreign: bool = False) -> str:
        par = self.par
        key = par["community_names"].get(community, "other")
        for _ in range(200):
            prod = str(rng.choice(par["product"][sector]))
            place = str(rng.choice(par["places"]))
            pat = int(rng.integers(0, 4))
            if foreign:
                name = f"{place} {prod} (Kerala) Ltd"
            elif pat == 0:
                name = f"{place} {prod} Company Ltd"
            elif pat == 1:
                name = f"{rng.choice(par['dedication'][key])} {prod}"
            elif pat == 2 and key in ("christian", "muslim", "konkani"):
                name = f"{self._sur(rng, key)} & Sons {prod}"
            else:
                name = f"{place} {self._sur(rng, key) if key != 'other' else 'Kerala'} {prod}"
            if self.ok(name):
                self.used.add(name.lower())
                return name
        raise RuntimeError("name generator exhausted")

    def house(self, rng, community: str) -> str:
        key = self.par["community_names"].get(community, "other")
        for _ in range(200):
            if key in ("christian", "muslim", "konkani"):
                name = f"{self._sur(rng, key)} group"
            else:
                name = f"{rng.choice(self.par['places'])} group"
            if self.ok(name):
                self.used.add(name.lower())
                return name
        raise RuntimeError("house name generator exhausted")


def bin_floor(bins: dict, par: dict) -> float:
    """The Pareto floor x_min fitted once (A-FS-C3): the mean size of the bins' firms is (non-state bin capital) / factories_1959, and a
    Pareto tail with exponent alpha has mean alpha x_min / (alpha - 1)."""
    a = float(par["pareto_alpha"])
    K = sum(v for row in bins.values() for c, v in row.items() if c != "state")
    mean = K / float(par["factories_1959"])
    return mean * (a - 1) / a


def promote(reg: rg.Register, bins: dict, par: dict, lev: dict, rng, year: int, floor: float, namer: Namer) -> list[dict]:
    """D22 6.2: each December, for each bin (sector x promotable class), name floor(E_b - k_b) new entities (at most max_new) with sizes
    drawn from the Pareto tail above the line, conditioned so the bin keeps positive capital. Returns events."""
    a = float(par["pareto_alpha"])
    line = float(lev["line"])
    events = []
    label = f"{year}-12"
    named_k: dict[tuple[str, str], int] = {}
    an = rg.analyse(reg, label)
    for eid in an["entities"]:
        e = reg.entities[eid]
        if e["kind"] in ("company",) and float(e.get("capital", 0)) >= line:
            named_k[(e["sector"], controller_class(reg, an, eid))] = named_k.get((e["sector"], controller_class(reg, an, eid)), 0) + 1
    for s in sorted(bins):
        if s not in par.get("promotable_sectors", bins):
            continue
        for c in par["promotable_classes"]:
            K = float(bins[s].get(c, 0.0))
            if K <= line:
                continue
            n = K * (a - 1) / (a * floor)
            E = n * (line / floor) ** (-a)
            k = named_k.get((s, c), 0)
            m = min(int(lev["max_new"]), int(math.floor(E - k)))
            for _ in range(max(0, m)):
                size = line * float(rng.random()) ** (-1.0 / a)
                size = min(size, 0.5 * bins[s][c])           # conditioned: the bin keeps at least half its capital
                if size < line:
                    break
                bins[s][c] -= size
                community = str(rng.choice(["syrian_christian", "nair", "ezhava", "muslim", "konkani", "other"]))
                foreign = c.startswith("foreign")
                name = namer.company(rng, s, community, foreign)
                eid = f"firm:{slug(name)}"
                oid = f"family:{slug(name)}" if not foreign else f"foreign:{slug(name)}"
                ocls = "cooperative" if c == "cooperative" else c
                reg.add_owner({"id": oid, "name": f"promoters of {name}", "class": ocls, "community": community,
                               "assumption": "A-FS-C3"})
                reg.add_entity({"id": eid, "name": name, "kind": "company", "sector": s, "capital": size, "start": f"{year}-12",
                                "tier": "N", "promoted_from": f"bin:{s}:{c}", "assumption": "A-FS-C3",
                                "chronicle": [{"label": label, "text": f"named: passes the Rs {line:.0f} lakh line (promoted from the {s} bin)"}]})
                reg.add_link({"type": "holds", "src": oid, "dst": eid, "share": 1.0, "from": label, "assumption": "A-FS-C3"})
                events.append({"kind": "promoted", "entity": eid, "name": name, "sector": s, "class": c, "capital": round(size, 2),
                               "year": year})
    return events


def name_pending_houses(reg: rg.Register, rng, namer: Namer) -> list[dict]:
    events = []
    for oid in sorted(reg.owners):
        o = reg.owners[oid]
        if o.get("name_pending"):
            o["name"] = namer.house(rng, o.get("community", "other"))
            o["name_pending"] = False
            events.append({"kind": "house_named", "owner": oid, "name": o["name"]})
            for e in reg.entities.values():
                if e["id"].startswith(f"grp:{oid.split(':', 1)[1]}:"):
                    e["name"] = f"{o['name']}: companies in {e['sector']}"
    return events


def chronicle(reg: rg.Register, eid: str) -> list[dict]:
    """D22 5.7: an entity's dated history from the register (founding, holdings opened and closed, agencies, operated works) and the
    entries the engines appended to its record."""
    e = reg.entities[eid]
    out = [{"label": e.get("start"), "text": f"founded ({e['name']})"}] if e.get("start") else []
    for ln in reg.links:
        if ln["dst"] == eid or ln["src"] == eid:
            if ln["type"] == "holds" and ln["dst"] == eid:
                out.append({"label": ln["from"], "text": f"{ln['src']} holds {ln['share']:.0%}"})
                if ln.get("to"):
                    out.append({"label": ln["to"], "text": f"{ln['src']} holding ends"})
            elif ln["type"] == "manages" and ln["dst"] == eid:
                out.append({"label": ln["from"], "text": f"managing agents: {ln['src']}"})
            elif ln["type"] == "operates" and ln["src"] == eid:
                out.append({"label": ln["from"], "text": f"operates {ln['dst']}"})
    out += list(e.get("chronicle", []))
    return sorted(out, key=lambda x: str(x["label"]))
