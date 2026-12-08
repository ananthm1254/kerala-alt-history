"""One general election: who stands where, candidates, votes, seats, Monte Carlo spread and one seeded canon draw.

1. **Contest** (``contest``). A pre-poll front fields one candidate per seat: the front's seats are shared among its
   members by largest remainder on their expected votes, and each member gets the seats where it is relatively
   strongest. A party outside any front stands where it expects at least 3% of the vote or has some organisation
   (>= 0.15 in the division). Independents (``pos`` None) stand everywhere: the "best local independent".
2. **Candidates** (``choose_candidates``). The sitting member re-stands for their party if alive and not retired;
   otherwise the candidate's community is drawn from the seat's mix and the party's community ties (reserved seats:
   former slave castes). Candidates enter the vote through the community-match term; a sitting member adds a personal
   vote (A-PO-V7).
3. **Votes** (``vote.seat_votes``) with correlated errors (``draw_errors``: national, division, community and seat,
   A-PO-V2). Draw 0 of the seeded generator is the **canon draw**; draws 1..mc give the spread (seat ranges, the
   probability that each party wins each seat).
4. **Seats** by the system: ``fptp`` (plurality), ``pr`` (state-wide Sainte-Laguë, threshold), ``mmp`` (German-style,
   ``systems.mmp_allocate`` with the division lists as Land lists; the house is ``rule.seats``).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import campaign
from . import candidates as cand
from . import systems, vote
from .params import COMMUNITIES, DIVS

INCUMBENT_BONUS = 0.15       # A-PO-V7: personal vote of a sitting member (utility)


def draw_errors(rng, S: int, NP: int, P: dict, scale: float = 1.0, year: int | None = None) -> dict:
    C = len(COMMUNITIES)
    s_nat, s_div = P["sigma_nat"], P["sigma_div"]
    if year is not None and year >= campaign.cfg()["from_year"]:      # T-0111 (A-PO-K5): the campaign adds its own variance, so the fitted ones are reduced
        s_nat, s_div = campaign.sigma_for(year, P)
    return {"nat": rng.normal(0, s_nat * scale, NP), "div": rng.normal(0, s_div * scale, (len(DIVS), NP)),
            "comm": rng.normal(0, P["sigma_comm"] * scale, (C, NP)), "seat": rng.normal(0, P["sigma_seat"] * scale, (S, NP))}


def _keys(st) -> list:
    return [p.key for p in st.parties]


def contest(st, rng=None) -> np.ndarray:
    """(S, NP) bool: who stands in which seat."""
    S, NP = len(st.E.seats), len(st.parties)
    keys = _keys(st)
    allp = np.array([p.active for p in st.parties])[None, :].repeat(S, 0)
    U = vote.utilities(st, st.parties, allp, None, candidate=False)
    sh, _ = vote.softmax(U)
    exp_v = (st.E.W[..., None] * sh).sum((1, 2, 3))                     # (S, NP) expected sincere votes
    seat_sh = exp_v / np.maximum(exp_v.sum(1, keepdims=True), 1e-9)
    stand = np.zeros((S, NP), bool)
    in_front = set()
    for f in st.fronts:
        mem = [m for m in f["members"] if m in keys and st.parties[keys.index(m)].active]
        if not mem:
            continue
        in_front |= set(mem)
        idx = [keys.index(m) for m in mem]
        quota = systems.largest_remainder({m: float(exp_v[:, keys.index(m)].sum()) for m in mem}, S)
        rel = seat_sh[:, idx] / np.maximum(seat_sh[:, idx].mean(0, keepdims=True), 1e-9)
        left = dict(quota)
        taken = np.zeros(S, bool)
        for flat in np.argsort(-rel, axis=None):
            s, jj = divmod(int(flat), len(idx))
            m = mem[jj]
            if taken[s] or left[m] <= 0:
                continue
            stand[s, idx[jj]] = True
            taken[s] = True
            left[m] -= 1
    for j, p in enumerate(st.parties):
        if not p.active or p.key in in_front:
            continue
        if p.pos is None:
            ld = getattr(st, "lists_dissolved", None)
            stand[:, j] = (np.asarray(st.seat_org[p.key]) > 0) if (ld and ld["into"] == p.key and p.key in st.seat_org) else True    # T-0111 (A-PO-D1)
            continue
        if getattr(p, "contest_rule", None):                              # T-0111 (A-PO-L4): a community party stands only where its community is large
            cr = p.contest_rule
            stand[:, j] = np.isin(st.E.div, [DIVS.index(d) for d in cr["divisions"]]) & (st.E.comm_share[:, COMMUNITIES.index(cr["community"])] >= cr["min_share"])
            continue
        org = p.org_seat(st)
        stand[:, j] = (seat_sh[:, j] >= 0.03) | (org >= 0.15)
    return stand


def choose_candidates(st, stand: np.ndarray, rng, year: int) -> tuple[dict, np.ndarray, dict]:
    """Return cand_comm {party: (S,) community index or -1}, local (S, NP) incumbency term, incumbents {(s, j): pid}."""
    S, NP = stand.shape
    keys = _keys(st)
    names = st.E.seats.name.tolist()
    reg = st.reg
    alive = set(reg.pid[reg.status == "active"]) if len(reg) else set()
    cc = {k: np.full(S, -1) for k in keys}
    local = np.zeros((S, NP))
    inc = {}
    for s in range(S):
        mem = st.members.get(names[s])
        for j, p in enumerate(st.parties):
            ld = getattr(st, "lists_dissolved", None)
            if not stand[s, j] or (p.pos is None and not (ld and ld["into"] == p.key)):      # T-0111 (A-PO-D1): the lists' successors field community candidates
                continue
            if mem and mem.get("party") == p.key and mem.get("pid") in alive:
                cc[p.key][s] = COMMUNITIES.index(mem["community"])
                local[s, j] = INCUMBENT_BONUS
                inc[(s, j)] = mem["pid"]
            else:
                cc[p.key][s] = cand.pick_community(rng, st.E.comm_share[s], p.tie, st.E.seats.reserved.iloc[s])
    return cc, local, inc


def _seats_from(system: str, st, votes: dict, stand, rule=None, threshold: float = 0.05):
    """votes: output of vote.seat_votes. Returns (party seats dict, winners (S,) index, extra info)."""
    keys = _keys(st)
    const = votes["const"]
    win = const.argmax(1)
    if system == "fptp":
        seats = {k: int((win == j).sum()) for j, k in enumerate(keys)}
        return seats, win, {}
    if system == "pr":
        nat = const.sum(0)
        tot = nat.sum()
        ok = {k: float(nat[j]) for j, k in enumerate(keys) if nat[j] / tot >= threshold and st.parties[j].pos is not None}
        alloc = systems.divisor(ok, len(st.E.seats))
        return {k: alloc.get(k, 0) for k in keys}, win, {}
    if system == "mmp":
        lv = votes["list"]
        list_votes = {d: {} for d in DIVS if (st.E.div == DIVS.index(d)).any()}
        for s in range(len(st.E.seats)):
            d = DIVS[st.E.div[s]]
            for j, k in enumerate(keys):
                if st.parties[j].pos is None:          # independents have no list
                    continue
                list_votes[d][k] = list_votes[d].get(k, 0.0) + float(lv[s, j])
        sh = const / np.maximum(const.sum(1, keepdims=True), 1e-9)
        winners = [(st.E.seats.name.iloc[s], DIVS[st.E.div[s]],
                    None if st.parties[win[s]].pos is None else keys[win[s]], float(sh[s, win[s]]))
                   for s in range(len(st.E.seats))]
        pop = st.E.seats.groupby("division").population.sum().to_dict()
        res = systems.mmp_allocate(list_votes, winners, rule, region_pop=pop)
        seats = {k: int(res.seats.get(k, 0)) for k in keys}
        n_ind = sum(1 for w in winners if w[2] is None)
        for j, k in enumerate(keys):
            if st.parties[j].pos is None:
                seats[k] = n_ind
        return seats, win, {"mmp": res}
    raise ValueError(system)


def prepare(st, year: int, rng, system: str = "fptp") -> dict:
    """Contest, candidates and base utilities (everything before the error draws)."""
    stand = contest(st, rng)
    cc, local, inc = choose_candidates(st, stand, rng, year)
    if getattr(st, "lb_local", None) is not None or getattr(st, "lb_pool", None):          # D19 (A-LBD-14, A-LBD-15): the local elections' grievance and council presidents
        from . import localbodies
        local = localbodies.assembly_terms(st, stand, cc, local, inc)
    st.cand_comm = cc
    U0 = vote.utilities(st, st.parties, stand, None, candidate=True)
    Ul0 = vote.utilities(st, st.parties, np.ones_like(stand), None, candidate=False) if system == "mmp" else None
    return {"stand": stand, "cc": cc, "local": local, "inc": inc, "U0": U0, "Ul0": Ul0, **pact_moves(st, stand)}


def pact_moves(st, stand: np.ndarray) -> dict:
    """1965 builds F5: seat-sharing. ``st.pacts`` = {stand_down: [{party, division, to}], alliances: [[...]], transfer}: in each seat of the division the party stands down for
    ``to`` (else the alliance partner expected to poll best there). Returns {} without a pact, else {moves: [(seat, from, to)], stand_eff}."""
    pacts = getattr(st, "pacts", None)
    if not pacts or not pacts.get("stand_down"):
        return {}
    keys = _keys(st)
    down = [(d["party"], d["division"], d.get("to")) for d in pacts["stand_down"]]
    out_of = {(k, d) for k, d, _ in down}
    sh, _ = vote.softmax(vote.utilities(st, st.parties, stand, None, candidate=True))
    expv = (st.E.W[..., None] * sh).sum((1, 2, 3))
    moves, eff = [], stand.copy()
    for k, d, to in down:
        if k not in keys or d not in DIVS:
            raise ValueError(f"stand_down: unknown party or division {k!r}, {d!r}")
        j = keys.index(k)
        partners = [to] if to else [m for a in pacts.get("alliances") or [] if k in a for m in a if m != k]
        partners = [keys.index(m) for m in partners if m in keys and (m, d) not in out_of]
        if not partners:
            raise ValueError(f"stand_down: {k} in {d} has no standing partner (give `to` or an alliance)")
        for s in np.flatnonzero(st.E.div == DIVS.index(d)):
            here = [i for i in partners if stand[s, i]]
            if stand[s, j] and here:
                moves.append((int(s), j, max(here, key=lambda i: expv[s, i])))
                eff[s, j] = False
    return {"moves": moves, "stand_eff": eff, "transfer": float(pacts.get("transfer", 0.75))}


def transfer_votes(prep: dict, out: dict) -> None:
    """``transfer`` of the standing-down party's votes go to its partner; the rest stay at home."""
    const, t = out["const"], prep["transfer"]
    lost = np.zeros(const.shape[0])
    cast = const.sum(1).copy()
    for s, j, i in prep["moves"]:
        v = const[s, j]
        const[s, j] = 0.0
        const[s, i] += t * v
        lost[s] += (1.0 - t) * v
    out["turnout"] = out["turnout"] * (1.0 - lost / np.maximum(cast, 1e-9))


def one_draw(st, prep: dict, err: dict, system="fptp", rule=None, partner=None, threshold=0.05):
    err = dict(err)
    err["local"] = prep["local"] + err.get("local", 0.0)
    out = vote.seat_votes(st, st.parties, prep["stand"], err, system=system, partner=partner, U0=prep["U0"],
                          Ul0=prep["Ul0"])
    if prep.get("moves"):
        transfer_votes(prep, out)
    seats, win, extra = _seats_from(system, st, out, prep["stand"], rule, threshold)
    return out, seats, win, extra


def seat_err_prior(st, NP: int) -> np.ndarray | None:
    """The persistent part of last election's seat errors (A-PO-V9: rho_seat), aligned to the current parties."""
    prev = getattr(st, "seat_err", None) or {}
    if not prev:
        return None
    S = len(st.E.seats)
    out = np.zeros((S, NP))
    for j, k in enumerate(_keys(st)):
        if k in prev and len(prev[k]) == S:
            out[:, j] = prev[k]
    return out


def run(st, year: int, rng, system: str = "fptp", mc: int | None = None, rule: systems.MMPRule | None = None,
        partner: dict | None = None, canon: bool = True, registry: bool = True, threshold: float = 0.05) -> dict:
    """Run the election on the world's current state. Does not change the world (``world.run_election`` applies it).
    Seat errors carry ``rho_seat`` of the previous election's seat errors (local strongholds persist)."""
    P = st.P
    S, NP = len(st.E.seats), len(st.parties)
    keys = _keys(st)
    mc = P["mc_draws"] if mc is None else mc
    if system == "mmp" and rule is None:
        rule = systems.MMPRule("germany_2023", seats=2 * S)
    prep = prepare(st, year, rng, system)
    prior = seat_err_prior(st, NP)
    rho = P.get("rho_seat", 0.0)
    # ---- canon draw (draw 0) + Monte Carlo
    seats_mc = np.zeros((mc, NP), int)
    wins_mc = np.zeros((S, NP))
    for i in range(mc + 1):
        err = draw_errors(rng, S, NP, P, year=year)
        mom = getattr(st, "momentum", None)
        if mom and year >= campaign.cfg()["from_year"]:                  # T-0111 (A-PO-K4): late momentum shifts each party's national error
            err["nat"] = err["nat"] + np.array([mom.get(k, 0.0) for k in keys])
        if prior is not None:
            err["seat"] = rho * prior + np.sqrt(1 - rho ** 2) * err["seat"]
        out, seats, win, extra = one_draw(st, prep, err, system, rule, partner, threshold)
        if i == 0:
            canon_out, canon_seats, canon_win, canon_extra, canon_err = out, seats, win, extra, err
        else:
            seats_mc[i - 1] = [seats[k] for k in keys]
            wins_mc[np.arange(S), win] += 1
    return tabulate(st, year, rng, system, prep, canon_out, canon_seats, canon_win, canon_extra, canon_err,
                    seats_mc if mc else None, wins_mc / max(mc, 1) if mc else None, rule, registry)


def tabulate(st, year, rng, system, prep, out, seats, win, extra, err, seats_mc=None, pwin=None, rule=None,
             registry=True) -> dict:
    """Result dict and seat table for one (canon) draw."""
    S = len(st.E.seats)
    keys = _keys(st)
    stand, cc, inc = prep.get("stand_eff", prep["stand"]), prep["cc"], prep["inc"]
    mc = seats_mc is not None
    const = out["const"]
    tot = const.sum()
    W = st.E.W
    electorate = float(W.sum())
    voters = float((out["turnout"] * W.sum((1, 2, 3))).sum()) if prep.get("moves") else float(out["voters"].sum())
    res_house = int(sum(seats.values()))
    res = {"year": year, "system": system, "house": int(sum(seats.values())), "electorate": electorate,
           "voters": voters, "turnout": voters / electorate, "parties": {}, "fronts": st.fronts}
    for j, k in enumerate(keys):
        d = {"name": st.parties[j].name, "votes": float(const[:, j].sum()), "share": float(const[:, j].sum() / tot),
             "seats": int(seats[k]), "contested": int(stand[:, j].sum())}
        if mc:
            d["seats_mc"] = {"mean": float(seats_mc[:, j].mean()), "p05": int(np.percentile(seats_mc[:, j], 5)),
                             "p95": int(np.percentile(seats_mc[:, j], 95)),
                             "p_majority": float((seats_mc[:, j] > res_house / 2).mean())}
        if system == "mmp":
            d["list_votes"] = float(out["list"][:, j].sum())
            d["list_share"] = float(out["list"][:, j].sum() / out["list"].sum())
            d["constituency_seats"] = int((win == j).sum())
        res["parties"][k] = d
    if system == "mmp":
        m = extra["mmp"]
        res["mmp"] = {"rule": rule.name, "house": m.house, "qualified": m.qualified, "overhang": m.overhang,
                      "balance": m.balance, "uncovered": m.uncovered, "by_division": m.by_region,
                      "ticket_split": _ticket_split(out)}
    # ---- seat table
    sh = const / np.maximum(const.sum(1, keepdims=True), 1e-9)
    rows = []
    names = st.E.seats.name.tolist()
    for s in range(S):
        order = np.argsort(-const[s])
        w, r = order[0], order[1]
        rows.append({"seat": int(st.E.seats.seat.iloc[s]), "name": names[s], "division": DIVS[st.E.div[s]],
                     "reserved": st.E.seats.reserved.iloc[s], "electorate": float(W[s].sum()),
                     "turnout": float(out["turnout"][s]), "winner_party": keys[w], "runner_up_party": keys[r],
                     "share_winner": float(sh[s, w]), "share_runner_up": float(sh[s, r]), "margin": float(sh[s, w] - sh[s, r]),
                     "p_win": float(pwin[s, w]) if mc else None,
                     "winner_community": COMMUNITIES[cc[keys[w]][s]] if cc[keys[w]][s] >= 0 else "",
                     "runner_up_community": COMMUNITIES[cc[keys[r]][s]] if cc[keys[r]][s] >= 0 else "",
                     "winner_incumbent": (s, int(w)) in inc,
                     "candidates": int(stand[s].sum()),
                     **{f"v_{k}": float(const[s, j]) for j, k in enumerate(keys) if stand[s, j]}})
    tab = pd.DataFrame(rows)
    res["by_division"] = {d: {k: int(((tab.division == d) & (tab.winner_party == k)).sum()) for k in keys}
                          for d in DIVS if (tab.division == d).any()}
    res["safe"] = int((tab.margin > 0.10).sum())
    res["marginal"] = int((tab.margin < 0.05).sum())
    if registry:
        _name_candidates(st, tab, inc, rng, year)
    res["seats_table"] = tab
    res["_stand"], res["_shares_cell"], res["_voters"], res["_err"] = stand, out["shares_cell"], out["voters"], err
    return res


def _ticket_split(out) -> float:
    """Share of voters whose list vote differs from their constituency vote. Within a cell, voters keep the same party
    on both ballots as far as the two shares allow (the least-splitting coupling, sum of min), so this is a lower bound."""
    a = out["shares_cell"]
    b = out["shares_list_cell"]
    same = np.minimum(a, b).sum(-1)
    w = out["voters"]
    return float(1 - (same * w).sum() / w.sum())


def _name_candidates(st, tab: pd.DataFrame, inc: dict, rng, year: int):
    """Give each winner and runner-up a person in the registry (sitting members keep theirs)."""
    keys = _keys(st)
    reg = st.reg
    new_rows = []
    winners, runners = [], []
    for s, r in tab.iterrows():
        for role, pk, comm in (("winner", r.winner_party, r.winner_community), ("runner_up", r.runner_up_party,
                                                                                  r.runner_up_community)):
            j = keys.index(pk)
            if st.parties[j].pos is None:
                comm = comm or COMMUNITIES[int(np.argmax(st.E.comm_share[s]))]
            pid = inc.get((s, j))
            if pid is None:
                region = "canara" if r.division == "canara" else (
                    "tamil" if "tamil" in str(st.E.seats.other_language.iloc[s]).lower() else "")
                person = cand.new_person(pd.concat([reg, pd.DataFrame(new_rows)], ignore_index=True) if new_rows else reg,
                                         rng, comm or "avarna", pk, year, region)
                new_rows.append(person)
                pid = person["pid"]
            (winners if role == "winner" else runners).append(pid)
    if new_rows:
        reg = pd.concat([reg, pd.DataFrame(new_rows)], ignore_index=True)
    lookup = dict(zip(reg.pid, reg.name))
    tab["winner"] = [lookup[p] for p in winners]
    tab["winner_pid"] = winners
    tab["runner_up"] = [lookup[p] for p in runners]
    tab["runner_up_pid"] = runners
    st.reg_pending = reg
