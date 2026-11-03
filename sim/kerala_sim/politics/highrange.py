"""The high-range settlement (D3), its exposure (D3x), the minority practice gap (D4, A-RG14) and the Liberation Day (D1). T-0087 items 4-7.

HIDDEN items (the user's direction, 2026-11-03): the settlement's bias, its exposure hazard and the practice gap never appear in an indicator, a digest or a page
unless an exposure is drawn. What shows is the scheme's public face (the builds engine: colonies, acres, families) and the effects (the seats' language shares, the
grievances, the vote). State is ``pw.highrange`` (None before the first month it acts; saved only when set, like ``pw.covert``).

* Settlement (from 1954-08): settler families arrive at the approved pace (kits/first_plan.families_in). Their adults go into the Malayalam cell of the Devikulam and
  Peerumade seats (class ``tenant``, the smallholder cell) and are taken from the Malayalam cells of the midland Travancore seats, pro rata to their electorate, with the
  communities of the places they leave (A-HR1, A-HR3). The seats' Malayalam share is recomputed; the Tamil movement's target population is the live other-language
  cell, so it shrinks with it.
* Exposure: a monthly draw from a yearly hazard (base 0.05) that rises with the TTNC's organisation, the CPK's interest and the settled scale (A-HX1). On exposure the flag
  is unhidden: a language and India grievance on the Tamil cells, the TTNC's organisation and radicalism rise, a public event, and two proposals for the user
  (the public response and an Assembly inquiry).
* Practice gap (from 1954-01): posts for Tamil, Kannada and Tulu speakers at 0.85 of parity, a floor on their language grievance, slower pattas in the high ranges. Constant
  inputs that the grievances relax toward (as A-RG7), so they cannot accumulate.
* Liberation Day (August 1954, the TTNC's call for mass action): the police response is drawn among dispersal, a lathi charge and a firing with deaths, weighted by police
  restraint (P3) and the movement's radicalism (A-RG15); the outcome is a proposal for the user.
"""
from __future__ import annotations

import numpy as np

from ..world.kits import first_plan as fp

TTNC_MOVEMENT = "tamil_taluk"


def cfg() -> dict:
    return fp.cfg()


def active(label: str) -> bool:
    return label >= cfg()["active_from"]


def state(pw) -> dict:
    if getattr(pw, "highrange", None) is None:
        pw.highrange = {"settled": {}, "adults": {}, "exposed": None, "liberation": None, "removed_from": 0.0}
    return pw.highrange


def gap_events(label: str, c: dict | None = None) -> list[dict]:
    """The practice gap as constant inputs (D4, A-RG14): nothing visible; the effects reach the grievances and so the movements and the vote."""
    c = c or cfg()
    if label < c["active_from"]:
        return []
    g = c["practice_gap"]
    short = 1.0 - float(g["posts_parity"])
    other = {"language": ["other"], "division": list(g["divisions"])}
    return [
        {"grievance": {"jobs": float(g["jobs_grievance_per_shortfall"]) * short}, "target": dict(other)},
        {"grievance": {"language": float(g["language_floor"])}, "target": dict(other)},
        {"grievance": {"land": float(g["patta_land_grievance"])}, "target": {"language": ["other"], "seats": list(g["patta_seats"])}},
    ]


def _settle(pw, tick, families: float, c: dict) -> None:
    h = c["high_range"]
    st = state(pw)
    seats = pw.E.seats
    names = np.array(list(seats["name"]))
    W = pw.E.W
    adults = families * float(h["persons_per_family"]) * float(h["adults_share"])
    if adults <= 0:
        return
    dest = {n: float(sh) for n, sh in h["seats"].items()}
    dest_idx = {n: int(np.where(names == n)[0][0]) for n in dest}
    ttnc_seats = set(__import__("kerala_sim.politics.regional", fromlist=["cfg"]).cfg()["movements"]["tamil_taluk"]["seats"])
    # origin: the Malayalam cells of Travancore seats that are Malayalam-majority and not among the TTNC's seats (the midland divisions)
    mal = np.array(seats["malayalam"], float)
    origin = [s for s in range(len(names)) if int(pw.E.div[s]) == 0 and mal[s] >= 0.9 and names[s] not in ttnc_seats]
    cell = np.array([W[s, :, :, 0].sum() for s in origin])
    take = adults * cell / cell.sum()
    removed = np.zeros(W.shape[1])                                  # by community
    for s, t in zip(origin, take):
        f = t / max(W[s, :, :, 0].sum(), 1e-9)
        removed += W[s, :, :, 0].sum(axis=1) * f
        W[s, :, :, 0] *= (1.0 - f)
    k = list(__import__("kerala_sim.politics.params", fromlist=["CLASSES"]).CLASSES).index(h["settler_class"])
    mix = removed / max(removed.sum(), 1e-12)
    for n, sh in dest.items():
        s = dest_idx[n]
        W[s, :, k, 0] += adults * sh * mix
        tot = W[s].sum()
        seats.at[s, "malayalam"] = float(W[s, :, :, 0].sum() / tot)
        st["settled"][n] = st["settled"].get(n, 0.0) + families * sh
        st["adults"][n] = st["adults"].get(n, 0.0) + adults * sh
    st["removed_from"] += float(removed.sum())


def _exposure_probability(pw, st: dict, c: dict) -> float:
    m = next((x for x in pw.movements if x.key == TTNC_MOVEMENT), None)
    org = m.org if m is not None else 0.0
    try:
        cpk = float(pw.intention().get("communist_party", 0.2))
    except Exception:
        cpk = 0.2
    fam = sum(st["settled"].values())
    return fp.exposure_probability(fp.exposure_multiplier(org, cpk, fam, c), c)


def step(pw, tick, rng, c: dict | None = None) -> dict:
    """The month's hidden and drawn items. Returns {"events": [public event texts], "news": [news items for the politics engine], "draws": [...], "proposals": already on pw}."""
    c = c or cfg()
    out = {"events": [], "news": [], "draws": []}
    if not active(tick.label):
        return out
    st = state(pw)
    h = c["high_range"]
    mov = next((x for x in pw.movements if x.key == TTNC_MOVEMENT), None)

    # 1. the settlement
    fam = fp.families_in(tick.label, c)
    if fam > 0:
        _settle(pw, tick, fam, c)

    # 2. the exposure hazard (only while hidden and after the scheme has begun)
    if st["exposed"] is None and tick.label >= h["from"] and mov is not None:
        p = _exposure_probability(pw, st, c)
        u = float(rng.random())
        if u < p:
            st["exposed"] = tick.label
            ex = h["on_exposure"]
            mov.org = float(min(1.0, mov.org + float(ex["ttnc_org_gain"])))
            mov.radicalism = float(min(1.0, mov.radicalism + float(ex["ttnc_radicalism_gain"])))
            out["news"].append({"source": f"highrange_exposed:{tick.label}", "left": int(ex["news_months"]),
                                "event": {"grievance": {"language": float(ex["language_grievance"]), "india": float(ex["india_grievance"])}, "approval": float(ex["approval"]),
                                          "target": {"language": ["other"], "division": ["travancore"]}}})
            fams = int(sum(st["settled"].values()))
            out["events"].append(f"Documents and questions in the Assembly show that the High Range Colonisation Scheme's allotments and sites favoured Malayali settlers "
                                 f"over the Tamil estate workers of Devikulam and Peerumade ({fams:,} families settled so far). Madras and Delhi protest; the TTNC demands an inquiry.")
            pw.propose("highrange_exposed", tick.year, round(p, 4),
                       "The High Range Colonisation Scheme's bias towards Malayali settlers is exposed. Decide the Government's response: (a) defend the scheme as open to all; "
                       "(b) reopen the allotments with a quota for Tamil workers; (c) halt the scheme.",
                       {"movement": TTNC_MOVEMENT, "label": tick.label, "families": fams})
            pw.propose("assembly_inquiry", tick.year, round(p, 4),
                       "The Opposition and the TTNC demand an Assembly inquiry into the High Range Colonisation Scheme: (a) grant a committee of the House; (b) refuse.",
                       {"movement": TTNC_MOVEMENT, "label": tick.label})
            out["draws"].append({"kind": "highrange", "p": round(p, 4), "outcome": "exposed", "text": "the scheme's bias is exposed", "label": tick.label})

    # 3. the Liberation Day
    ld = c["liberation_day"]
    if tick.label == ld["month"] and st["liberation"] is None and mov is not None:
        mov.org = float(min(1.0, mov.org + float(ld["org_gain"])))
        w = fp.police_weights(fp.police_restraint(), mov.radicalism, c)
        u = float(rng.random())
        outcome = fp.draw_outcome(w, u)
        deaths = 0
        if outcome == "firing":
            deaths = int(rng.integers(int(ld["deaths"]["low"]), int(ld["deaths"]["high"]) + 1)) if hasattr(rng, "integers") else int(ld["deaths"]["low"])
        mov.repression = max(mov.repression, float(ld["repression"][outcome]))
        n = ld["news"][outcome]
        ev = {"grievance": {"language": float(n["language"])}, "target": {"language": ["other"], "division": ["travancore"]}}
        if "approval" in n:
            ev["approval"] = float(n["approval"])
        out["news"].append({"source": f"liberation_day:{tick.label}", "left": int(n["months"]), "event": ev})
        st["liberation"] = {"label": tick.label, "outcome": outcome, "deaths": deaths, "weights": {k: round(v, 4) for k, v in w.items()}}
        text = {"dispersal": "The TTNC's Liberation Day mass action passes without force: the police disperse the crowds.",
                "lathi_charge": "The TTNC's Liberation Day mass action meets a police lathi charge in the Tamil taluks; many are hurt and arrested.",
                "firing": f"The TTNC's Liberation Day mass action ends in a police firing in the Tamil taluks; {deaths} die."}[outcome]
        out["events"].append(text)
        out["draws"].append({"kind": "liberation_day", "p": round(w[outcome], 4), "outcome": outcome, "text": text, "label": tick.label, "deaths": deaths})
        pw.propose("liberation_day", tick.year, round(w[outcome], 4),
                   f"Liberation Day, {tick.label}: {outcome.replace('_', ' ')}" + (f", {deaths} dead" if deaths else "") + ". Decide the Government's response to the TTNC "
                   "(an inquiry, talks on language rights, or none).", {"movement": TTNC_MOVEMENT, "label": tick.label, "outcome": outcome, "deaths": deaths})
    return out
