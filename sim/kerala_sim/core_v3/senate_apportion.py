"""Senate reapportionment after a census (V3-344; 1963 builds A16, user 2026-12-06).

The elected Senate has 35 seats over four divisions (`legislature/senate.yaml`): the 1953 split is Travancore 16, Malabar 11, Cochin 4, Canara 4. A census can
move the shares. `largest_remainder` gives the Hare split of the 35 seats on division populations; `division_pops` reads v3's persons by division (the run's
`vitals.division_pop`); `transition` turns a target split into the seats a half renewal elects, given the seats the other half keeps (a division cannot lose
a sitting senator, so an overhang waits for the next renewal). The lever `leg.senate.reapportion` (0 before 1963-01) applies the split at the renewals
while it is 1: set it to 1 from the renewal's month and back to 0 after it (the Delimitation Commission's report, or an amendment: a canon question).
Nominated seats (15) are not apportioned."""
from __future__ import annotations

DIVS = ("travancore", "cochin", "malabar", "canara")
SPLIT_1953 = {"travancore": 16, "cochin": 4, "malabar": 11, "canara": 4}


def largest_remainder(pops: dict, seats: int = 35) -> dict:
    """The Hare / largest-remainder split of `seats` over the divisions' populations (ties to the larger population)."""
    tot = float(sum(pops[d] for d in DIVS))
    quota = {d: seats * float(pops[d]) / tot for d in DIVS}
    out = {d: int(quota[d]) for d in DIVS}
    order = sorted(DIVS, key=lambda d: (quota[d] - out[d], pops[d]), reverse=True)
    for d in order[: seats - sum(out.values())]:
        out[d] += 1
    return out


def division_pops(sim) -> dict:
    """Persons by division from v3's cells (travancore, cochin, malabar, canara; the islands are empty in 1961)."""
    import numpy as np
    p = np.asarray(sim.state.cells.persons, float)
    d = p.reshape(p.shape[0], -1).sum(1)
    return {k: float(d[i]) for i, k in enumerate(("travancore", "cochin", "malabar", "canara"))}


def transition(target: dict, kept: dict, retiring: int) -> dict:
    """Seats each division's election fills at a half renewal: target less the seats it keeps, never below 0, and summing to `retiring` (an overhang is taken
    from the divisions with the biggest overhang first, a shortfall given to the biggest gaps)."""
    new = {d: max(0, target[d] - kept.get(d, 0)) for d in DIVS}
    while sum(new.values()) > retiring:
        d = max((x for x in DIVS if new[x] > 0), key=lambda x: (new[x] / max(target[x], 1), new[x]))
        new[d] -= 1
    while sum(new.values()) < retiring:
        d = max(DIVS, key=lambda x: (target[x] - kept.get(x, 0) - new[x], target[x]))
        new[d] += 1
    return new
