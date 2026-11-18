"""Party leaders with charisma, and the boom-inequality grievance (T-0079 item 1, J1). Off before ``active_from``.

* **Boom gap.** Each month the retained windfall of the export boom (the part of the price gain the duty leaves with firms, read from
  the commodities engine) is set over the plantation sector's wage bill (econ_m; A-J1a); wage growth and ration-price growth over the last 12 months
  are subtracted. The result, 0..cap, is the ``boom_gap`` input to sentiment (``boom_hurts``): workers, tenants and smallholders feel it
  as wages and land grievance (A-J1a..d). The stock starts loaded from the 1951 months of the commodities engine.
* **Leaders.** Each party has a head with a charisma score (0..1). Charisma adds ``beta_char x charisma x class grievance`` to the
  party's vote utility and multiplies the Bass imitation term of the movements the party endorses (A-J1e, A-J1f). A head leaves by
  death (the registry's age tables, A-PO-C1), by ouster after a defeat (A-J1g) or to a rising rival (A-J1h); a new head is the named
  rival or a drawn person with charisma ~ Beta (A-J1i).
State is ``pw.leaders`` and ``pw.boom``, both None (and not saved) until the activation month.
"""
from __future__ import annotations

from functools import lru_cache

import numpy as np
import yaml

from .. import paths
from . import candidates as cand
from kerala_sim import yamlcache

PATH = paths.SIM / "params" / "leaders.yaml"


@lru_cache(maxsize=1)
def cfg() -> dict:
    return dict(yamlcache.load(PATH)["values"])


def active(label: str) -> bool:
    return label >= cfg()["active_from"]


# ------------------------------------------------------------------------------------------------ boom gap
def gap_value(boom: dict, c: dict | None = None) -> float:
    """Retained windfall / wage bill (12-month sums) less wage growth and ration-price growth over the year, clipped to 0..cap."""
    c = c or cfg()["gap"]
    n = c["window_months"]
    ret, wage, ration = boom["retained"], boom["wage"], boom["ration"]
    w12 = sum(wage[-n:])
    if w12 <= 0:
        return 0.0
    share = sum(ret[-n:]) / w12
    wprev = sum(wage[-2 * n:-n]) if len(wage) >= 2 * n else w12
    wage_growth = max(0.0, w12 / max(wprev, 1e-9) - 1.0)
    r_now, r_prev = ration[-1], ration[0]
    ration_growth = max(0.0, r_now / r_prev - 1.0) if r_prev else 0.0
    return float(np.clip(share - wage_growth - ration_growth, 0.0, c["cap"]))


def boom_push(boom: dict, retained: float, wage: float | None, ration: float | None) -> float:
    """Append one month (retained windfall and produce wage bill in lakh, ration issue price) and return the gap."""
    n = 2 * cfg()["gap"]["window_months"]
    if wage and not boom.get("wage_fill"):
        boom["wage_fill"] = float(wage)                    # wages flat through the pre-activation months (A-J1d, weak)
        boom["wage"] = [boom["wage_fill"]] * len(boom["wage"])
    w = float(wage) if wage else float(boom.get("wage_fill") or 0.0)
    boom["retained"] = (boom["retained"] + [float(retained)])[-n:]
    boom["wage"] = (boom["wage"] + [w])[-n:]
    boom["ration"] = (boom["ration"] + [float(ration or 0.0)])[-n:]
    boom["gap"] = gap_value(boom)
    return boom["gap"]


def boom_start(history_retained: list, ration: float | None) -> dict:
    """The loaded state at activation: the last 12 months of retained windfall before it, wages and ration price flat."""
    n = cfg()["gap"]["window_months"]
    r = [float(x) for x in history_retained][-n:]
    return {"retained": r, "wage": [0.0] * len(r), "ration": [float(ration or 0.0)] * len(r), "wage_fill": None, "gap": 0.0}


# ------------------------------------------------------------------------------------------------ bust distress (A-J1l..n)
def bust_push(boom: dict, export_wage: float | None) -> float:
    """Append one month of the export sectors' wage bill (plantations, coir, cashew; Rs lakh) and return the distress: the year-on-year fall of the
    trailing `avg_months` mean, 0..cap. Months before the first observation are filled flat, so nothing shows until a real fall."""
    c = cfg()["bust"]
    b = boom.setdefault("bust", {"wage": [], "distress": 0.0})
    n = c["lag_months"] + c["avg_months"]
    if export_wage is None:
        return float(b["distress"])
    w = float(export_wage)
    if not b["wage"]:
        b["wage"] = [w] * n
    b["wage"] = (b["wage"] + [w])[-n:]
    now = sum(b["wage"][-c["avg_months"]:]) / c["avg_months"]
    then = sum(b["wage"][:c["avg_months"]]) / c["avg_months"]
    b["distress"] = float(np.clip(1.0 - now / then, 0.0, c["cap"])) if then > 0 else 0.0
    return b["distress"]


def preload(pw, gap: float) -> None:
    """Set the grievance stocks to what a year of this gap would have built (A-J1d)."""
    from .sentiment import boom_hurts
    a = 1 - np.exp(-pw.P["griev_decay"] * cfg()["gap"]["preload_years"])
    for iss, h in boom_hurts(pw, gap).items():
        pw.griev[iss] = pw.griev[iss] + a * h


# ------------------------------------------------------------------------------------------------ leaders
def init(pw) -> dict:
    """Leaders at the activation month from the yaml; charisma is written onto the parties."""
    L = {}
    for key, d in cfg()["leaders"].items():
        if not any(p.key == key for p in pw.parties):
            continue
        L[key] = {"head": dict(d["head"]), "rivals": [dict(r) for r in d.get("rivals", [])],
                  "secretary": dict(d["secretary"]) if d.get("secretary") else None, "since": "1952", "log": []}
    pw.leaders = L
    sync(pw)
    return L


def sync(pw) -> None:
    """Write each head's charisma and name onto the Party (what vote and movements read)."""
    for p in pw.parties:
        d = (pw.leaders or {}).get(p.key)
        p.charisma = float(d["head"]["charisma"]) if d else 0.0
        if d and d["head"].get("name"):
            p.leader = d["head"]["name"]


def _reg_row(pw, pid):
    if not pid or not len(pw.reg):
        return None
    r = pw.reg[pw.reg.pid == pid]
    return r.iloc[0] if len(r) else None


def _gone(pw, person: dict) -> bool:
    r = _reg_row(pw, person.get("pid"))
    return r is not None and str(r.status).startswith(("died", "retired"))


def _succeed(pw, party_key: str, why: str, year: int, rng) -> dict:
    d = pw.leaders[party_key]
    old = d["head"]
    c = cfg()
    if d["rivals"]:
        d["rivals"].sort(key=lambda r: -r["charisma"])
        new = d["rivals"].pop(0)
    else:
        p = pw.party(party_key)
        comm = ["savarna", "avarna", "bonded", "christian", "muslim"][int(np.argmax(p.tie))] if np.any(p.tie) else "savarna"
        person = cand.new_person(pw.reg, rng, comm, party_key, year)
        pw.reg = pw.reg.copy()
        pw.reg.loc[len(pw.reg)] = {k: person.get(k, "") for k in pw.reg.columns}
        ch = float(rng.beta(c["new_charisma"]["a"], c["new_charisma"]["b"]))
        new = {"name": person["name"], "pid": person["pid"], "born": person["born"], "charisma": round(ch, 3), "role": "elected leader"}
    d["head"], d["since"] = new, str(year)
    ev = {"party": party_key, "year": year, "why": why, "old": old.get("name") or "(unnamed)", "new": new.get("name") or "(unnamed)",
          "charisma": [round(old["charisma"], 3), round(new["charisma"], 3)]}
    d["log"].append(ev)
    sync(pw)
    return ev


def step_month(pw, year: int, rng) -> list:
    """Monthly: death or retirement of a head (the registry's status; or an own Gompertz draw when the registry has no birth year),
    and a rising rival (A-J1h). Returns the leader-change events."""
    out = []
    if not pw.leaders:
        return out
    c = cfg()
    reader = getattr(pw, "role_reader", None)         # T-0110: the entity registry's holder of the party-head office, read by role id (None before 1956-01)
    for key in sorted(pw.leaders):
        d = pw.leaders[key]
        head = d["head"]
        gone = _gone(pw, head)
        holder = reader(key) if reader is not None else None
        if holder and holder.get("pid") != head.get("pid") and (gone or not head.get("pid")):
            new = dict(holder)
            new["charisma"] = head["charisma"] if holder.get("charisma") is None else holder["charisma"]      # the registry names the head; the party keeps its charisma (names, not quantities)
            d["head"], d["since"] = new, str(year)
            ev = {"party": key, "year": year, "why": "named by the registry (appointment rule)", "old": head.get("name") or "(unnamed)",
                  "new": new.get("name") or "(unnamed)", "charisma": [round(head["charisma"], 3), round(new["charisma"], 3)]}
            d["log"].append(ev)
            out.append(ev)
            sync(pw)
            continue
        if not gone and head.get("born"):
            r = _reg_row(pw, head.get("pid"))
            real = bool(head.get("real")) or (r is not None and str(r.real).strip().lower() in ("true", "1"))
            # A-J1i (2026-11-03): a real person keeps his real death date (MONTHLY §9 item 6, the default); only a ◆ head without a
            # registry birth year gets the life-table draw. A real head leaves by the registry (his real death), ouster or a rival.
            if not real and (r is None or str(r.born).strip() in ("", "None")):
                gone = rng.random() < 1 - (1 - cand.death_prob(year - int(head["born"]))) ** (1 / 12)
        if gone:
            out.append(_succeed(pw, key, "death or retirement", year, rng))
            continue
        d["rivals"] = [r for r in d["rivals"] if not _gone(pw, r)]
        if d["rivals"]:
            best = max(d["rivals"], key=lambda r: r["charisma"])
            h = c["rival_h"] * max(0.0, best["charisma"] - head["charisma"] + c["rival_margin"])
            if rng.random() < 1 - (1 - min(h, 0.9)) ** (1 / 12):
                d["rivals"] = [r for r in d["rivals"] if r is not best]
                d["head"], d["since"] = best, str(year)
                ev = {"party": key, "year": year, "why": "a rising rival", "old": head.get("name") or "(unnamed)",
                      "new": best.get("name") or "(unnamed)", "charisma": [round(head["charisma"], 3), round(best["charisma"], 3)]}
                d["log"].append(ev)
                out.append(ev)
                sync(pw)
    return out


def on_election(pw, seats_before: dict, seats_after: dict, year: int, rng) -> list:
    """After a general election, a party that lost seats and is out of office may oust its head (A-J1g)."""
    out = []
    if not pw.leaders:
        return out
    c = cfg()
    for key in sorted(pw.leaders):
        p = pw.party(key)
        before, after = seats_before.get(key, 0), seats_after.get(key, 0)
        if not p.active or p.in_gov or after >= before or before <= 0:   # a dissolved party (lists, 1956) has no head to oust
            continue
        h = min(0.9, c["ouster_base"] + c["ouster_k"] * (before - after) / before)
        if rng.random() < h:
            out.append(_succeed(pw, key, "ouster after a defeat", year, rng))
    return out


def rival_growth(pw, dt: float) -> None:
    """A rival's charisma drifts up slowly (A-J1j)."""
    if not pw.leaders:
        return
    g = cfg()["rival_gain"] * dt
    for d in pw.leaders.values():
        for r in d["rivals"]:
            r["charisma"] = round(min(0.95, r["charisma"] + g), 4)
