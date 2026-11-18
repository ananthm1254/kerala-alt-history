"""D22 G8: lifecycles of named entities and groups (D22 5.6). Pure: the register, the G2 accounts, the G6 market values and a private rng
in; register changes (closed links and new ones, never edits) and event records out.

Every change goes through Register.change_holding / close_link, which only set a link's `to` once and append new links, so the ownership
history is never rewritten (A-FS-G2). An entity that ends gets an `end` label; its record stays.
"""
from __future__ import annotations

from pathlib import Path

import yaml

from .. import paths
from .register import valid_at
from kerala_sim import yamlcache

PARAMS_PATH = paths.SIM / "params" / "finance" / "lifecycle.yaml"
DISPERSED = ("public",)


def load_params(path: Path = PARAMS_PATH) -> dict:
    return yamlcache.load(Path(path))


def holders(reg, eid: str, label: str) -> dict:
    """Direct holders of an entity at `label`: src -> share."""
    out: dict[str, float] = {}
    for ln in reg.valid(label, "holds"):
        if ln["dst"] == eid:
            out[ln["src"]] = out.get(ln["src"], 0.0) + float(ln["share"])
    return out


def is_dispersed(reg, oid: str) -> bool:
    """The dispersed public (`public:*`: the Kerala public, the London float) never sells control as a block."""
    return oid.startswith("public:") or (oid in reg.owners and reg.owners[oid].get("class") in DISPERSED)


def transfer_control(reg, eid: str, to: str, label: str, why: dict) -> float:
    """Every non-dispersed holder's stake in `eid` passes to `to`. Returns the share moved."""
    moved = 0.0
    for src, sh in holders(reg, eid, label).items():
        if is_dispersed(reg, src) or src == to:
            continue
        reg.change_holding(src, eid, 0.0, label, **why)
        moved += sh
    if moved > 0:
        cur = holders(reg, eid, label).get(to, 0.0)
        reg.change_holding(to, eid, cur + moved, label, **why)
    return moved


def end_entity(reg, eid: str, label: str) -> None:
    """Close every link into or out of `eid` and mark its end (append-only)."""
    for i, ln in enumerate(reg.links):
        if (ln["dst"] == eid or ln["src"] == eid) and valid_at(ln, label) and ln.get("to") is None:
            reg.close_link(i, label)
    reg.entities[eid]["end"] = label


def streaks(acc_hist: dict, accounts: dict) -> dict:
    """Update each entity's loss-year and negative-equity streaks from this year's accounts."""
    for eid, a in accounts.items():
        h = acc_hist.setdefault(eid, {"loss": 0, "neg": 0})
        h["loss"] = h["loss"] + 1 if float(a.get("profit", 0.0)) < 0 else 0
        h["neg"] = h["neg"] + 1 if float(a.get("own_equity", 0.0)) < 0 else 0
    return acc_hist


def mergers(reg, an: dict, accounts: dict, hist: dict, mv: dict, groups_cash: dict, par: dict, lev: dict, rng, label: str) -> list[dict]:
    """A-FS-L1. an: register.analyse output (controllers); mv: entity -> market value (listed); groups_cash: owner -> free cash."""
    m = par["merger"]
    ev = []
    ents = [e for e in reg.entity_ids(label) if reg.entities[e].get("kind") == "company" and e in accounts]
    acquirers = [o for o, c in groups_cash.items() if reg.owners.get(o, {}).get("class") == "kerala_private" and c > 0]
    for e in ents:
        a = accounts[e]
        book = max(float(a.get("own_equity", 0.0)), 0.0)
        distress = 1.0 if hist.get(e, {}).get("loss", 0) >= m["loss_years"] else 0.0
        if e in mv and book > 0 and mv[e] < m["mv_line"] * book:
            distress = max(distress, 0.5)
        if distress == 0.0 or not acquirers:
            continue
        ctrl = (an.get("controller", {}).get(e) or {}).get("by")
        block = sum(v for o_, v in holders(reg, e, label).items() if not is_dispersed(reg, o_))
        price = (mv.get(e, book) if e in mv else book) * lev["premium"] * block
        if reg.owners.get(ctrl or "", {}).get("class", "").startswith("foreign"):
            distress *= float(m["foreign_seller"])           # a foreign parent sells less readily (Indianisation was slow)
        sec = reg.entities[e].get("sector")
        best = None
        for o in acquirers:
            if o == ctrl or groups_cash[o] < price:
                continue
            same = any(reg.entities[x].get("sector") == sec for x, c in an.get("controller", {}).items()
                       if (c or {}).get("by") == o and x in reg.entities)
            p = lev["base"] * distress * (1.0 if same else float(m["fit_other"]))
            if rng.random() < p:
                best = o
                break
        if best:
            moved = transfer_control(reg, e, best, label, {"assumption": "A-FS-L1"})
            groups_cash[best] -= price
            ev.append({"label": label, "kind": "acquisition", "entity": e, "acquirer": best, "from": ctrl, "price": price,
                       "share": moved, "text": f"{reg.owners[best].get('name', best)} buys control of {reg.entities[e].get('name', e)}."})
    return ev


def failures(reg, accounts: dict, hist: dict, workers: dict, par: dict, lev: dict, label: str) -> list[dict]:
    """A-FS-L2 and L3: insolvent two years running -> state rescue (if the stance is on and the works are large) or winding up."""
    ev = []
    for e, h in hist.items():
        if e not in reg.entities or reg.entities[e].get("end") or h["neg"] < par["failure"]["neg_years"]:
            continue
        a = accounts.get(e, {})
        if lev["rescue"] and workers.get(e, 0) >= lev["rescue_workers"]:
            transfer_control(reg, e, "state:kerala", label, {"assumption": "A-FS-L3"})
            for src, sh in holders(reg, e, label).items():            # the dispersed public is written down to nothing
                if is_dispersed(reg, src):
                    reg.change_holding(src, e, 0.0, label, assumption="A-FS-L3")
            reg.change_holding("state:kerala", e, 1.0, label, assumption="A-FS-L3")
            h["neg"] = 0
            ev.append({"label": label, "kind": "rescue", "entity": e, "workers": workers.get(e, 0),
                       "text": f"The government takes over {reg.entities[e].get('name', e)} to save {workers.get(e, 0):,} jobs."})
            continue
        loans = float(a.get("loans", 0.0))
        assets = float(a.get("fixed", 0.0)) + float(a.get("working", 0.0)) + float(a.get("cash", 0.0))
        recovered = min(loans, assets * lev["recovery"])
        rest = max(0.0, assets * lev["recovery"] - recovered)
        deb = float(a.get("debentures", 0.0))
        end_entity(reg, e, label)
        ev.append({"label": label, "kind": "failure", "entity": e, "bank_loss": loans - recovered,
                   "debenture_loss": max(0.0, deb - rest), "text": f"{reg.entities[e].get('name', e)} is wound up."})
    return ev


def succession(reg, label: str, par: dict, lev: dict, rng) -> list[dict]:
    """A-FS-L4: a family group's head dies; the group may split into an elder and a younger branch (new owners), each stake divided."""
    s = par["succession"]
    ev = []
    for oid, o in list(reg.owners.items()):
        if o.get("class") != "kerala_private" or o.get("end") or not (oid.startswith("group:") or oid.startswith("family:")):
            continue
        if rng.random() >= s["head_q"]:
            continue
        f = float(s["community"].get(o.get("community") or "other", s["community"]["other"]))
        p = min(1.0, lev["split_base"] * (s["heirs"] - 1) * f)
        if rng.random() >= p:
            ev.append({"label": label, "kind": "succession", "owner": oid, "split": False,
                       "text": f"The head of the {o.get('name', oid)} group dies; the eldest heir takes over."})
            continue
        ids = []
        for tag, w in (("elder", s["elder"]), ("younger", 1.0 - s["elder"])):
            nid = f"{oid}-{tag}"
            k = 2
            while nid in reg.owners or nid in reg.entities:
                nid, k = f"{oid}-{tag}-{k}", k + 1
            reg.add_owner(dict({k_: v for k_, v in o.items() if k_ not in ("id", "end")}, id=nid,
                               name=f"{o.get('name', oid)} ({tag} branch)", parent=oid, start=label))
            ids.append((nid, w))
        for ln in list(reg.valid(label, "holds")):
            if ln["src"] == oid:
                reg.change_holding(oid, ln["dst"], 0.0, label, assumption="A-FS-L4")
                for nid, w in ids:
                    reg.change_holding(nid, ln["dst"], float(ln["share"]) * w, label, assumption="A-FS-L4")
        o["end"] = label
        ev.append({"label": label, "kind": "succession", "owner": oid, "split": True, "branches": [i for i, _ in ids],
                   "text": f"The {o.get('name', oid)} group divides between its elder and younger branches."})
    return ev


def dilution(reg, label: str, par: dict, lev: dict, rng, an: dict) -> list[dict]:
    """A-FS-L6: foreign owners above the cap sell the excess to the Kerala public (the company lists) or the largest Kerala group."""
    ev = []
    groups = {}
    for x, c in an.get("controller", {}).items():
        by = (c or {}).get("by")
        if by and reg.owners.get(by, {}).get("class") == "kerala_private":
            groups[by] = groups.get(by, 0.0) + float(reg.entities.get(x, {}).get("capital", 0.0))
    biggest = max(groups, key=groups.get) if groups else None
    for e in reg.entity_ids(label):
        for src, sh in holders(reg, e, label).items():
            if not reg.owners.get(src, {}).get("class", "").startswith("foreign") or sh <= lev["foreign_cap"] + 1e-12:
                continue
            excess = sh - lev["foreign_cap"]
            reg.change_holding(src, e, lev["foreign_cap"], label, assumption="A-FS-L6")
            to = "public:kerala" if (rng.random() < par["dilution"]["p_public"] or biggest is None) else biggest
            reg.change_holding(to, e, holders(reg, e, label).get(to, 0.0) + excess, label, assumption="A-FS-L6")
            if to == "public:kerala":
                reg.entities[e]["listed"] = True
            ev.append({"label": label, "kind": "dilution", "entity": e, "seller": src, "buyer": to, "share": excess,
                       "text": f"{reg.owners[src].get('name', src)} sells {100 * excess:.0f}% of {reg.entities[e].get('name', e)} under the dilution law."})
    return ev


def nationalise(reg, decision: dict, label: str, accounts: dict, mv: dict, mult: float) -> list[dict]:
    """A-FS-L5: a dated decision moves every private holder's stake in the targets to the state; compensation by the basis."""
    t = decision["target"]
    if t.startswith("sector:"):
        targets = [e for e in reg.entity_ids(label) if reg.entities[e].get("sector") == t.split(":", 1)[1]]
    elif t.startswith("kind:"):
        targets = [e for e in reg.entity_ids(label) if reg.entities[e].get("kind") == t.split(":", 1)[1]]
    else:
        targets = [t] if t in reg.entities else []
    ev = []
    for e in targets:
        hs = holders(reg, e, label)
        private = {s: v for s, v in hs.items() if s != "state:kerala"}
        if not private:
            continue
        book = float((accounts.get(e) or {}).get("own_equity", reg.entities[e].get("capital", 0.0)))
        val = mv.get(e, book) if decision.get("basis") == "market" else book
        comp = {s: v * val * mult for s, v in private.items()}
        for s in private:
            reg.change_holding(s, e, 0.0, label, assumption="A-FS-L5", decision=decision.get("note", ""))
        reg.change_holding("state:kerala", e, sum(hs.values()), label, assumption="A-FS-L5")
        ev.append({"label": label, "kind": "nationalisation", "entity": e, "compensation": comp,
                   "text": f"{reg.entities[e].get('name', e)} is nationalised; its owners are paid Rs {sum(comp.values()):.0f} lakh in bonds."})
    return ev
