"""The campaign period (T-0111 step 3, A-PO-S1b, A-PO-K1..K5), from 1956.

* ``window(label, election_label)``: the campaign window = the ``campaign_months`` months before the election month plus the election month.
* News that **starts** inside the window counts ``campaign_news_mult`` times in the sentiment step's approval part and salience effect (the engine
  tags each news item with its start month and passes the multiplier as ``mult`` on the event dict).
* ``draw_events``: drawn campaign events (scandal, gaffe, communal incident, strike, a community body's endorsement, a notable's defection), each a news item.
* ``momentum``: at the vote each party's national error shifts by ``momentum_k`` x the change in its expected national share over the last month.
* ``sigma_for``: the national and division error scales for an election from 1956 (reduced so the total spread is the old fitted one, A-PO-K5).
"""
from __future__ import annotations

import numpy as np
import yaml

from ..paths import SIM
from .params import DIVS
from kerala_sim import yamlcache

PATH = SIM / "params" / "politics_campaign.yaml"
_CFG: dict | None = None


def cfg() -> dict:
    global _CFG
    if _CFG is None:
        _CFG = yamlcache.load(PATH) or {}
    return _CFG


def _idx(label: str) -> int:
    return int(label[:4]) * 12 + int(label[5:7]) - 1


def window(label: str, election_label: str | None, c: dict | None = None) -> bool:
    """True when ``label`` is inside the campaign window of the election held in ``election_label`` (from `from_year`)."""
    c = c or cfg()
    if not election_label or not label[:4].isdigit() or int(election_label[:4]) < int(c["from_year"]):     # gated on the election's year, not the month (T-0111 7b)
        return False
    return _idx(election_label) - int(c["campaign_months"]) <= _idx(label) <= _idx(election_label)


def sigma_for(year: int, P: dict) -> tuple[float, float]:
    """(sigma_nat, sigma_div) for an election in ``year``: the fitted values before `from_year`, the campaign-adjusted ones from it."""
    c = cfg()
    if year < c["from_year"]:
        return P["sigma_nat"], P["sigma_div"]
    return float(c["sigma"]["nat"]), float(c["sigma"]["div"])


def momentum(prev: dict | None, now: dict, c: dict | None = None) -> dict:
    """{party: momentum_k x (share now - share a month ago)}; {} when there is no previous month."""
    c = c or cfg()
    if not prev:
        return {}
    return {k: float(c["momentum_k"]) * (v - prev.get(k, v)) for k, v in now.items()}


def kick(pw, event: dict, mult: float = 1.0, c: dict | None = None) -> None:
    """A-PO-K6: a campaign event's approval effect also lands at once as a transient shift of the approval the vote reads (``pw.camp_G``, (S,C,K,L)):
    kick_gain x approval x mult on the event's target cells. The slow approval of the sentiment step (A-PO-S1) is unchanged; the transient fades with
    time constant ``kick_tau`` (``decay``)."""
    c = c or cfg()
    if "approval" not in event:
        return
    from . import sentiment
    if getattr(pw, "camp_G", None) is None:
        pw.camp_G = np.zeros_like(pw.G)
    pw.camp_G = pw.camp_G + float(c["kick_gain"]) * float(event["approval"]) * mult * sentiment.filt(pw, event.get("target"))


def decay(pw, dt: float, c: dict | None = None) -> None:
    """The transient fades: camp_G x exp(-dt / kick_tau); dropped when negligible."""
    if getattr(pw, "camp_G", None) is None:
        return
    c = c or cfg()
    pw.camp_G = pw.camp_G * float(np.exp(-dt / float(c["kick_tau"])))
    if float(np.abs(pw.camp_G).max()) < 1e-6:
        pw.camp_G = None


def _pick_party(pw, who: str, rng, intention: dict) -> str | None:
    gov = [k for k in pw.gov.get("parties", []) if k in intention]
    opp = sorted((k for k in intention if k not in gov and pw.party(k).pos is not None), key=lambda k: -intention[k])
    if who == "gov":
        return gov[0] if gov else None
    if who == "opp":
        return opp[0] if opp else None
    pool = [k for k, v in intention.items() if v >= 0.05 and pw.party(k).pos is not None]
    return pool[int(rng.integers(len(pool)))] if pool else None


def draw_events(pw, label: str, rng, intention: dict, c: dict | None = None) -> list[dict]:
    """The events drawn this window month: [{id, kind, party, p, text, months, event}] where ``event`` is a news event dict (approval, grievance,
    salience, target). A party's own scandal or gaffe cuts the government's approval if it governs and lifts it a little if it does not (the
    news path acts on the government's approval, grievances and salience: an opposition party's trouble helps the government, targeted at the
    opposition's communities)."""
    c = c or cfg()
    out = []
    names = {p.key: p.name for p in pw.parties}

    def party_event(kind: str, spec: dict, sign: float = 1.0) -> dict | None:
        pk = _pick_party(pw, spec.get("who", "any"), rng, intention)
        if pk is None:
            return None
        size = float(spec["size"]) * sign
        in_gov = pw.party(pk).in_gov
        tie = pw.party(pk).tie
        comms = [cm for cm, t in zip(("savarna", "avarna", "bonded", "christian", "muslim"), tie) if t > 0.2]
        if in_gov:
            ev = {"approval": -size}
            if kind == "scandal":
                ev["grievance"] = {"corruption": 2 * size}
        else:
            ev = {"approval": 0.4 * size}
            if comms:
                ev["target"] = {"community": comms}
        return {"party": pk, "event": ev, "text": spec["text"].format(party=names.get(pk, pk))}

    for kind in ("scandal", "gaffe", "defection"):
        spec = c["events"][kind]
        if rng.random() < float(spec["p"]):
            r = party_event(kind, spec)
            if r:
                out.append({"kind": kind, "p": float(spec["p"]), "months": int(spec["months"]), **r})
    spec = c["events"]["communal_incident"]
    if rng.random() < float(spec["p"]):
        div = ["travancore", "cochin", "malabar", "canara"][int(rng.integers(0, 4))]
        comms = list(spec["communities"])
        out.append({"kind": "communal_incident", "p": float(spec["p"]), "months": int(spec["months"]), "party": None,
                    "event": {"grievance": {"religion": float(spec["size"])}, "salience": {"identity": 0.03}, "approval": float(spec.get("approval", 0.0)),
                              "target": {"community": comms, "division": [div]}},
                    "text": spec["text"].format(division=div.title())})
    spec = c["events"]["strike"]
    if rng.random() < float(spec["p"]):
        out.append({"kind": "strike", "p": float(spec["p"]), "months": int(spec["months"]), "party": None,
                    "event": {"grievance": {"wages": float(spec["size"])}, "approval": -0.01, "target": {"class": ["worker", "labourer"]}},
                    "text": spec["text"]})
    spec = c["events"]["endorsement"]
    gov = [k for k in pw.gov.get("parties", []) if k in intention]
    opp = sorted((k for k in intention if k not in gov and pw.party(k).pos is not None), key=lambda k: -intention[k])
    for bk, body in spec["bodies"].items():
        if rng.random() >= float(spec["p"]):
            continue
        if body.get("effect") == "language":
            out.append({"kind": "endorsement", "p": float(spec["p"]), "months": int(spec["months"]), "party": None, "body": bk,
                        "event": {"grievance": {"language": 0.10}, "salience": {"identity": 0.03},
                                  "target": {"division": body["division"], "language": body["language"]}},
                        "text": f"{body['name']} press the unification demand"})
            continue
        # A-PC-E1 (1960 halt 6): a body's leaning. lean_gov is its chance of declaring for the Government (0.5 = the old coin toss; the same
        # uniform draw is taken, so the random stream is unchanged); 'toward' is the opposition party it backs when it backs the opposition;
        # it never declares for a party in 'never' (it falls to the next opposition party, or to the Government, or stays silent).
        lean = bool(getattr(pw, "endorse_leanings", False))                 # lever politics.campaign.endorse_leanings (from 1961-01)
        never = set(body.get("never") or []) if lean else set()
        for_gov = bool(gov) and (not opp or rng.random() < (float(body.get("lean_gov", 0.5)) if lean else 0.5))
        opp_ok = [k for k in opp if k not in never]
        tw = body.get("toward") if lean else None
        if tw in opp_ok:
            opp_ok = [tw] + [k for k in opp_ok if k != tw]
        if for_gov and gov[0] in never:
            for_gov = False
        if not for_gov and not opp_ok:
            for_gov = bool(gov) and gov[0] not in never
        pk = (gov[0] if for_gov else (opp_ok[0] if opp_ok else None)) if (gov or opp) else None
        if pk is None:
            continue
        side = names.get(pk, pk)
        ev = {"approval": float(spec["size"]) * (1 if for_gov else -1), "target": {"community": list(body["community"]), "division": list(body["division"])}}
        out.append({"kind": "endorsement", "p": float(spec["p"]), "months": int(spec["months"]), "party": pk, "body": bk,
                    "event": ev, "text": spec["text"].format(body=body["name"].capitalize() if body["name"].startswith("the") else body["name"], side=side)})
    return out
