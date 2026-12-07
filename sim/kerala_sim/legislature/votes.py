"""Divisions: party lines from the spatial model, whips, rebellions, abstentions, absences and walkouts.

* **Spatial utility** of a position x for a measure that moves the status quo q by s (weights w from the bill's
  issue tags, A-LG-V6):  u(x) = |x - q|_w - |x - (q + s)|_w.  Positive: the measure moves policy toward x.
* **Party line** (A-LG-V1): governing parties vote aye on government business. Other parties compare u(party) less
  an opposition reflex: aye above the band, no below it, abstain inside it. Money bills get three times the reflex
  (oppositions vote against supply). Independents have no line. A **private member's bill** gets the governing
  party's own spatial line (no whip to support it).
* **Members** (A-LG-V4, V5): a member's position mixes the party's and the member's seat-and-community position. A
  member whose own utility contradicts the line by d rebels with probability r0 x logistic((d - theta) / scale);
  rebels cross the floor with share ``cross`` and otherwise abstain. Ministers never rebel.
* **Attendance** (A-LG-V2): ordinary and major questions. Parties walking out are absent.
* **Ties**: the Speaker's casting vote goes against the motion (Speaker Denison's rule; the Kerala Speaker's casting
  vote of 1982 went against the no-confidence motion, RESEARCH.md section 2).
"""
from __future__ import annotations

import math

import numpy as np

from .bills import Bill, weights


def utility(x, q, s, w) -> float:
    x, q, s, w = (np.asarray(v, float) for v in (x, q, s, w))
    return float(math.sqrt((w * (x - q) ** 2).sum()) - math.sqrt((w * (x - q - s) ** 2).sum()))


def party_line(house, key: str, bill: Bill, sq, P: dict, government_motion: bool | None = None) -> str:
    """'aye' | 'no' | 'abstain' | 'free' (no line: independents)."""
    pa = house.parties.get(key)
    if pa is None or pa.get("pos") is None:
        return "free"
    gov_motion = bill.is_gov() if government_motion is None else government_motion
    if gov_motion and pa["gov"]:
        return "aye"
    w = weights(bill, P)
    u = utility(pa["pos"], sq, bill.vec(), w)
    if not pa["gov"] and gov_motion:
        u -= P["opposition_reflex"] * (3.0 if bill.is_money() else 1.0)
    thr = P["line_threshold"]
    return "aye" if u > thr else ("no" if u < -thr else "abstain")


def lines(house, bill: Bill, sq, P: dict, government_motion: bool | None = None) -> dict:
    return {k: party_line(house, k, bill, sq, P, government_motion) for k in house.parties}


def consensus_lines(house, bill: Bill, sq, P: dict, ln: dict) -> dict:
    """V3-323: the lines on a consensus bill. The opposition's reflex (aye above the band, no below it, plus the reflex against any government motion) is
    taken off: each opposition party's line is its own utility's, and a party that would only abstain votes aye. A party that really loses by the bill
    stays no; the governing parties keep their lines."""
    own = lines(house, bill, sq, P, government_motion=False)
    return {k: (v if (house.parties.get(k) or {}).get("gov") else ("aye" if own.get(k, v) in ("abstain", "aye") else own.get(k, v))) for k, v in ln.items()}


def _rebel_p(d: float, P: dict) -> float:
    r = P["rebel"]
    return r["r0"] / (1.0 + math.exp(-(d - r["theta"]) / r["scale"]))


def _strain_p(house, m, P: dict) -> float:
    """V3-432 (A33): the extra chance a Government backbencher revolts, by his community (`P['rebel_strain']`, set by core_v3.strain_core; absent or empty = 0)."""
    rs = P.get("rebel_strain")
    return float(rs.get(m.community, 0.0)) if rs and (house.parties.get(m.party) or {}).get("gov") else 0.0


def division(house, bill: Bill, sq, P: dict, rng, question: str, major: bool = False, walkouts=(),
             line_override: dict | None = None, government_motion: bool | None = None, consensus: bool = False) -> dict:
    """One division of the Assembly. Returns counts, a by-party table, the named rebels and the result. `consensus` (V3-323, Core v3 from 1962): a consensus
    bill draws the ayes of the parties whose line is to abstain (the opposition's reflex is not to oppose, so their members vote with the House)."""
    w = weights(bill, P)
    s = bill.vec()
    ln = lines(house, bill, sq, P, government_motion)
    if line_override:
        ln.update(line_override)
    if consensus:
        ln = consensus_lines(house, bill, sq, P, ln)
    att = P["attendance"]["major" if major else "ordinary"]
    tally = {"aye": 0, "no": 0, "abstain": 0, "absent": 0, "walkout": 0}
    by = {}
    rebels = []
    for m in house.voting():
        b = by.setdefault(m.party, {"aye": 0, "no": 0, "abstain": 0, "absent": 0, "walkout": 0})
        if m.party in walkouts:
            v = "walkout"
        elif rng.random() > att:
            v = "absent"
        else:
            line = ln.get(m.party, "free")
            u = utility(m.pos, sq, s, w)
            if line == "free":
                v = "aye" if u > P["line_threshold"] else ("no" if u < -P["line_threshold"] else "abstain")
            else:
                v = line
                d = (-u if line == "aye" else u) if line in ("aye", "no") else 0.0
                if line in ("aye", "no") and not m.minister and rng.random() < min(1.0, _rebel_p(d, P) + _strain_p(house, m, P)):
                    v = ("no" if line == "aye" else "aye") if rng.random() < P["rebel"]["cross"] else "abstain"
                    rebels.append({"pid": m.pid, "name": m.name, "party": m.party, "seat": m.seat,
                                   "community": m.community, "vote": v, "line": line})
        tally[v] += 1
        b[v] += 1
    casting = tally["aye"] == tally["no"]
    carried = tally["aye"] > tally["no"]          # a tie: the Speaker votes against the motion
    return {"question": question, "bill": bill.key, "ayes": tally["aye"], "noes": tally["no"],
            "abstentions": tally["abstain"], "absent": tally["absent"], "walkout": tally["walkout"],
            "by_party": by, "lines": ln, "rebels": rebels, "carried": bool(carried), "casting_vote": bool(casting)}


def expected_support(house, bill: Bill, sq, P: dict) -> float:
    """Expected share of ayes among ayes and noes (no draws), for the government's withdraw-or-press decision."""
    w = weights(bill, P)
    s = bill.vec()
    ln = lines(house, bill, sq, P)
    ay = no = 0.0
    for m in house.voting():
        line = ln.get(m.party, "free")
        u = utility(m.pos, sq, s, w)
        if line == "free":
            ay += u > 0
            no += u < 0
            continue
        if line == "abstain":
            continue
        d = -u if line == "aye" else u
        pr = 0.0 if m.minister else _rebel_p(d, P)
        stay = 1 - pr
        cross = pr * P["rebel"]["cross"]
        if line == "aye":
            ay += stay
            no += cross
        else:
            no += stay
            ay += cross
    return ay / max(ay + no, 1e-9)


def council_division(house, bill: Bill, sq, P: dict, rng, question: str, oppose_beyond: float | None = None, consensus: bool = False) -> dict:
    """The State Council: elected members follow their party's line; Crown nominees vote their own position. With `oppose_beyond`
    (the Senate's conventions, A-SN8), a member on a "no" line votes no only if the bill costs him more than that utility, else abstains."""
    w = weights(bill, P)
    s = bill.vec()
    ln = lines(house, bill, sq, P)
    if consensus:                                                       # V3-323: as in division()
        ln = consensus_lines(house, bill, sq, P, ln)
    tally = {"aye": 0, "no": 0, "abstain": 0, "absent": 0}
    by = {}
    for c in house.council:
        b = by.setdefault(c["party"], {"aye": 0, "no": 0, "abstain": 0, "absent": 0})
        if rng.random() > P["attendance"]["ordinary"]:
            v = "absent"
        else:
            line = ln.get(c["party"], "free")
            if c["party"] == "crown_nominee" and P["state_council"].get("nominees") == "government"                     and bill.is_gov() and float(bill.shift.get("crown", 0.0)) > -0.05:
                v = "aye"                                # appointed on the government's advice (Ceylon 1947)
            elif line == "no" and oppose_beyond is not None:
                v = "no" if utility(c["pos"], sq, s, w) < -oppose_beyond else "abstain"
            elif line in ("aye", "no", "abstain"):
                v = line
            else:
                u = utility(c["pos"], sq, s, w)
                v = "aye" if u > -0.01 else "no"
        tally[v] += 1
        b[v] += 1
    return {"question": question, "bill": bill.key, "ayes": tally["aye"], "noes": tally["no"],
            "abstentions": tally["abstain"], "absent": tally["absent"], "by_party": by,
            "carried": tally["aye"] > tally["no"]}


def describe(div: dict, house) -> str:
    """'carried 131-14 (2 abstentions; CPK walked out)'."""
    res = "carried" if div["carried"] else "lost"
    txt = f"{res} {div['ayes']}–{div['noes']}"
    extra = []
    if div.get("abstentions"):
        extra.append(f"{div['abstentions']} abstention{'s' if div['abstentions'] != 1 else ''}")
    wk = [house.short(k) for k, v in div.get("by_party", {}).items() if v.get("walkout")]
    if wk:
        extra.append(", ".join(wk) + " walked out")
    if div.get("casting_vote"):
        extra.append("the Speaker's casting vote for the motion, departing from Denison's rule" if div.get("casting_for")
                     else "the Speaker's casting vote against")
    if div.get("rebels"):
        names = [f"{r['name']} ({house.short(r['party'])}, {r['vote']})" for r in div["rebels"][:6]]
        more = len(div["rebels"]) - len(names)
        extra.append("rebels: " + "; ".join(names) + (f" and {more} more" if more > 0 else ""))
    return txt + (f" ({'; '.join(extra)})" if extra else "")
