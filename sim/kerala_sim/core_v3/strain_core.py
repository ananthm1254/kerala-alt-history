"""strain_core (V3-432, 1964 builds A33): coalition and backbench strain.

Replaces the rare binary party-split draw with a risk that rises with named grievances, as Gemini's 1964 note asked (A33). Every number is a dated lever (`strain.*`);
switch `strain.on` (0 before 1964-01). Off: nothing is read, the kernel is untouched (approved years replay).

Grievance by body b (landholders, the Church, the NSS ...) g_b(t) in [0, 1]: each `strain.acts` row {id, body, from, w, peak, hl} starts at 0.4 w in its `from` month, rises to w at `peak`
(an Act's deadline: the unaided schools' closing in 1966-06) and decays after with half-life `hl` months; plus the education core's aided-management agitation index
(`hist['edu_agit']`) times `strain.edu_read` on the bodies named in `strain.edu_bodies`, plus the hutment purchases' pressure on `landholders`.
Community strain S_c = 1 - prod_b (1 - g_b reach[b][c]) (`strain.reach`). Each Government backbencher (not a minister) of community c is `strain.revolt_gain` x S_c more likely
to vote against the whip or abstain on a division (the kernel's rebel draw, `votes.division`: `P['rebel_strain']`), and the no-confidence hazard grows by (1 + `strain.nc_gain` x risk).
Risk = expected backbench revolts / the Government's majority margin in seats (cap 1.5). When risk crosses `strain.halt_risk` the run halts ("strain") with the numbers;
it re-arms below `strain.halt_rearm` x the threshold. The engine never acts on it: the user decides the Government's response (concession, reshuffle, a bill held back) in the steer.
Published: `hist['strain']` {label, g, S, risk, expected_revolts, margin_seats, halted}."""
from __future__ import annotations

import math
import re


def _g_row(row: dict, label: str) -> float:
    y0, m0 = int(row["from"][:4]), int(row["from"][5:7])
    t = (int(label[:4]) * 12 + int(label[5:7])) - (y0 * 12 + m0)
    if t < 0:
        return 0.0
    pk = row.get("peak") or row["from"]
    tp = (int(pk[:4]) * 12 + int(pk[5:7])) - (y0 * 12 + m0)
    w = float(row["w"])
    if t <= tp:
        return w * (1.0 if tp <= 0 else 0.4 + 0.6 * t / tp)
    return w * 0.5 ** ((t - tp) / max(float(row.get("hl", 24)), 1e-6))


def _on(sim) -> bool:
    return "strain.on" in sim.levers.t and float(sim.L("strain.on")) > 0.0


def compute(sim, leg) -> dict:
    """The month's grievances, community strain, expected revolts and risk (pure: no state written)."""
    L, label = sim.L, sim.state.label
    g: dict = {}
    for row in L("strain.acts") or []:
        g[row["body"]] = g.get(row["body"], 0.0) + _g_row(row, label)
    edu = float(sim.state.hist.get("edu_agit", 0.0)) * float(L("strain.edu_read"))
    for b in L("strain.edu_bodies") or []:
        g[b] = g.get(b, 0.0) + edu
    hut = float(sim.state.hist.get("land_hutment_lakh", 0.0)) * float(L("strain.hutment_read"))
    if hut > 0.0:
        g["landholders"] = g.get("landholders", 0.0) + hut
    g = {b: min(1.0, v) for b, v in g.items()}
    reach = L("strain.reach") or {}
    calm = reshuffle_calm(sim, leg, reach)
    for b, c in calm.items():
        if b in g:
            g[b] *= 1.0 - c
    S: dict = {}
    for c in {c for r in reach.values() for c in r}:
        q = 1.0
        for b, r in reach.items():
            q *= 1.0 - g.get(b, 0.0) * float(r.get(c, 0.0))
        S[c] = 1.0 - q
    house = leg.house
    gain = float(L("strain.revolt_gain"))
    extra = {c: min(1.0, gain * s) for c, s in S.items()}
    exp = 0.0
    for m in house.voting():
        if (house.parties.get(m.party) or {}).get("gov") and not m.minister:
            exp += extra.get(m.community, 0.0)
    gov, need = house.gov_seats(), house.size() // 2 + 1
    margin = max(gov - need + 1, 1)                  # seats the Government can lose before it loses the House
    risk = min(1.5, exp / margin)
    return {"g": g, "S": S, "extra": extra, "expected_revolts": exp, "margin_seats": margin, "risk": risk, **({"calm": calm} if calm else {})}


_SWORN = re.compile(r"^(\d{4})-(\d{2}): (.+?) \([^()]*, [^()]*\) is sworn in as minister for (.+)$")


def reshuffle_calm(sim, leg, reach: dict) -> dict:
    """1965 builds B2 (V3-460): the share by which each body's grievance is lowered by ministers of its community newly brought into the cabinet
    (`strain.reshuffle_calm` a minister, 0 before 1965-01). A minister counts when the legislature core's record shows them sworn in by appointment (the steer's
    `cabinet`), they still hold office, and the body reaches their community by `strain.calm_min_reach` or more; the effect halves every `strain.calm_hl` months
    from the swearing in, and is capped at `strain.calm_cap` a body. `strain.calm_portfolios` [] = any portfolio."""
    if "strain.reshuffle_calm" not in sim.levers.t or float(sim.L("strain.reshuffle_calm")) <= 0.0:
        return {}
    per, label = float(sim.L("strain.reshuffle_calm")), sim.state.label
    now = int(label[:4]) * 12 + int(label[5:7])
    ports = sim.L("strain.calm_portfolios") or []
    sitting = {m.name: m for m in leg.house.voting() if m.minister and (leg.house.parties.get(m.party) or {}).get("gov")}
    sworn: dict = {}
    for line in getattr(getattr(sim, "legislature", None), "log", []):
        z = _SWORN.match(line)
        if z:
            sworn[z.group(3)] = int(z.group(1)) * 12 + int(z.group(2))
    out: dict = {}
    for name, t0 in sworn.items():
        m = sitting.get(name)
        if m is None or t0 > now or (ports and m.minister not in ports):
            continue
        d = per * 0.5 ** ((now - t0) / float(sim.L("strain.calm_hl")))
        for b, r in reach.items():
            if float(r.get(m.community, 0.0)) >= float(sim.L("strain.calm_min_reach")):
                out[b] = out.get(b, 0.0) + d
    cap = float(sim.L("strain.calm_cap"))
    return {b: min(cap, v) for b, v in out.items()}


def split_risk(sim, st: dict, risk: float) -> None:
    """1965 builds F3 (V3-463): strain at or above `strain.split_thresh` for two months running flags a party split (once; re-arms when strain falls below)."""
    if "strain.split_halt_on" not in sim.levers.t or float(sim.L("strain.split_halt_on")) <= 0.0:
        return
    thr = float(sim.L("strain.split_thresh"))
    if risk < thr:
        st["split_n"], st["split_done"] = 0, False
        return
    st["split_n"] = st.get("split_n", 0) + 1
    if st["split_n"] >= 2 and not st.get("split_done"):
        st["split_done"] = True
        sim.m.setdefault("halts", []).append(("split_risk", "KSC split risk: strain %.2f has held at or above %.2f for %d months. Choose in the steer: (a) concede (a concession lever, or a bill held or withdrawn); "
            "(b) reshuffle (`cabinet`); or (c) accept a central-Travancore dissident slate at the next general election: `found_party: [{id: ksc_dissidents, name: ..., from: %s, divisions: [travancore, cochin], "
            "base_share: 0.08, parent: kerala_state_congress}]`" % (risk, thr, st["split_n"], sim.state.label)))


def apply(sim, leg) -> None:
    """Called by LegislatureCore.step before the kernel sits: set the kernel's strain knobs and raise the halt."""
    h, label = sim.state.hist, sim.state.label
    if not _on(sim):
        if "rebel_strain" in leg.P:
            leg.P["rebel_strain"] = {}
            leg.P["no_confidence"]["risk"] = 0.0
        return
    r = compute(sim, leg)
    leg.P["rebel_strain"] = r["extra"]
    leg.P["no_confidence"]["risk_k"] = float(sim.L("strain.nc_gain"))
    leg.P["no_confidence"]["risk"] = r["risk"]
    st = h.setdefault("strain", {"armed": True, "series": []})
    thr = float(sim.L("strain.halt_risk"))
    halted = False
    if st["armed"] and r["risk"] >= thr:
        st["armed"] = False
        halted = True
        top = sorted(r["g"].items(), key=lambda kv: -kv[1])
        sim.m.setdefault("halts", []).append(("strain", "coalition and backbench strain: risk %.2f of the Government's majority margin (%d seats; about %.1f backbench revolts expected a division); "
            "grievance by body %s; by community %s. The engine does not act: choose the Government's response in the steer (a concession lever, a bill held or withdrawn, a reshuffle, "
            "or take the risk)" % (r["risk"], r["margin_seats"], r["expected_revolts"], ", ".join(f"{b} {v:.2f}" for b, v in top), ", ".join(f"{c} {v:.2f}" for c, v in sorted(r["S"].items(), key=lambda kv: -kv[1])))))
    elif not st["armed"] and r["risk"] < thr * float(sim.L("strain.halt_rearm")):
        st["armed"] = True
    st["series"] = (st["series"] + [{"label": label, "risk": round(r["risk"], 4), "expected_revolts": round(r["expected_revolts"], 2), "g": {b: round(v, 3) for b, v in r["g"].items()}, "halted": halted}])[-60:]
    sim.m["strain"] = {"risk": r["risk"], "g": r["g"], "S": r["S"], "expected_revolts": r["expected_revolts"]}
    split_risk(sim, st, r["risk"])


# ---------------------------------------------------------------- A32 (V3-433): food agitation
def food_level(sim) -> float:
    """V3-433 (A32, Long-range C, 1964-66): the month's food-agitation intensity, 0 when `food.on` is 0 (before 1964-01). Read by hartals_core.after (extra protest days, which
    justice_core also sees) and published in `hist['food_agit']`. The open-market rice price p (the Rust paddy price, else v3's rice index) against its trailing 12-month mean: spike =
    max(0, p / trail - 1); the ration cut = max(0, 1 - ration_frac) (issued over entitled). Target x = `food.price_k` x spike + `food.ration_k` x cut; level = max(x, `food.decay` x last level)
    (agitation fades slowly after the price falls), cap 1.5. Above `food.halt_level` an emergency halt ('food') fires once and re-arms below 0.7 of it: the engine flags, the user decides
    (a ration restoration or a price band, wheat allotment, buffer release, or take the risk)."""
    h, m, L = sim.state.hist, sim.m, sim.L
    if "food.on" not in sim.levers.t or float(L("food.on")) <= 0.0:
        return 0.0
    z = h.setdefault("food_agit", {"ring": [], "level": 0.0, "armed": True, "spike": 0.0, "cut": 0.0})
    p = h.get("rs_ration_cost_rel")
    if p is None and m.get("p") is not None:
        p = float(m["p"][0])
    ring = z["ring"]
    spike = 0.0
    if p is not None:
        p = float(p)
        if len(ring) >= int(L("food.min_months")):
            trail = sum(ring[-12:]) / len(ring[-12:])
            spike = max(0.0, p / max(trail, 1e-9) - 1.0)
        z["ring"] = (ring + [p])[-12:]
    cut = max(0.0, 1.0 - float(m.get("ration_frac", 1.0)))
    x = float(L("food.price_k")) * spike + float(L("food.ration_k")) * cut
    lvl = min(1.5, max(x, float(L("food.decay")) * z["level"]))
    z.update(level=lvl, spike=spike, cut=cut)
    thr = float(L("food.halt_level"))
    if z["armed"] and lvl >= thr:
        z["armed"] = False
        m.setdefault("halts", []).append(("food", "food agitation: intensity %.2f (limit %.2f); the open-market rice price is %.1f%% over its 12-month mean and the ration issued is %.0f%% of the entitlement. "
            "The engine does not act: choose the response in the steer (restore the ration, a wheat allotment, a procurement or buffer release, a price ceiling) or ride it out" % (lvl, thr, 100 * spike, 100 * (1 - cut))))
    elif not z["armed"] and lvl < 0.7 * thr:
        z["armed"] = True
    return lvl
