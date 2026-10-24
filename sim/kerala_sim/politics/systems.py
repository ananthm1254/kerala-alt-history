"""Electoral systems: votes -> seats.

* ``fptp``: plurality per seat (ties broken by the seeded rng, as by lot).
* ``divisor``: Sainte-Laguë/Schepers (standard rounding) or D'Hondt, by the iterative divisor method used in German law.
* ``largest_remainder``: Hare quota.
* ``mmp_allocate``: German-style mixed-member proportional representation with three rule sets:

  - ``germany_2013`` (BWahlG 2013, used in 2013 and 2017): Land seat quotas by population (598 seats); each quota split
    among parties by list votes; a party's minimum = sum over Länder of max(constituency seats, quota seats); the house
    grows until every party's Sainte-Laguë share of the national list votes reaches its minimum (overhang fully balanced).
  - ``germany_2020`` (BWahlG 2020, used in 2021): minimum per Land list = max(constituency seats, rounded-up mean of
    constituency seats and quota seats); a party's claim = max(sum of those, sum of quota seats); the house grows until
    the remaining shortfall is at most 3 seats (up to three unbalanced overhang seats).
  - ``germany_2023`` (BWahlG 2023, used in 2025): fixed house (630); seats among parties by national list votes; then to
    Land lists; a party's constituency winners in a Land are seated in order of their first-vote share only as far as
    its list seats there cover them (Zweitstimmendeckung). Uncovered winners do not sit.

  Common to all: threshold (default 5% of national list votes), basic-mandate clause (default 3 constituency seats),
  minority parties exempt from both (``exempt``), independents' constituency seats come off the total.

The rule parameters are exposed so other variants (NZ, Scotland, Bavaria; state-wide vs division lists) can be built
from them. ``backtests/bt_politics.py`` (B6) checks the German variants against the official Bundestag results.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field

import numpy as np


# ----------------------------------------------------------------------------------------------- basic methods
def _round_sl(q: float) -> int:
    """Standard rounding (x.5 rounds up; an exact tie is a lot in law and practically never occurs)."""
    return int(math.floor(q + 0.5))


def divisor(votes: dict, seats: int, method: str = "sainte_lague") -> dict:
    """Divisor apportionment of ``seats`` among ``votes`` {key: votes}. Exact (rank-index / highest averages)."""
    keys = [k for k, v in votes.items() if v > 0]
    out = {k: 0 for k in votes}
    if seats <= 0 or not keys:
        return out
    if method == "dhondt":
        div = lambda n: n + 1.0
    else:
        div = lambda n: n + 0.5
    import heapq
    heap = [(-votes[k] / div(0), i, k) for i, k in enumerate(keys)]
    heapq.heapify(heap)
    for _ in range(seats):
        q, i, k = heapq.heappop(heap)
        out[k] += 1
        heapq.heappush(heap, (-votes[k] / div(out[k]), i, k))
    return out


def largest_remainder(votes: dict, seats: int) -> dict:
    tot = sum(votes.values())
    if tot <= 0:
        return {k: 0 for k in votes}
    q = {k: seats * v / tot for k, v in votes.items()}
    out = {k: int(math.floor(x)) for k, x in q.items()}
    for k in sorted(q, key=lambda k: -(q[k] - out[k]))[: seats - sum(out.values())]:
        out[k] += 1
    return out


def fptp(seat_votes: dict, rng=None):
    """``seat_votes`` {party: votes} for one seat -> winning party."""
    best = max(seat_votes.values())
    top = [p for p, v in seat_votes.items() if v == best]
    if len(top) > 1 and rng is not None:
        return top[int(rng.integers(len(top)))]
    return top[0]


def two_round(seat_votes: dict, second_round_votes=None):
    """Majority run-off: a candidate with > 50% wins outright; otherwise the top two go to ``second_round_votes``
    (a callable taking the pair and returning {party: votes}); without it, the plurality leader wins."""
    tot = sum(seat_votes.values())
    order = sorted(seat_votes, key=seat_votes.get, reverse=True)
    if tot and seat_votes[order[0]] > tot / 2 or second_round_votes is None or len(order) < 2:
        return order[0]
    r2 = second_round_votes(order[:2])
    return max(r2, key=r2.get)


# ----------------------------------------------------------------------------------------------- MMP
@dataclass
class MMPRule:
    name: str = "germany_2023"
    seats: int = 630                  # 598 base for germany_2013/2020 (house then grows); fixed for germany_2023
    threshold: float = 0.05
    basic_mandates: int = 3
    exempt: tuple = ()                # minority parties exempt from threshold and basic-mandate clause
    method: str = "sainte_lague"
    unbalanced_overhang: int = 0      # germany_2020: 3
    max_seats: int = 2000


@dataclass
class MMPResult:
    seats: dict                         # party -> total seats
    house: int
    by_region: dict = field(default_factory=dict)      # region -> party -> seats
    constituency: dict = field(default_factory=dict)   # party -> constituency seats won
    seated_constituency: dict = field(default_factory=dict)   # party -> constituency winners seated
    uncovered: list = field(default_factory=list)      # germany_2023: (constituency, party) winners not seated
    overhang: dict = field(default_factory=dict)       # party -> overhang seats (germany_2013/2020 stage 1)
    balance: int = 0                                   # seats added above the base
    qualified: list = field(default_factory=list)
    minimum: dict = field(default_factory=dict)


def _qualified(list_votes_nat: dict, const_wins: dict, rule: MMPRule) -> list:
    tot = sum(list_votes_nat.values())
    return [p for p, v in list_votes_nat.items()
            if p in rule.exempt or (tot and v / tot >= rule.threshold) or const_wins.get(p, 0) >= rule.basic_mandates]


def mmp_allocate(list_votes: dict, winners: list, rule: MMPRule, region_pop: dict | None = None) -> MMPResult:
    """German-style MMP.

    ``list_votes``  {region: {party: list votes}}
    ``winners``     [(constituency id, region, party, first-vote share)], one per constituency; party ``None`` or a
                    name starting with "IND" marks an independent (seat kept, taken off the total)
    ``region_pop``  {region: population} for the stage-1 quotas (germany_2013/2020)
    """
    regions = list(list_votes)
    nat = {}
    for r in regions:
        for p, v in list_votes[r].items():
            nat[p] = nat.get(p, 0) + v
    const = {}
    const_rp = {r: {} for r in regions}
    indep = 0
    for cid, r, p, sh in winners:
        if p is None or str(p).upper().startswith("IND"):
            indep += 1
            continue
        const[p] = const.get(p, 0) + 1
        const_rp[r][p] = const_rp[r].get(p, 0) + 1
    qual = _qualified(nat, const, rule)
    natq = {p: nat[p] for p in qual}

    if rule.name in ("germany_2013", "germany_2020"):
        if region_pop is None:
            raise ValueError("region_pop needed for the stage-1 seat quotas")
        quota = divisor(region_pop, rule.seats - indep, rule.method)
        minimum = {p: 0 for p in qual}
        quota_sum = {p: 0 for p in qual}
        overhang = {p: 0 for p in qual}
        min_rp = {r: {} for r in regions}
        for r in regions:
            lv = {p: v for p, v in list_votes[r].items() if p in qual}
            alloc = divisor(lv, quota[r], rule.method)
            for p in qual:
                q = alloc.get(p, 0)
                c = const_rp[r].get(p, 0)
                if rule.name == "germany_2013":
                    m = max(q, c)
                else:
                    m = max(c, math.ceil((q + c) / 2)) if (q or c) else 0
                min_rp[r][p] = m
                minimum[p] += m
                quota_sum[p] += q
                overhang[p] += max(0, c - q)
        if rule.name == "germany_2020":
            minimum = {p: max(minimum[p], quota_sum[p]) for p in qual}
        house = rule.seats - indep
        while True:
            alloc = divisor(natq, house, rule.method)
            short = sum(max(0, minimum[p] - alloc[p]) for p in qual)
            if short <= rule.unbalanced_overhang or house >= rule.max_seats:
                break
            house += 1
        seats = {p: max(alloc[p], minimum[p]) for p in qual}
        # second sub-distribution: party seats to regional lists, each list at least its stage-1 minimum
        by_region = {r: {} for r in regions}
        for p in qual:
            lv = {r: list_votes[r].get(p, 0) for r in regions}
            n = seats[p]
            mins = {r: (min_rp[r][p] if rule.name == "germany_2020" else const_rp[r].get(p, 0)) for r in regions}
            k = n
            while True:
                a = divisor(lv, k, rule.method)
                a = {r: max(a[r], mins[r]) for r in regions}
                if sum(a.values()) >= n or k > n + 200:
                    break
                k += 1
            # reduce if the minima pushed above n (take from the lowest-priority lists)
            while sum(a.values()) > n:
                cand = [r for r in regions if a[r] > mins[r]]
                if not cand:
                    break
                r = min(cand, key=lambda r: lv[r] / (a[r] - 0.5) if a[r] > 0 else 1e18)
                a[r] -= 1
            for r in regions:
                by_region[r][p] = a[r]
        res = MMPResult(seats=seats, house=sum(seats.values()) + indep, by_region=by_region, constituency=const,
                        seated_constituency={p: const.get(p, 0) for p in qual}, overhang=overhang,
                        balance=sum(seats.values()) + indep - rule.seats, qualified=qual, minimum=minimum)
        return res

    # germany_2023: fixed house, Zweitstimmendeckung
    house = rule.seats - indep
    seats = divisor(natq, house, rule.method)
    by_region = {r: {} for r in regions}
    seated = {p: 0 for p in qual}
    uncovered = []
    for p in qual:
        lv = {r: list_votes[r].get(p, 0) for r in regions}
        a = divisor(lv, seats[p], rule.method)
        for r in regions:
            by_region[r][p] = a[r]
            wins = sorted([(sh, cid) for cid, rr, pp, sh in winners if rr == r and pp == p], reverse=True)
            for i, (sh, cid) in enumerate(wins):
                if i < a[r]:
                    seated[p] += 1
                else:
                    uncovered.append((cid, p))
    for cid, r, p, sh in winners:      # winners of parties that did not qualify do not sit either (unless independent)
        if p is not None and not str(p).upper().startswith("IND") and p not in qual:
            uncovered.append((cid, p))
    return MMPResult(seats=seats, house=house + indep, by_region=by_region, constituency=const, seated_constituency=seated,
                     uncovered=uncovered, qualified=qual, minimum={})


RULES = {
    "germany_2013": MMPRule("germany_2013", seats=598),
    "germany_2020": MMPRule("germany_2020", seats=598, unbalanced_overhang=3),
    "germany_2023": MMPRule("germany_2023", seats=630),
}
