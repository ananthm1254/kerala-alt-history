"""Vacancies, by-elections, vacant portfolios and the January roll (V3-321, 1962 build P1; BUILDS-BEFORE-1962 C20; V3-111 held these).

Politics side (`politics.byelection.on`, from 1962-01): a seat whose member the registry shows as dead is vacant. The by-election is held
`politics.byelection.months` (6) after the month the death is first seen, by the seat's own vote model (PoliticalWorld.byelection, seeded
YYYYMMNN as the World's by-elections were), unless the Assembly's term ends within `politics.byelection.art50_months` (6) of the vacancy (Art. 50):
then the seat stays vacant until the general election. The dead member stays in `pw.members` (the House already leaves a dead member's seat out of
its count, A-LG-D3) until the winner replaces him.
Roll side (`politics.rolls.on`, from 1962-01): every January each seat's voters by community are scaled by the growth of v3's persons of that
community in the seat's division since the last January (the legacy A-PO-R1..R4 used taluk adults; v3 holds persons by division, so the seat keeps
its own community mix and class structure and moves with its division; adult share assumed constant).
House side (`leg.vacancy.on`, from 1962-01; legislature_core step): the dead flags follow the registry every month; a minister who has died leaves
the cabinet and the portfolio is filled by the appointment rule (a governing-party member sitting, not a minister or the Speaker, the most terms,
then pid; the Prime Minister's portfolio goes to the lead governing party's leader or its most senior member); a dead Speaker is replaced by a
draw among governing-party back-benchers (A-LG-D4)."""
from __future__ import annotations

import numpy as np


def _add(label: str, n: int) -> str:
    m = int(label[:4]) * 12 + int(label[5:7]) - 1 + n
    return f"{m // 12}-{m % 12 + 1:02d}"


def _log(sim, text: str) -> None:
    """The month's events go to the legislature's log (politics-only sims have no legislature: dropped)."""
    if getattr(sim, "legislature", None) is not None:
        sim.legislature.log.append(text)


def _months(label: str) -> int:
    return int(label[:4]) * 12 + int(label[5:7])


def _dead_pids(pw) -> set:
    st = pw.reg.set_index("pid")["status"].astype(str)
    return set(st[st.str.startswith("died")].index)


def term_end(pw, elections) -> str:
    """The month the sitting Assembly's term ends: the steer's election month for the year, else February (the 1957, 1960 pattern)."""
    y = int(pw.last_election) + int(pw.term_years)
    mo = elections.month_of(y) if elections is not None else None
    return str(mo or f"{y}-02")


def byelections(sim, pc) -> None:
    """Called from PoliticsCore.step after the month's kernel step, when `politics.byelection.on` is set."""
    pw, h, label = pc.pw, sim.state.hist, sim.state.label
    book = h.setdefault("vacancies", {"pending": [], "done": []})
    dead = _dead_pids(pw)
    book["pending"] = [v for v in book["pending"] if pw.members.get(v["seat"], {}).get("pid") == v["pid"]]      # a general election since reseated it
    have = {v["seat"] for v in book["pending"]} | {v["seat"] for v in book["done"] if v["held"] is None and pw.members.get(v["seat"], {}).get("pid") == v["pid"]}
    for seat, mem in sorted(pw.members.items()):
        if mem.get("pid") in dead and seat not in have:
            book["pending"].append({"seat": seat, "pid": mem["pid"], "vacated": label})
            _log(sim, f"{label}: {seat} falls vacant: its member died")
    if not book["pending"]:
        return
    lag, art50 = int(sim.L("politics.byelection.months")), int(sim.L("politics.byelection.art50_months"))
    keep, k = [], 0
    for v in book["pending"]:
        due = _add(v["vacated"], lag)
        if _months(term_end(pw, pc.elections)) - _months(v["vacated"]) <= art50:
            book["done"].append({**v, "held": None, "rule": "Art. 50"})
            _log(sim, f"{label}: {v['seat']} stays vacant: the Assembly's term ends within {art50} months (Art. 50)")
            continue
        if due > label:
            keep.append(v)
            continue
        k += 1
        y, mo = int(label[:4]), int(label[5:7])
        out = pw.byelection(v["seat"], y, np.random.default_rng(y * 10000 + mo * 100 + k))
        rec = {**v, "held": label, "winner": out["winner"], "winner_pid": out.get("winner_pid", ""), "party": out["party"], "share": float(out["share"]),
               "margin": float(out["margin"]), "turnout": float(out["turnout"])}
        book["done"].append(rec)
        sim.m.setdefault("byelections", []).append(rec)
        _log(sim, f"{label}: by-election in {v['seat']}: {out['winner']} ({out['party']}) wins with {out['share']:.1%}, turnout {out['turnout']:.1%}")
    book["pending"] = keep


def january_roll(sim, pc) -> None:
    """Every January (`politics.rolls.on`): the seats' voters follow v3's persons by division and community since the last January."""
    s, h = sim.state, sim.state.hist
    pw = pc.pw
    now = s.cells.persons.sum(axis=(1, 3))                                   # (D, C)
    base = h.get("roll_base")
    if base is None:
        h["roll_base"] = now.copy()
        return
    if sim.state.label[5:7] != "01":
        return
    ratio = np.where(base > 0, now / np.maximum(base, 1e-12), 1.0)
    E = pw.E
    if ratio.shape[0] <= int(np.max(E.div)) and ratio.shape[1] != E.W.shape[1]:
        return
    f = ratio[E.div]                                                       # (S, C)
    E.W = E.W * f[:, :, None, None]
    cur = E.W.sum(axis=(2, 3))
    E.comm_share = cur / np.maximum(cur.sum(axis=1, keepdims=True), 1e-300)
    ks = E.W.sum(axis=(1, 3))
    E.class_share = ks / np.maximum(ks.sum(axis=1, keepdims=True), 1e-300)
    h["roll_base"] = now.copy()
    h.setdefault("roll_log", []).append({"label": sim.state.label, "electors": float(E.W.sum())})
    _log(sim, f"{sim.state.label}: the January roll revision: {float(E.W.sum()):,.0f} electors")


def house_vacancies(sim, leg) -> None:
    """Called from LegislatureCore.step after _sync_house, when `leg.vacancy.on` is set (see the module note)."""
    pw = getattr(getattr(sim, "politics", None), "pw", None)
    house, label = leg.leg.house, sim.state.label
    if pw is None:
        return
    dead = _dead_pids(pw)
    for mb in house.members:
        mb.dead = mb.pid in dead
    if not house.vacancy_rule:
        house.set_vacancy_rule(True)
    elif any(v["seats"] != house.seats().get(k, 0) for k, v in house.parties.items()):
        house.set_vacancy_rule(True)
    reg = pw.reg.set_index("pid")

    def terms(m):
        try:
            return int(reg.loc[m.pid].get("terms") or 0) if m.pid in reg.index else 0
        except Exception:
            return 0

    def pool(exclude_pm=False):
        return [m for m in house.sitting() if m.party in house.gov and not m.minister and not m.speaker]

    for mb in [m for m in house.members if m.dead and m.minister]:
        port = mb.minister
        mb.minister = ""
        is_pm = port.startswith("Prime Minister")
        cand = None
        if is_pm:
            gov = list(house.gov)
            seats = {k: sum(1 for m in house.sitting() if m.party == k) for k in gov}
            lead = max(gov, key=lambda k: (seats.get(k, 0), k)) if gov else None
            members = [m for m in house.sitting() if m.party == lead]
            leader = (house.parties.get(lead) or {}).get("leader") or ""
            cand = next((m for m in members if m.name == leader), None) or (sorted(members, key=lambda m: (-terms(m), m.pid))[0] if members else None)
            if cand is not None and cand.minister:                           # the new Prime Minister gives up his old portfolio, which is then vacant too
                old = cand.minister
                cand.minister = ""
                leg.log.append(f"{label}: {cand.name} leaves the {old} portfolio to become Prime Minister")
                sub = sorted(pool(), key=lambda m: (-terms(m), m.pid))
                if sub:
                    sub[0].minister = old
                    leg.log.append(f"{label}: {sub[0].name} ({sub[0].party}, {sub[0].seat}) is sworn in as minister for {old}")
        else:
            p = sorted(pool(), key=lambda m: (-terms(m), m.pid))
            cand = p[0] if p else None
        if cand is None:
            leg.log.append(f"{label}: {mb.name}'s portfolio ({port}) stays vacant: no governing member to appoint")
            continue
        cand.minister = port
        if is_pm:
            house.pm = cand.name
        leg.log.append(f"{label}: {mb.name} (minister for {port}) has died; {cand.name} ({cand.party}, {cand.seat}) is sworn in as minister for {port}")
    why = house.speaker_unfit()
    if why == "dead":
        p = pool()
        if p:
            old = house.speaker_name()
            new = p[int(sim.rng("house").integers(len(p)))]
            for m in house.members:
                m.speaker = False
            new.speaker, house.speaker_pid = True, new.pid
            leg.log.append(f"{label}: {old} (Speaker) has died; the House elects {new.name} ({new.party}, {new.seat}) Speaker (draw among {len(p)} government back-benchers)")
