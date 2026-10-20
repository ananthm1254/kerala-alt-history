"""1946 back-fill: seat-by-seat detail for the canon 1946 general election, and the initial political state (Jan 1947).

The canon totals (``runs/elec-1938-1947-s1943/elections.json``) are fixed; this only fills in the detail beneath them.

1. **Seats**: the 160 seats on the 2011 taluk base, with the canon division allocation (Travancore 73, Cochin 19,
   Malabar 54, Canara 14) and the canon Jan-1948 division populations (demography run).
2. **Electorate**: universal adult franchise (canon 1946 rule), community strata from the demography run, literacy
   from the society run.
3. **Community ties**: the canon 1946 vote matrix (A-EL10, ``periods/y1888_1947.vote_matrix``) is re-evaluated with
   its two unobserved inputs (labour strength, caste salience) fitted so that its national shares equal the canon
   shares. The ties of the new vote model are then fitted so that each community's party shares match that matrix
   (continuity: same voters, same choices). Party intercepts (``alpha``) absorb the remaining national gap.
4. **Seat detail**: seat-noise draws (national error off: the totals are given) until one gives exactly the canon
   seats (140/13/4/3/0/0) and the KSC leaders' home seats go to the KSC. If no draw in the budget matches, the
   nearest draw is taken and its narrowest seats are flipped by moving their seat error (logged: A-PO-B3).
   Reported votes are raked per party to the canon totals (A-PO-B2).
5. **People**: the seven KSC leaders named in canon (A-AI9) sit for their home areas (R people, ◆ seats; placements
   are judgement, logged); every other member is a generated (◆) person.

Output: ``runs/pol-1946-backfill-s1946/`` (state.json, state_arrays.npz, seats.csv, seats_1946.csv, politicians.csv,
summary.md) and ``state/politicians.csv``.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

from .. import periodkit as pk
from ..paths import RUNS, STATE
from . import candidates as cand
from . import election, electorate, geography, parties, sentiment, vote
from .params import COMMUNITIES, DIVS, load
from .world import PoliticalWorld

SEED = 1946
RUN_ID = f"pol-1946-backfill-s{SEED}"
STATE_DIR = RUNS / RUN_ID
CANON_EL = RUNS / "elec-1938-1947-s1943" / "elections.json"
# A-PO-B5: plausibility constraint on where a party's canon seats may fall (the League is the Malabar Muslim League)
REGION = {"muslim_league": ("malabar",)}
DIV_SEATS = {"travancore": 73, "cochin": 19, "malabar": 54, "canara": 14}

# A-PO-P1: initial positions on (econ, social, identity, crown, india, bloc); from the canon party descriptions
PARTIES_1946 = [
    ("kerala_state_congress", "Kerala State Congress", "KSC", [0.2, 0.4, 0.6, 0.2, 0.2, 0.0], "aggregator", "#1f77b4"),
    ("communist_party", "Communist Party of Kerala", "CPK", [0.9, 0.7, 0.4, -0.7, 0.0, -0.7], "sticker", "#d62728"),
    ("community_lists", "Community lists", "LIST", [-0.1, -0.3, -0.8, 0.4, 0.0, 0.2], "aggregator", "#8c564b"),
    ("loyalist", "Loyalist Party", "LOY", [-0.6, -0.3, 0.1, 0.9, -0.1, 0.4], "sticker", "#ff7f0e"),
    ("muslim_league", "Muslim League", "ML", [0.0, -0.4, -0.7, 0.2, -0.2, 0.0], "sticker", "#2ca02c"),
    ("independents", "Independents", "IND", None, "sticker", "#7f7f7f"),
]
# A-PO-B1: KSC leaders (canon A-AI9) and the seats of their home areas (judgement; R people, alternate seats).
# Communities from their real biographies. T. M. Varghese's home area is not researched: any KSC Travancore seat
# with a Christian plurality.
LEADERS = [
    ("Pattom A. Thanu Pillai", "savarna", ["Thiruvananthapuram", "Vattiyoorkavu"]),
    ("T. M. Varghese", "christian", []),
    ("C. Kesavan", "avarna", ["Eravipuram", "Kollam", "Chathannoor"]),
    ("K. P. Kesava Menon", "savarna", ["Tarur", "Palakkad"]),
    ("K. Kelappan", "savarna", ["Koyilandy", "Quilandy"]),
    ("A. J. John", "christian", ["Vaikom", "Kaduthuruthy"]),
    ("Panampilly Govinda Menon", "savarna", ["Chalakudy"]),
]


def canon_1946() -> dict:
    return [e for e in json.loads(CANON_EL.read_text(encoding="utf-8")) if e["year"] == 1946][0]


def canon_matrix(lab: float, sal: float, identity: float = 0.99) -> dict:
    """The canon A-EL10 vote matrix for 1946 (KSC founded 1910, League 1937, CPK 1939, universal franchise)."""
    ks = (0.30 + 0.25 * max(0.0, identity - 0.5) + 0.08) * 1.0
    notables = 0.05 + 0.7 * np.exp(-(1946 - 1910) / 12)
    cm = 0.5 + 1.5 * sal
    prop, loy = 0.6, 1.0
    base = {"savarna": (ks, 0.40 * prop * loy, 0.15, 0.0, 0.3), "avarna": (ks, 0.12 * prop * loy, 0.40, 0.0, 1.2),
            "bonded": (ks * 0.8, 0.06 * prop * loy, 0.25, 0.0, 1.6), "christian": (ks, 0.28 * prop * loy, 0.40, 0.0, 0.4),
            "muslim": (ks * 0.5, 0.18 * prop * loy, 0.10, 0.60, 0.4)}
    V = {}
    for s, (k, lo, c, lg, lw) in base.items():
        r = {"kerala_state_congress": k, "loyalist": lo, "community_lists": c * cm, "independents": notables,
             "muslim_league": lg, "communist_party": lab * lw}
        t = sum(r.values())
        V[s] = {p: v / t for p, v in r.items()}
    return V


def fit_matrix(el: dict) -> tuple[dict, float, float]:
    """Fit (lab, sal) so the matrix, weighted by the canon electorate by stratum, gives the canon national shares."""
    w = el["electorate_by_stratum"]
    tgt = el["vote_share"]
    best = None
    for lab in np.linspace(0.02, 0.8, 157):
        for sal in np.linspace(0.0, 1.0, 101):
            V = canon_matrix(lab, sal)
            sh = {p: sum(w[c] * V[c][p] for c in V) / sum(w.values()) for p in tgt}
            e = sum((sh[p] - tgt[p]) ** 2 for p in tgt)
            if best is None or e < best[0]:
                best = (e, lab, sal)
    return canon_matrix(best[1], best[2]), float(best[1]), float(best[2])


def seats_1946(P: dict) -> tuple[pd.DataFrame, electorate.Electorate, geography.Map]:
    g = json.loads((RUNS / "demog-1938-1947-s1938" / "jan1948_groups.json").read_text())
    soc = json.loads((RUNS / "soc-1938-1947-s1938" / "state_jan1948.json").read_text())
    div_pop = {d: sum(g[d].values()) for d in DIVS}
    m = geography.at(1946)
    seats = geography.delimit(m, div_pop, seed=SEED, div_seats=DIV_SEATS,
                              urban_factor=float(np.interp(1946, [1947, 1961], [0.30, 0.35])))
    strata = {d: pk.shares(g[d], d) for d in DIVS}
    lit = {d: {c: 0.5 * (soc["lit"][d][f"{c}|m"] + soc["lit"][d][f"{c}|f"]) for c in COMMUNITIES} for d in DIVS}
    E = electorate.build(seats, P, div_strata=strata, lit=lit)
    return seats, E, m


def make_parties() -> list:
    out = []
    for key, name, short, pos, rule, color in PARTIES_1946:
        p = None if pos is None else np.array(pos, float)
        out.append(parties.Party(key=key, name=name, short=short, pos=p, anchor=None if p is None else p.copy(), rule=rule,
                                 color=color, founded={"kerala_state_congress": 1910, "communist_party": 1939,
                                                       "muslim_league": 1937}.get(key, 0)))
    ksc = out[0]
    ksc.leader, ksc.leader_pop = "Pattom A. Thanu Pillai", 0.3
    for p in out:                                   # canon organisation (A-PO-P5): KSC everywhere; League in Malabar
        if p.key == "kerala_state_congress":
            p.org = {"travancore": 0.7, "cochin": 0.7, "malabar": 0.6, "canara": 0.4}
        elif p.key == "communist_party":
            p.org = {"travancore": 0.35, "cochin": 0.30, "malabar": 0.40, "canara": 0.10}
        elif p.key == "muslim_league":
            p.org = {"travancore": 0.05, "cochin": 0.05, "malabar": 0.45, "canara": 0.15}
        elif p.key == "loyalist":
            p.org = {"travancore": 0.40, "cochin": 0.35, "malabar": 0.15, "canara": 0.15}
        elif p.key == "community_lists":
            p.org = {d: 0.30 for d in DIVS}
    return out


def community_shares(pw: PoliticalWorld, stand) -> np.ndarray:
    """(C, NP) party shares among each community's voters and national shares: no errors, FPTP voting (strategic
    desertion included, as in the election itself)."""
    out = vote.seat_votes(pw, pw.parties, stand, None, system="fptp")
    sh, v = out["shares_cell"], out["voters"]
    num = (v[..., None] * sh).sum((0, 2, 3))
    return num / num.sum(1, keepdims=True), (v[..., None] * sh).sum((0, 1, 2, 3)) / v.sum()


def fit_ties(pw: PoliticalWorld, V: dict, tgt: dict, stand, iters: int = 60):
    keys = pw.keys()
    T = np.array([[V[c][k] for k in keys] for c in COMMUNITIES])
    T = np.maximum(T, 1e-4)
    for _ in range(iters):
        cs, nat = community_shares(pw, stand)
        for j, p in enumerate(pw.parties):
            p.tie = p.tie + 0.8 * np.log(T[:, j] / np.maximum(cs[:, j], 1e-6)) / pw.P["beta_tie"]
    for _ in range(40):
        _, nat = community_shares(pw, stand)
        for j, p in enumerate(pw.parties):
            p.alpha += 0.8 * np.log(tgt[p.key] / max(nat[j], 1e-6))
    for p in pw.parties:                      # centre: ties carry the community pattern, alpha the level
        m = float(p.tie.mean())
        p.tie = p.tie - m
        p.alpha += m * pw.P["beta_tie"]
    cs, nat = community_shares(pw, stand)
    return cs, nat


def initial_world(seed: int = SEED, fit: bool = True, draws: int = 20000, verbose: bool = False):
    P = load()
    el = canon_1946()
    seats, E, m = seats_1946(P)
    pw = PoliticalWorld(1946, E, make_parties(), P, m, seed=seed)
    pw.reg = cand.load().iloc[0:0].copy()
    # A-PO-B7: grievances start at the steady state of the engine's default inputs (sentiment.hurts defaults:
    # growth 2%, inflation 4%, tenancy burdens by division) and salience follows them; the fit is made on this state
    pw.griev = sentiment.hurts(pw, {}, pw.P)
    pw.sal = sentiment.salience(pw, pw.P)
    V, lab, sal = fit_matrix(el)
    rng = np.random.default_rng(seed)
    # the KSC leaders as sitting candidates in their home seats (they re-stand: the 1941 Assembly)
    names = list(E.seats.name)
    for nm, comm, pref in LEADERS:
        pw.reg = cand.add_real(pw.reg, nm, comm, "kerala_state_congress", note="KSC leader 1946 (canon A-AI9)")
    stand = election.contest(pw, rng)
    cs, nat = fit_ties(pw, V, el["vote_share"], stand)
    # A-PO-B8: start Aggregator parties at their rule's equilibrium (nominal position kept as the activists' anchor),
    # so the first years show no artificial lurch toward their voters; ties refitted after each move
    for _ in range(4):
        sh, voters = pw.intention_cells()
        for j, p in enumerate(pw.parties):
            if p.rule != "aggregator" or p.pos is None:
                continue
            mean, _, _ = parties.supporter_stats(pw, j, sh, voters)
            nominal = np.array(dict((k, pos) for k, _, _, pos, _, _ in PARTIES_1946)[p.key], float)
            p.pos = np.clip((1 - pw.P["party_anchor"]) * mean + pw.P["party_anchor"] * nominal, -1, 1)
            p.anchor = nominal
        cs, nat = fit_ties(pw, V, el["vote_share"], stand, iters=30)
    info = {"lab": lab, "sal": sal, "matrix": V, "fit_comm": {c: dict(zip(pw.keys(), map(float, cs[i])))
                                                              for i, c in enumerate(COMMUNITIES)},
            "fit_nat": dict(zip(pw.keys(), map(float, nat)))}
    if not fit:
        return pw
    return pw, info, el, rng, draws


def _home_seats(pw, used=()):
    names = list(pw.E.seats.name)
    out = {}
    for nm, comm, pref in LEADERS:
        s = next((names.index(x) for x in pref if x in names and names.index(x) not in out.values()), None)
        if s is None:
            cand_s = [i for i in range(len(names)) if pw.E.seats.division.iloc[i] == "travancore"
                      and int(np.argmax(pw.E.comm_share[i])) == COMMUNITIES.index(comm) and i not in out.values()]
            s = cand_s[0] if cand_s else None
        out[nm] = s
    return out


def _bad(pw, win, keys, home_idx, jk) -> list:
    """Seats breaking a constraint: a KSC leader's home seat not won by the KSC; a win outside a party's region."""
    out = [s for s in home_idx if win[s] != jk]
    for k, regs in REGION.items():
        if k in keys:
            j = keys.index(k)
            out += [s for s in np.where(win == j)[0] if DIVS[pw.E.div[s]] not in regs]
    return out


def _raked_draw(pw, prep, err, canon_votes, keys):
    """One draw with votes raked per party to the canon totals (A-PO-B2); seats counted on the raked votes."""
    out, _, _, _ = election.one_draw(pw, prep, err, "fptp")
    c = out["const"]
    for j, k in enumerate(keys):
        tot = c[:, j].sum()
        if tot > 0:
            c[:, j] *= canon_votes[k] / tot
    win = c.argmax(1)
    return out, {k: int((win == j).sum()) for j, k in enumerate(keys)}, win


def fit_seat_spread(pw, prep, el, rng, home_idx, rounds: int = 25, n: int = 120, log=None):
    """A-PO-B4: move each smaller party's vote between divisions (alpha_div, national share held, |alpha_div| <= 0.5)
    toward its canon seats: a party with too many expected seats spreads its vote out of its best division, one with
    too few concentrates it there. The largest party is left alone (it gains what the others shed)."""
    keys = pw.keys()
    S, NP = len(pw.E.seats), len(keys)
    target = np.array([el["seats"].get(k, 0) for k in keys], float)
    hist = []
    for r in range(rounds):
        exp = np.zeros((len(DIVS), NP))
        for _ in range(n):
            err = election.draw_errors(rng, S, NP, pw.P)
            err["nat"][:] = 0.0
            _, _, win = _raked_draw(pw, prep, err, el["votes"], keys)
            for d in range(len(DIVS)):
                m = pw.E.div == d
                exp[d] += np.bincount(win[m], minlength=NP)
        exp /= n
        tot = exp.sum(0)
        hist.append(dict(zip(keys, map(float, tot.round(1)))))
        gap = tot - target
        if np.abs(gap).max() <= 1.5:
            break
        big = int(np.argmax(target))
        for j, p in enumerate(pw.parties):
            if abs(gap[j]) <= 1.0 or p.pos is None or j == big:
                continue
            d = int(np.argmax(exp[:, j] + 1e-3 * np.array([p.org[x] for x in DIVS])))
            step = 0.10 * np.tanh(gap[j] / 5)          # > 0: too many seats -> spread out; < 0: concentrate
            p.alpha_div[DIVS[d]] = float(np.clip(p.alpha_div.get(DIVS[d], 0.0) - step, -0.5, 0.5))
            for dd in DIVS:
                if dd != DIVS[d]:
                    p.alpha_div[dd] = float(np.clip(p.alpha_div.get(dd, 0.0) + step / 3, -0.5, 0.5))
        for _ in range(25):                  # national shares back to canon
            _, nat = community_shares(pw, prep["stand"])
            for j, p in enumerate(pw.parties):
                p.alpha += 0.8 * np.log(el["vote_share"][p.key] / max(nat[j], 1e-6))
        prep["U0"] = vote.utilities(pw, pw.parties, prep["stand"], None, candidate=True)
    return hist


def run(draws: int = 20000, save: bool = True):
    from ..runlog import Run
    pw, info, el, rng, draws = initial_world(draws=draws)
    keys = pw.keys()
    target = {k: el["seats"].get(k, 0) for k in keys}
    homes = _home_seats(pw)
    reg = pw.reg
    for nm, s in homes.items():
        if s is not None:
            pid = reg.pid[reg.name == nm].iloc[0]
            comm = reg.community[reg.name == nm].iloc[0]
            pw.members[pw.E.seats.name.iloc[s]] = {"pid": pid, "party": "kerala_state_congress", "community": comm}
    prep = election.prepare(pw, 1946, rng, "fptp")
    S, NP = len(pw.E.seats), len(keys)
    jk = keys.index("kerala_state_congress")
    home_idx = [s for s in homes.values() if s is not None]
    spread_hist = fit_seat_spread(pw, prep, el, rng, home_idx)
    info["seat_fit"] = spread_hist
    best, n_exact = None, 0
    for i in range(draws):
        err = election.draw_errors(rng, S, NP, pw.P)
        err["nat"][:] = 0.0                         # totals are canon
        out, seats, win = _raked_draw(pw, prep, err, el["votes"], keys)
        dist = sum(abs(seats[k] - target[k]) for k in keys) + 2 * len(_bad(pw, win, keys, home_idx, jk))
        if best is None or dist < best[0]:
            best = (dist, err, out, seats, win)
        if dist == 0:
            n_exact += 1
            break
    dist, err, out, seats, win = best
    flips = []
    # A-PO-B3: flip the narrowest seats (by moving their seat error) until the canon seats are met
    for _ in range(200):
        seats = {k: int((win == j).sum()) for j, k in enumerate(keys)}
        need = [k for k in keys if seats[k] < target[k]]
        bad_home = _bad(pw, win, keys, home_idx, jk)
        if not need and not bad_home:
            break
        const = out["const"]
        sh = const / const.sum(1, keepdims=True)
        if bad_home:
            s = bad_home[0]
            if s in home_idx:
                gain = jk
            else:                                   # out-of-region win: to the runner-up
                order = np.argsort(-sh[s])
                gain = int(next(j for j in order if j != win[s] and prep["stand"][s, j]))
        else:
            excess = [keys.index(k) for k in keys if seats[k] > target[k]]
            opts = [(sh[s_, win[s_]] - sh[s_, keys.index(k)], s_, keys.index(k)) for k in need for s_ in range(S)
                    if win[s_] in excess and s_ not in home_idx and prep["stand"][s_, keys.index(k)]
                    and DIVS[pw.E.div[s_]] in REGION.get(k, DIVS)]
            _, s, gain = min(opts)
        loser = int(win[s])
        gap = np.log(max(sh[s, loser], 1e-6)) - np.log(max(sh[s, gain], 1e-6)) + 0.05
        err["seat"][s, gain] += gap
        flips = [f for f in flips if f["seat"] != pw.E.seats.name.iloc[s]] + [
            {"seat": pw.E.seats.name.iloc[s], "from": keys[loser], "to": keys[gain],
             "margin": float(sh[s, loser] - sh[s, gain])}]
        out, seats, win = _raked_draw(pw, prep, err, el["votes"], keys)
    res = election.tabulate(pw, 1946, rng, "fptp", prep, out, seats, win, {}, err, registry=True)
    res["_parties"] = pw.parties
    res["backfill"] = {"exact_draw": bool(n_exact), "draws_tried": i + 1, "flips": flips, **info}
    # turnout: canon shares; electorate is the new model's; record both
    pw._apply_election(res, 1946, form_government=False)
    pw.gov = {"parties": ["kerala_state_congress"], "type": "majority", "seats": seats["kerala_state_congress"],
              "house": 160, "hung": False, "leader": "Pattom A. Thanu Pillai"}
    for p in pw.parties:
        p.in_gov = p.key == "kerala_state_congress"
    # A-PO-B6: party identification now carries part of the 1946 vote; refit the intercepts so that intention in
    # Jan 1947 (no errors) still equals the canon result (continuity, no double counting)
    for _ in range(40):
        it = pw.intention("fptp")
        for p in pw.parties:
            p.alpha += 0.8 * np.log(el["vote_share"][p.key] / max(it[p.key], 1e-6))
    info_int = pw.intention()
    res["backfill"]["intention_jan1947"] = info_int
    pw.years_in_power = 0.5            # the first responsible ministry took office in 1946 (canon)
    pw.term_years = pw.P["term_years"]
    pw.year = 1947.0
    if save:
        tab = res["seats_table"]
        with Run(engine="pol", period="1946-backfill", seed=SEED,
                 inputs={"canon": str(CANON_EL.relative_to(RUNS.parent)), "draws": draws}, overwrite=True) as run_:
            run_.save_table("seats_1946", tab)
            pw.save(run_.dir, registry_path=STATE / "politicians.csv")
            run_.save_json("backfill", _plain_info(res, el))
            run_.summary = summary(res, el, pw).split("\n", 2)[2]
    return pw, res


def _plain_info(res, el):
    b = res["backfill"]
    return {"canon_seats": el["seats"], "seats": {k: v["seats"] for k, v in res["parties"].items()},
            "canon_shares": el["vote_share"], "shares": {k: v["share"] for k, v in res["parties"].items()},
            "turnout_model": res["turnout"], "exact_draw": b["exact_draw"], "draws_tried": b["draws_tried"],
            "flips": b["flips"], "intention_jan1947": b.get("intention_jan1947"), "seat_fit": b.get("seat_fit"),
            "alpha_div": {p.key: p.alpha_div for p in res["_parties"]}, "matrix_inputs": {"lab": b["lab"], "sal": b["sal"]},
            "matrix": b["matrix"], "fit_comm": b["fit_comm"], "by_division": res["by_division"]}


def summary(res, el, pw) -> str:
    b = res["backfill"]
    tab = res["seats_table"]
    L = [f"# {RUN_ID}\n", "Seat-level back-fill of the canon 1946 general election (totals unchanged).\n",
         "| Party | Votes % (canon) | Seats (canon) | Back-fill seats |", "|---|---|---|---|"]
    for k, v in res["parties"].items():
        L.append(f"| {v['name']} | {el['vote_share'][k]:.1%} | {el['seats'][k]} | {v['seats']} |")
    L += ["", f"Exact draw found: {b['exact_draw']} after {b['draws_tried']} draws; seats flipped (A-PO-B3): "
          f"{len(b['flips'])}" + ("" if not b["flips"] else " - " + ", ".join(f"{f['seat']} {f['from']}->{f['to']}"
                                                                              f" ({f['margin']:.1%})" for f in b["flips"])),
          f"Canon matrix inputs fitted: labour {b['lab']:.3f}, caste salience {b['sal']:.2f}.",
          f"Model turnout {res['turnout']:.1%} (canon 72% assumed).",
          "", "Seats by division: " + json.dumps(res["by_division"]),
          "", "KSC leaders: " + "; ".join(f"{r.winner} ({r['name']})" for _, r in tab.iterrows()
                                          if r.winner in [x[0] for x in LEADERS]),
          "", f"Members by community: {tab.winner_community.value_counts().to_dict()}",
          f"Reserved (SC) seats won by: {tab[tab.reserved == 'SC'].winner_party.value_counts().to_dict()}",
          f"Safe seats (margin > 10 pts): {res['safe']}; marginal (< 5 pts): {res['marginal']}"]
    return "\n".join(L) + "\n"
