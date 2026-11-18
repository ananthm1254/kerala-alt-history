"""Geography: taluks, districts, divisions and Assembly seats, as a replayable change log.

Base
----
``data/politics/geography/taluks_base.csv``: the 76 real taluks (Census 2011 sub-districts) of the kingdom's territory
with their 2011 population (used only as *relative* weights inside a division), religion, SC share, urban share,
literacy, worker mix and language (A-PO-G1: within-division geography is the 2011 one, rescaled each year to the
simulated division totals; Malabar's hill-country Christians, for example, arrived only from the 1920s-70s in our
history, so early-period mixes in those taluks are approximate). ``constituency_names.csv`` gives real constituency
names by taluk (labels only).

Change log
----------
``data/politics/geography/changes.yaml`` is an ordered list of edits, each
``{id, year, op, ..., kind, reason, approved}``. ``at(year)`` replays every edit with ``year <= year`` (approved
only, unless asked) and returns a :class:`Map`. Ops:

Every edit has its own ``id`` (the change id); taluks are named by ``taluk_id`` (new ids are free-form strings).

=====================  =================================================================================
``taluk_new``          ``taluk_id, name, parents: {parent_taluk_id: fraction}``, optional ``division, district, mix``
``taluk_split``        ``taluk_id, into: [{taluk_id, name, fraction, mix?}]``
``taluk_merge``        ``taluk_ids: [...], taluk_id, name``
``taluk_rename``       ``taluk_id, name``
``taluk_transfer``     ``taluk_id, division?, district?``
``district_new``       ``district, name, taluks: [...]`` ; ``district_rename``: ``district, name``
``territory_add``      ``taluk_id, name, division, share_of_division, mix`` (``mix``: hindu/muslim/christian/sc/urban...)
``territory_remove``   ``taluk_id``
``seats_total``        ``seats`` ; ``seats_reserved``: ``sc, st``
``constituency_rename`` ``old, new``
``delimitation``       ``rules: {seats?, tolerance?, constituency_share?}`` or ``file`` (a hand-written seat list)
=====================  =================================================================================

Delimitation (``delimit``)
--------------------------
Seats go to (division, district) units by Sainte-Laguë on simulated population; inside a unit the taluks are cut
like a cake into seats of equal population (a seat may span two taluks). Urban population fills each taluk's first
seats (town seats), and each seat's community mix is drawn around the mix of its parts (Dirichlet, A-PO-E9). Seats take the real constituency names of their taluks (taluk-name seats first, names kept
across redelimitations where possible); extra seats get "<Taluk> North/South/..." names. Reserved (SC) seats go to the
seats with the highest former-slave-caste share.
"""
from __future__ import annotations

import copy
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd
import yaml

from ..paths import DATA
from . import systems
from kerala_sim import yamlcache

GEO = DATA / "politics" / "geography"
MIXCOLS = ("hindu", "muslim", "christian", "other_rel", "sc", "urban", "literacy", "malayalam",
           "hindu_cl", "hindu_al", "hindu_hh", "hindu_ot", "muslim_cl", "muslim_al", "muslim_hh", "muslim_ot",
           "christian_cl", "christian_al", "christian_hh", "christian_ot")
SUFFIX = ("North", "South", "East", "West", "Central", "Rural", "Town", "Hills", "Coast", "Upper", "Lower")


@dataclass
class Map:
    year: int
    taluks: pd.DataFrame                    # taluk_id, taluk, division, district_2011, weight, MIXCOLS, other_language
    names: pd.DataFrame                     # name, taluk_id, order
    seats_total: int = 160
    reserved_sc: int = 12
    reserved_st: int = 0
    delimit_years: list = field(default_factory=list)   # years with a delimitation edit
    delimit_rules: dict = field(default_factory=dict)
    seat_file: str | None = None
    renames: dict = field(default_factory=dict)
    applied: list = field(default_factory=list)          # ids of applied edits


def load_base() -> pd.DataFrame:
    t = pd.read_csv(GEO / "taluks_base.csv")
    t["other_language"] = t.other_language.fillna("")
    t["weight"] = t.pop2011 / t.groupby("division").pop2011.transform("sum")
    t["taluk_id"] = t.taluk_id.astype(object)          # base ids are census codes; new taluks may use strings
    return t


def load_names() -> pd.DataFrame:
    n = pd.read_csv(GEO / "constituency_names.csv")
    order = []
    for _, r in n.iterrows():
        if r.state_2011 == "Karnataka":
            order.append(-100 + len(order))
        elif r.state_2011 == "Tamil Nadu":
            order.append(1000 + len(order))
        else:
            order.append(float(r.kla_no_2008))
    n["order"] = order
    n["primary"] = n.how.isin(["taluk name", "manual"]).astype(int)
    n["taluk_id"] = n.taluk_id.astype(object)
    return n[["name", "taluk_id", "order", "primary", "reserved_2008"]]


def load_changes(path: Path | None = None) -> list:
    p = path or GEO / "changes.yaml"
    if not p.exists():
        return []
    return yamlcache.load(p) or []


def save_changes(changes: list, path: Path | None = None):
    p = path or GEO / "changes.yaml"
    head = "# Geography change log (see kerala_sim/politics/geography.py). Ordered; replayed by year.\n"
    p.write_text(head + yaml.safe_dump(changes, sort_keys=False, allow_unicode=True), encoding="utf-8")


def _mix_from_parents(t: pd.DataFrame, parents: dict) -> dict:
    w = {pid: t.loc[t.taluk_id == pid, "weight"].iloc[0] * f for pid, f in parents.items()}
    tot = sum(w.values()) or 1.0
    return {c: sum(t.loc[t.taluk_id == pid, c].iloc[0] * wi for pid, wi in w.items()) / tot for c in MIXCOLS}


def at(year: int, approved_only: bool = True, changes: list | None = None) -> Map:
    t = load_base()
    m = Map(year=year, taluks=t, names=load_names())
    for ch in sorted(changes if changes is not None else load_changes(), key=lambda c: c.get("year", 0)):
        if ch.get("year", 0) > year or (approved_only and not ch.get("approved", False)):
            continue
        apply_change(m, ch)
        m.applied.append(ch.get("id"))
    return m


def apply_change(m: Map, ch: dict):
    op, t = ch["op"], m.taluks
    if op == "taluk_new":
        parents = ch["parents"]
        mix = _mix_from_parents(t, parents)
        mix.update(ch.get("mix", {}))
        p0 = t[t.taluk_id == next(iter(parents))].iloc[0]
        new_w = 0.0
        for pid, f in parents.items():
            i = t.index[t.taluk_id == pid][0]
            new_w += t.at[i, "weight"] * f
            t.at[i, "weight"] *= (1 - f)
        row = {**p0.to_dict(), **mix, "taluk_id": ch["taluk_id"], "taluk": ch["name"], "weight": new_w,
               "division": ch.get("division", p0.division), "district_2011": ch.get("district", p0.district_2011)}
        m.taluks = pd.concat([t, pd.DataFrame([row])], ignore_index=True)
    elif op == "taluk_split":
        i = t.index[t.taluk_id == ch["taluk_id"]][0]
        p0 = t.loc[i].to_dict()
        rows = []
        for part in ch["into"]:
            r = {**p0, "taluk_id": part["taluk_id"], "taluk": part["name"], "weight": p0["weight"] * part["fraction"]}
            r.update(part.get("mix", {}))
            rows.append(r)
        m.taluks = pd.concat([t.drop(index=i), pd.DataFrame(rows)], ignore_index=True)
        m.names.loc[m.names.taluk_id == ch["taluk_id"], "taluk_id"] = ch["into"][0]["taluk_id"]
    elif op == "taluk_merge":
        sub = t[t.taluk_id.isin(ch["taluk_ids"])]
        w = sub.weight.to_numpy()
        row = {**sub.iloc[0].to_dict(), "taluk_id": ch["taluk_id"], "taluk": ch["name"], "weight": w.sum()}
        for c in MIXCOLS:
            row[c] = float((sub[c].to_numpy() * w).sum() / w.sum())
        m.taluks = pd.concat([t[~t.taluk_id.isin(ch["taluk_ids"])], pd.DataFrame([row])], ignore_index=True)
        m.names.loc[m.names.taluk_id.isin(ch["taluk_ids"]), "taluk_id"] = ch["taluk_id"]
    elif op == "taluk_rename":
        t.loc[t.taluk_id == ch["taluk_id"], "taluk"] = ch["name"]
    elif op == "taluk_transfer":
        if "division" in ch:
            t.loc[t.taluk_id == ch["taluk_id"], "division"] = ch["division"]
        if "district" in ch:
            t.loc[t.taluk_id == ch["taluk_id"], "district_2011"] = ch["district"]
    elif op == "district_new":
        t.loc[t.taluk_id.isin(ch["taluks"]), "district_2011"] = ch["district"]
    elif op == "district_rename":
        pass   # districts are numbered; names live in reports
    elif op == "territory_add":
        base = t[t.division == ch["division"]].iloc[0].to_dict()
        row = {**base, "taluk_id": ch["taluk_id"], "taluk": ch["name"], "division": ch["division"],
               "weight": ch["share_of_division"], "district_2011": ch.get("district", base["district_2011"]),
               "other_language": ch.get("other_language", "")}
        for c in MIXCOLS:
            row[c] = ch.get("mix", {}).get(c, base[c])
        m.taluks = pd.concat([t, pd.DataFrame([row])], ignore_index=True)
    elif op == "territory_remove":
        m.taluks = t[t.taluk_id != ch["taluk_id"]].reset_index(drop=True)
    elif op == "seats_total":
        m.seats_total = int(ch["seats"])
    elif op == "seats_reserved":
        m.reserved_sc = int(ch.get("sc", m.reserved_sc))
        m.reserved_st = int(ch.get("st", m.reserved_st))
    elif op == "constituency_rename":
        m.renames[ch["old"]] = ch["new"]
    elif op == "delimitation":
        m.delimit_years.append(ch["year"])
        m.delimit_rules = ch.get("rules", {})
        m.seat_file = ch.get("file")
    else:
        raise ValueError(f"unknown geography op {op}")
    # weights inside each division stay relative: renormalise
    m.taluks["weight"] = m.taluks.weight / m.taluks.groupby("division").weight.transform("sum")


def taluk_population(m: Map, div_pop: dict) -> pd.Series:
    return m.taluks.division.map(div_pop) * m.taluks.weight


def delimit(m: Map, div_pop: dict, seats: int | None = None, seed: int = 0, prev: pd.DataFrame | None = None,
            constituency_share: float = 1.0, kappa: float = 60.0, urban_factor: float = 1.0,
            div_seats: dict | None = None) -> pd.DataFrame:
    """Draw seats for map ``m`` given division populations.

    Seats go to (division, district) units by Sainte-Laguë; inside a unit, taluks (in census order, a rough proxy for
    contiguity) are cut like a cake into seats of equal population, so a seat may join the end of one taluk to the
    start of the next. Urban population fills each taluk's first seats (town seats). ``constituency_share`` < 1 (MMP)
    draws fewer, larger seats; ``urban_factor`` scales the 2011 urban shares to the year. ``div_seats`` fixes the seats
    of each division (e.g. the canon 1946 allocation) and apportions within divisions only."""
    rng = np.random.default_rng(seed)
    t = m.taluks.copy().reset_index(drop=True)
    t["pop"] = taluk_population(m, div_pop)
    t["urban"] = np.clip(t.urban * urban_factor, 0, 1)
    n = int(round((seats or m.seats_total) * constituency_share))
    t["unit"] = list(zip(t.division, t.district_2011))
    upop = t.groupby("unit")["pop"].sum().to_dict()
    if div_seats:
        alloc = {}
        for d, k in div_seats.items():
            alloc.update(systems.divisor({u: v for u, v in upop.items() if u[0] == d}, int(k)))
    else:
        alloc = systems.divisor(upop, n)
    names = m.names.copy()
    prev_names = set(prev.name) if prev is not None else set()
    used = set()
    rows = []
    for unit, k_seats in alloc.items():
        if k_seats == 0:      # a unit too small for a seat joins the largest unit of its division
            continue
        sub = t[t.unit == unit].assign(_k=t.taluk_id.astype(str)).sort_values("_k")
        q = upop[unit] / k_seats
        parts, cur, acc = [], [], 0.0
        for _, tr in sub.iterrows():
            left = tr["pop"]
            urb_left = tr["pop"] * tr["urban"]
            while left > 1e-6:
                take = min(left, q - acc)
                u_take = min(urb_left, take)
                cur.append((tr, take, u_take))
                urb_left -= u_take
                left -= take
                acc += take
                if acc >= q - 1e-6 and len(parts) < k_seats - 1:
                    parts.append(cur); cur, acc = [], 0.0
        if cur:
            parts.append(cur)
        # orphan units (0 seats) of the same division are folded into this unit's last seat
        for ou, ok in alloc.items():
            if ok == 0 and ou[0] == unit[0] and unit == max((u for u in alloc if u[0] == unit[0] and alloc[u] > 0),
                                                             key=lambda u: alloc[u]):
                for _, tr in t[t.unit == ou].iterrows():
                    parts[-1].append((tr, tr["pop"], tr["pop"] * tr["urban"]))
        for seat_parts in parts:
            pops = np.array([x[1] for x in seat_parts])
            tot = pops.sum()
            main = max(seat_parts, key=lambda x: x[1])[0]
            mix = {c: float(sum(x[0][c] * x[1] for x in seat_parts) / tot) for c in MIXCOLS}
            mix["urban"] = float(sum(x[2] for x in seat_parts) / tot)
            tids = [x[0].taluk_id for x in seat_parts]
            pool = names[names.taluk_id.isin(tids)].copy()
            pool["main"] = (pool.taluk_id == main.taluk_id).astype(int)
            pool["keep"] = pool.name.isin(prev_names).astype(int)
            pool = pool[~pool.name.isin(used)].sort_values(["keep", "main", "primary", "order"],
                                                          ascending=[False, False, False, True])
            if len(pool):
                nm = pool.name.iloc[0]
            else:
                base = str(main.taluk)
                nm = next((f"{base} {sfx}" for sfx in SUFFIX if f"{base} {sfx}" not in used), f"{base} {len(used)}")
            used.add(nm)
            order_key = float(names[names.taluk_id == main.taluk_id].order.min()) if (names.taluk_id == main.taluk_id).any() else 500.0
            base_v = np.array([mix["hindu"] - min(mix["sc"], mix["hindu"]), min(mix["sc"], mix["hindu"]), mix["muslim"],
                               mix["christian"], mix["other_rel"]])
            base_v = np.maximum(base_v, 1e-4)
            base_v /= base_v.sum()
            v = rng.dirichlet(base_v * kappa)       # local variation inside taluks (A-PO-E9)
            rows.append({"name": m.renames.get(nm, nm), "division": unit[0], "district_2011": int(unit[1]),
                         "taluks": ",".join(str(x) for x in dict.fromkeys(tids)), "taluk_main": str(main.taluk),
                         "population": float(tot), "urban": mix["urban"], "order": order_key + len(rows) / 1000,
                         "hindu": float(v[0] + v[1]), "sc": float(v[1]), "muslim": float(v[2]), "christian": float(v[3]),
                         "other_rel": float(v[4]), "literacy": mix["literacy"], "malayalam": mix["malayalam"],
                         "other_language": str(main.other_language or ""),
                         **{c: mix[c] for c in MIXCOLS if c.endswith(("_cl", "_al", "_hh", "_ot"))}})
    s = pd.DataFrame(rows).sort_values("order").reset_index(drop=True)
    s["seat"] = np.arange(1, len(s) + 1)
    s["reserved"] = ""
    k = 0
    for idx in s.sort_values("sc", ascending=False).index:
        if k >= m.reserved_sc:
            break
        s.at[idx, "reserved"] = "SC"
        k += 1
    return s.drop(columns="order")


def validate(m: Map, seats: pd.DataFrame | None = None, div_pop: dict | None = None, tolerance: float = 0.25) -> list:
    """Return a list of problems (empty = valid)."""
    out = []
    t = m.taluks
    if t.taluk_id.duplicated().any():
        out.append(f"duplicate taluk ids: {t.taluk_id[t.taluk_id.duplicated()].tolist()}")
    for d, g in t.groupby("division"):
        if abs(g.weight.sum() - 1) > 1e-6:
            out.append(f"weights of {d} sum to {g.weight.sum():.4f}")
    if (t.weight <= 0).any():
        out.append(f"non-positive weights: {t.taluk[t.weight <= 0].tolist()}")
    if seats is not None:
        if len(seats) != m.seats_total and not m.delimit_rules.get("constituency_share"):
            out.append(f"{len(seats)} seats but house size {m.seats_total}")
        q = seats.population.mean()
        dev = (seats.population / q - 1).abs()
        if (dev > tolerance).any():
            out.append(f"{int((dev > tolerance).sum())} seats deviate more than {tolerance:.0%} from the quota "
                       f"(max {dev.max():.0%}: {seats.name[dev.idxmax()]})")
        if (seats.reserved == "SC").sum() != m.reserved_sc:
            out.append(f"{(seats.reserved == 'SC').sum()} SC seats, {m.reserved_sc} required")
        if seats.name.duplicated().any():
            out.append(f"duplicate seat names: {seats.name[seats.name.duplicated()].tolist()}")
    return out
