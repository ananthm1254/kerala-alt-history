"""The Constituent Assembly's divisions on the contested clauses of the Constitution of Kerala (1950-51).

Not a full engine: each contested clause or amendment is put to the House of its month through the legislature
engine's ``votes.division`` (the spatial model, whips, rebels, attendance). Run once; the drafting history and the
text's provenance notes quote the results.

Assumptions (logged in sim/runs/LOG.md):
* A-CON2  Each clause is a bill whose shift on the six axes (A-LG-X9) is Claude's judgement, written below with the
          reason. For the eight approved questions the shift is the approved option's position less the status quo.
* A-CON3  The government whips against amendments to approved canon (the eight questions and the user's
          2026-11-01 outline answers); on every other amendment each party takes its own spatial line.
* A-CON4  The House of the month: the 1946 House (end of the 1950 run) to February 1951; the 1951 House (approved
          end-1951 World) from March 1951. Members' positions are those houses' saved positions.
* A-CON5  The final vote of 25 July 1951 (120-29) is canon and is not redrawn.

Usage:  PYTHONPATH=. ../.venv/Scripts/python periods/constitution_divisions.py
"""
from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from kerala_sim.legislature import params as LP
from kerala_sim.legislature.bills import Bill
from kerala_sim.legislature.house import House
from kerala_sim.legislature.votes import division, describe

ROOT = Path(__file__).resolve().parents[1]
RUN = "con-1950-1951-s1951"
SEED = 1951
HOUSES = {
    "old": ROOT / "runs/world-1947-08_1951-02-month-1950-s1950/world/legislature/legislature_state.json",
    "new": ROOT / "runs/world-1951-03_1951-12-month-1951-s1951/world_approved/legislature/legislature_state.json",
}
KSC, CPK, LISTS, ML = "kerala_state_congress", "communist_party", "community_lists", "muslim_league"

# id, month, article, question, mover party (None = the government), tags, shift, canon (True = the government
# whips against an amendment to approved canon, A-CON3), major, reason for the shift
CLAUSES = [
    ("C01", "1950-01", "3", "Art. 3(3), the admission of territory by law (for Mahé)", None, ["india"],
     {"india": 0.05}, False, False, "a door for Mahé without a claim on French India"),
    ("C02", "1950-01", "6", "Amendment (League): a neutral state emblem in place of the conch", ML, ["religion"],
     {"identity": -0.15, "crown": -0.05}, False, False, "the conch is Padmanabha's emblem"),
    ("C03", "1950-02", "7", "Amendment (CPK): Kerala a republic", CPK, ["crown"],
     {"crown": -0.78}, True, True, "the republic option (-0.6) less the status quo (0.18)"),
    ("C04", "1950-02", "15", "Art. 15, the written reserve powers", None, ["crown"],
     {"crown": 0.17}, False, True, "the codified option (0.35) less the status quo"),
    ("C05", "1950-02", "16", "Amendment (lists): a six-month suspensive veto", LISTS, ["crown"],
     {"crown": 0.25}, True, False, "O2 option (b)"),
    ("C06", "1950-01", "8", "Art. 8, the succession: the Travancore custom, a Rani failing a male heir, the Hindu faith",
     None, ["crown", "religion"], {"crown": 0.05, "identity": 0.1}, False, False, "custom written down"),
    ("C07", "1950-02", "20", "Amendment (CPK): the Civil List cut by a third", CPK, ["crown", "finance"],
     {"crown": -0.3, "econ": 0.2}, False, False, "a cut, not abolition"),
    ("C08", "1950-03", "31", "Amendment (lists): a constructive vote of no confidence (Basic Law Art. 67)", LISTS,
     ["general"], {"crown": 0.05, "social": -0.05}, True, False, "canon has ordinary no-confidence motions"),
    ("C09", "1950-03", "27", "Amendment (CPK): no more than fifteen ministers", CPK, ["corruption"],
     {"econ": 0.05, "social": 0.05}, False, False, "a small reform"),
    ("C10", "1950-04", "138", "Arts. 136-139, the 1947 language settlement entrenched", None, ["language"],
     {"identity": 0.15, "social": 0.05}, False, True, "the approved option less the status quo"),
    ("C11", "1950-04", "139", "Amendment (lists): regional autonomy for the Canara taluks", LISTS, ["language"],
     {"identity": -0.65, "social": 0.15}, True, True, "the autonomy option (-0.5) less the status quo"),
    ("C12", "1950-04", "137", "Art. 137, English for legislation and the courts as Parliament provides", None,
     ["language"], {"identity": -0.05}, False, False, "a concession to the courts and Canara"),
    ("C13", "1950-05", "99", "Amendment (CPK): no licence or security deposit for the press", CPK, ["general"],
     {"social": 0.1, "crown": -0.1}, False, False, "the memory of the 1910 Act"),
    ("C14", "1950-05", "101", "Amendment (CPK): a right to strike", CPK, ["wages"],
     {"econ": 0.3, "social": 0.1}, False, False, "organised labour's demand"),
    ("C15", "1950-06", "105", "Arts. 105-106, caste disability abolished; public temples open to all as of right",
     None, ["caste", "religion"], {"social": 0.1}, False, True, "writes 1936 into the Constitution"),
    ("C16", "1950-06", "84", "Arts. 84-85, reserved seats in proportion to population, lapsing after ten years unless "
     "renewed", None, ["caste"], {"social": 0.1}, False, True, "the approved option (O7 as changed)"),
    ("C17", "1950-06", "107", "Amendment (CPK): reserved posts and school places in the Constitution", CPK, ["caste"],
     {"social": 0.4, "econ": 0.3}, True, True, "the depressed-classes option less the status quo"),
    ("C18", "1950-06", "85", "Amendment (lists): strike out the ten-year limit", LISTS, ["caste"],
     {"social": 0.1}, True, False, "O7 as changed by the user"),
    ("C19", "1950-07", "111", "Amendment (lists): preventive detention in peacetime (India Art. 22)", LISTS,
     ["general", "defence"], {"crown": 0.3, "econ": -0.2}, True, True, "follows the approved emergency answer"),
    ("C20", "1950-08", "115", "Arts. 115-117, property with compensation fixed by law; land laws protected", None,
     ["land"], {"econ": 0.05}, False, True, "the approved option (econ 0.2) against the status quo"),
    ("C21", "1950-08", "115", "Amendment (CPK): no right to property; land to the tiller", CPK, ["land"],
     {"econ": 0.6}, True, True, "the land-to-the-tiller option less the status quo"),
    ("C22", "1950-08", "116", "Amendment (lists): full market compensation", LISTS, ["land"],
     {"econ": -0.6}, True, True, "the absolute-property option less the status quo"),
    ("C23", "1950-08", "128", "Amendment (Congress members): a directive for prohibition (India Art. 47)", KSC,
     ["general"], {"social": -0.05, "identity": 0.05}, False, False, "Gandhian members; a free vote"),
    ("C24", "1950-08", "129", "Amendment (Congress members): a directive to protect the cow (India Art. 48)", KSC,
     ["religion"], {"identity": 0.2, "social": -0.15}, False, False, "Hindu conservative members; a free vote"),
    ("C25", "1950-09", "145", "Arts. 144-146, a Supreme Court with judicial review", None, ["general"],
     {"crown": -0.05, "social": 0.05}, False, False, "O3 (a)"),
    ("C26", "1950-10", "120", "Art. 120, Hinduism the religion of the State; the State secular in government",
     None, ["religion", "crown"], {"identity": 0.2, "crown": 0.1, "social": -0.05}, False, True,
     "the user's O1: Norway 1814 Art. 2, Denmark 1849 s. 4"),
    ("C27", "1950-10", "120", "Amendment (CPK): strike out the religion of the State", CPK, ["religion"],
     {"identity": -0.2, "crown": -0.1, "social": 0.05}, True, True, "the reverse of C26"),
    ("C28", "1950-10", "123", "Arts. 122-124, aided schools regulated; minority schools protected", None,
     ["religion"], {"social": 0.15, "identity": 0.05}, False, True, "the approved option less the status quo"),
    ("C29", "1950-10", "123", "Amendment (lists): state aid to community schools guaranteed", LISTS, ["religion"],
     {"social": -0.35, "identity": -0.55}, True, True, "the protected-schools option less the status quo"),
    ("C30", "1950-11", "189", "Arts. 189-190, emergency on advice; the Assembly's approval within 30 days", None,
     ["general", "crown"], {"crown": 0.02, "econ": -0.2}, False, True, "the approved option less the status quo"),
    ("C31", "1950-11", "189", "Amendment (lists): broad emergency and detention powers", LISTS,
     ["general", "crown"], {"crown": 0.42, "econ": -0.5}, True, True, "the broad option less the status quo"),
    ("C32", "1951-01", "51", "Arts. 51-56, an elected Senate in place of the State Council", None, ["crown"],
     {"crown": -0.28, "social": 0.15}, False, True, "the senate option less the status quo"),
    ("C33", "1951-01", "51", "Amendment (lists): keep the State Council with a delaying power", LISTS, ["crown"],
     {"crown": 0.22, "social": -0.15}, True, True, "the council option less the status quo"),
    ("C34", "1951-03", "77", "Art. 77, the electoral system as the law provides; first past the post until then",
     None, ["general"], {"identity": 0.35, "social": -0.05}, False, True, "the approved option less the status quo"),
    ("C35", "1951-03", "77", "Amendment (CPK): German-style mixed-member proportional voting in the Constitution", CPK,
     ["general"], {"social": 0.25, "identity": -0.15}, True, True, "the MMP option less the status quo"),
    ("C36", "1950-06", "81", "Amendment (CPK): the vote at eighteen", CPK, ["general"],
     {"social": 0.15, "econ": 0.05}, True, False, "section 7: the 1946 age kept"),
    ("C37", "1951-05", "196", "Arts. 196-197, war by the Assembly's assent; foreign forces only by two-thirds", None,
     ["defence"], {"bloc": -0.1, "india": -0.02}, False, True, "O5 (a)"),
    ("C38", "1951-05", "197", "Amendment (CPK): armed neutrality binding in the Constitution", CPK, ["defence"],
     {"bloc": -0.4}, True, True, "O5 option (b)"),
    ("C39", "1951-06", "200", "Arts. 199-201, amendment by two-thirds and the Senate; a referendum for the entrenched "
     "articles", None, ["general", "crown"], {"crown": 0.05, "identity": 0.05}, False, True, "O4 (a)"),
    ("C40", "1951-06", "201", "Amendment (CPK): the monarchy taken off the entrenched list", CPK, ["crown"],
     {"crown": -0.3}, True, False, "O4 as approved"),
    ("C41", "1951-07", "Preamble", "Amendment (lists): the Preamble opens in the name of Sri Padmanabha", LISTS,
     ["religion", "crown"], {"identity": 0.3, "crown": 0.15}, True, False, "O1: no invocation"),
]


# The order of consideration (approved outline, section 4) and the canon monthly totals: articles adopted and
# amendments moved (month pages; December 1950 is not on its page and is implied by the 928 total). 115 amendments
# were adopted in all (the engine's constitution state).
def _r(a, b):
    return list(range(a, b + 1))


ORDER = [
    ("1949-12", [1], 4), ("1950-01", _r(2, 6) + _r(8, 14), 52), ("1950-02", [7] + _r(15, 24), 47), ("1950-03", _r(25, 36), 52),
    ("1950-04", _r(136, 143) + _r(89, 92), 52), ("1950-05", _r(93, 104), 52),
    ("1950-06", _r(105, 108) + _r(81, 87), 47), ("1950-07", _r(109, 114) + _r(144, 149), 52),
    ("1950-08", _r(115, 119) + _r(126, 132), 52), ("1950-09", _r(150, 160) + [133], 52),
    ("1950-10", _r(120, 125) + [134, 135] + _r(184, 186), 47),
    ("1950-11", _r(189, 194) + [187, 188] + _r(177, 180), 52), ("1950-12", _r(181, 183) + _r(161, 169), 52),
    ("1951-01", _r(37, 42) + _r(51, 56), 52), ("1951-02", _r(43, 50) + _r(170, 172), 47),
    ("1951-03", _r(77, 80) + [88] + _r(57, 63), 52), ("1951-04", _r(64, 75), 52),
    ("1951-05", [76] + _r(173, 176) + _r(195, 198) + [199, 200], 47), ("1951-06", [201, 202] + _r(203, 212), 52),
    ("1951-07", _r(213, 215), 13),
]
ADOPTED_TOTAL = 115
# articles that took a CPK or other amendment carried on a division (C09, C13): at least one adopted
MUST_ADOPT = {27: 1, 99: 1}


def allocate(out: list, rng) -> list:
    """Amendments moved and adopted per article: the monthly totals spread by weight (1, or 4 where a clause went
    to a division), with gamma noise; adopted amendments drawn over all articles in proportion to those moved."""
    contested = set()
    for o in out:
        a = o["article"]
        if a.isdigit():
            contested.add(int(a))
    rows = []
    for month, arts, moved in ORDER:
        w = np.array([(4.0 if a in contested else 1.0) * rng.gamma(2.0, 0.5) for a in arts])
        m = rng.multinomial(moved, w / w.sum())
        rows += [{"article": a, "month": month, "moved": int(k), "adopted": 0} for a, k in zip(arts, m)]
    n_amend = {}
    for o in out:                                     # each amendment put to a division was moved on its article
        if o["mover"] != "government" and o["article"].isdigit():
            n_amend[int(o["article"])] = n_amend.get(int(o["article"]), 0) + 1
    for r in rows:
        r["adopted"] = MUST_ADOPT.get(r["article"], 0)
        need = max(n_amend.get(r["article"], 0) + r["adopted"], r["adopted"])
        while r["moved"] < need:                      # take the shortfall from the month's largest article
            donor = max((x for x in rows if x["month"] == r["month"] and x is not r), key=lambda x: x["moved"])
            donor["moved"] -= 1
            r["moved"] += 1
    left = ADOPTED_TOTAL - sum(r["adopted"] for r in rows)
    lost = {a: n - MUST_ADOPT.get(a, 0) for a, n in n_amend.items()}      # amendments defeated on a division
    cap = np.array([max(r["moved"] - r["adopted"] - lost.get(r["article"], 0), 0) for r in rows], float)
    while left > 0:
        i = rng.choice(len(rows), p=cap / cap.sum())
        rows[i]["adopted"] += 1
        cap[i] -= 1
        left -= 1
    divs = {}
    for o in out:
        divs.setdefault(o["article"], []).append(o["id"])
    for r in rows:
        r["divisions"] = ",".join(divs.get(str(r["article"]), []))
    return sorted(rows, key=lambda r: r["article"])


def load_house(key: str) -> tuple[House, np.ndarray]:
    d = json.loads(HOUSES[key].read_text(encoding="utf-8"))
    return House.from_dict(d["house"]), np.asarray(d["sq"], float)


def main():
    P = LP.load()
    rng = np.random.default_rng(SEED)
    houses = {k: load_house(k) for k in HOUSES}
    out = []
    for cid, month, art, q, mover, tags, shift, canon, major, why in CLAUSES:
        hk = "old" if month < "1951-03" else "new"
        house, sq = houses[hk]
        kind = "constitutional" if mover is None else "private"
        bill = Bill(key=cid.lower(), title=q, kind=kind, tags=tags, shift=shift)
        override = None
        if mover is not None and canon:
            override = {g: "no" for g in house.gov}                      # A-CON3
        if mover is not None and mover in house.gov:                      # backbench amendment: a free vote
            override = dict(override or {}, **{mover: "free"})
        elif mover is not None:                                           # the mover's party votes for its amendment
            override = dict(override or {}, **{mover: "aye"})
        div = division(house, bill, sq, P, rng, q, major=major, line_override=override,
                       government_motion=(mover is None))
        res = describe(div, house)
        ok = (div["carried"] if mover is None else not div["carried"]) if canon or mover is None else None
        out.append({"id": cid, "month": month, "article": art, "question": q,
                    "mover": "government" if mover is None else house.parties[mover]["short"],
                    "house": hk, "canon_bound": canon, "major": major, "shift": shift, "reason": why,
                    "result": res, "carried": div["carried"], "ayes": div["ayes"], "noes": div["noes"],
                    "abstentions": div["abstentions"], "absent": div["absent"],
                    "by_party": {house.parties[k]["short"]: v for k, v in div["by_party"].items()},
                    "rebels": [{"name": r["name"], "party": house.parties[r["party"]]["short"], "seat": r["seat"],
                                "vote": r["vote"]} for r in div["rebels"]],
                    "consistent_with_canon": ok})
    rdir = ROOT / "runs" / RUN
    rdir.mkdir(parents=True, exist_ok=True)
    (rdir / "divisions.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    lines = [f"# {RUN}: divisions on the contested clauses", "",
             "| Id | Month | Art. | Question | Mover | House | Result | Rebels | Canon |", "|---|---|---|---|---|---|---|---|---|"]
    for o in out:
        rb = "; ".join(f"{r['name']} ({r['party']}, {r['vote']})" for r in o["rebels"]) or "—"
        ck = {True: "ok", False: "**CONFLICT**", None: "free"}[o["consistent_with_canon"]]
        lines.append(f"| {o['id']} | {o['month']} | {o['article']} | {o['question']} | {o['mover']} | {o['house']} | "
                     f"{o['result']} | {rb} | {ck} |")
    (rdir / "divisions.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    rows = allocate(out, rng)
    assert len(rows) == 215 and sorted(r["article"] for r in rows) == list(range(1, 216))
    csv = ["article,month,moved,adopted,divisions"] + [
        f"{r['article']},{r['month']},{r['moved']},{r['adopted']},{r['divisions']}" for r in rows]
    (rdir / "articles.csv").write_text("\n".join(csv) + "\n", encoding="utf-8")
    print(f"articles: moved {sum(r['moved'] for r in rows)}, adopted {sum(r['adopted'] for r in rows)}")


if __name__ == "__main__":
    main()
