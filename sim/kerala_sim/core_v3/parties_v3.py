"""parties_v3 (1965 builds F4, V3-464): parties the steer founds (`found_party: [{id, name, from, divisions, base_share, absorb, parent, short}]`).

The new party joins the political world in month `from` (lever politics.found_party.on). It is regional by construction: organisation only in `divisions`, a prohibitive
utility elsewhere (the TTNC's device), so it survives a redelimitation. Its position, ties and language plank come from the party it absorbs (which goes inactive and hands
it all its identifiers), else from `parent` (a splinter), else from the voters of its divisions. Its valence is solved so that its expected vote in those divisions is
`base_share`. Rolls (E.W) are untouched; identifiers are only moved, so their sum is unchanged."""
from __future__ import annotations

import numpy as np

from ..politics import parties, vote
from ..politics.params import DIVS


def schedule(sim, spec: dict) -> None:
    missing = [k for k in ("id", "name", "from", "divisions", "base_share") if not spec.get(k)]
    bad = [d for d in spec.get("divisions") or [] if d not in DIVS]
    if missing or bad or not 0.0 < float(spec.get("base_share") or 0.0) < 0.9:
        raise ValueError(f"found_party {spec.get('id')!r}: missing {missing}, unknown divisions {bad}, or base_share outside (0, 0.9)")
    q = sim.state.hist.setdefault("found_party_queue", [])
    q[:] = [x for x in q if x["id"] != spec["id"]] + [{**spec, "from": str(spec["from"])[:7]}]


def step(sim, core) -> None:
    q = sim.state.hist.get("found_party_queue")
    if not q or float(sim.L("politics.found_party.on")) <= 0.0:
        return
    for spec in [x for x in q if x["from"] <= sim.state.label]:
        found(core.pw, spec, int(sim.state.label[:4]))
        q.remove(spec)
        sim.state.hist.setdefault("founded_parties", []).append({**spec, "label": sim.state.label})


def division_share(pw, j: int, mask: np.ndarray) -> float:
    stand = np.array([p.active for p in pw.parties])[None, :].repeat(len(pw.E.seats), 0)
    c = vote.seat_votes(pw, pw.parties, stand, None, system="fptp")["const"][mask]
    return float(c[:, j].sum() / c.sum())


def found(pw, spec: dict, year: int):
    key, divs, share = spec["id"], list(spec["divisions"]), float(spec["base_share"])
    if key in pw.keys():
        raise ValueError(f"found_party: {key!r} exists")
    absorb = pw.party(spec["absorb"]) if spec.get("absorb") else None
    model = absorb or (pw.party(spec["parent"]) if spec.get("parent") else None)
    mask = np.isin(pw.E.div, [DIVS.index(d) for d in divs])
    if model is not None and model.pos is not None:
        pos, tie, lang = model.pos.copy(), model.tie.copy(), list(model.lang)
    else:
        W = pw.E.W[mask]
        pos = (pw.X[mask] * W[..., None]).sum((0, 1, 2, 3)) / W.sum()
        tie, lang = np.zeros_like(pw.parties[0].tie), [0.0, 0.0]
    p = parties.Party(key=key, name=spec["name"], short=spec.get("short") or key[:4].upper(), pos=pos, anchor=pos.copy(), rule="sticker",
                      tie=tie, lang=lang, org={d: (0.4 if d in divs else 0.0) for d in DIVS},
                      alpha_div={d: -50.0 for d in DIVS if d not in divs}, founded=year)
    n0 = len(pw.parties)
    pid_from = {}
    if absorb is not None:
        pid_from[absorb.key] = 1.0
    pw._add_party(p, pid_from)
    if absorb is not None:
        absorb.active = False
    parent = spec.get("parent")
    for k in list(pw.PID):                                       # identifiers move in the named divisions only (a splinter draws on its parent alone)
        if k == key or (parent and k != parent):
            continue
        moved = np.where(mask[:, None, None, None], pw.PID[k] * share, 0.0)
        pw.PID[k] = pw.PID[k] - moved
        pw.PID[key] = pw.PID[key] + moved
    if getattr(pw, "lb_local", None) is not None and np.shape(pw.lb_local)[1] == n0:
        pw.lb_local = np.concatenate([pw.lb_local, np.zeros((len(pw.lb_local), 1))], axis=1)
    lo, hi = -8.0, 8.0
    for _ in range(30):
        p.alpha = 0.5 * (lo + hi)
        if division_share(pw, n0, mask) > share:
            hi = p.alpha
        else:
            lo = p.alpha
    return p
