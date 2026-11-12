"""T-0111 step 3e (A-PO-K5): the spread the campaign parts add to party shares, by Monte Carlo on the 1955-12 state.

Each repetition runs the campaign window months (politics only, no other engine) twice from the same state and the same sentiment-noise stream:
without the campaign (no drawn events, no x2 on window news, no momentum) and with it. The difference in the party's log national share at the vote,
plus the momentum shift (both in utility units, as sigma_nat is), is the campaign's contribution to the national error; the division residual is the
same difference by division less the national one. The added variance is subtracted from the fitted sigma_nat and sigma_div (sigma_new^2 = sigma^2 - added).

    PYTHONPATH=. python tools/measure_campaign_spread.py [reps] [election_label]
"""
from __future__ import annotations

import sys

import numpy as np

from kerala_sim import paths
from kerala_sim.politics import campaign, community, regional, wings
from kerala_sim.politics.params import DIVS
from kerala_sim.politics.world import PoliticalWorld

STATE = paths.RUNS / "world-1955-01_1955-12-steer-s1955" / "world_approved" / "politics"


def prepared() -> PoliticalWorld:
    pw = PoliticalWorld.load(STATE)
    regional.dated_corrections(pw, "1956-01")
    community.seed(pw, "1956-01")
    wings.seed_wings(pw, "1956-01")
    pw.apply_shock({"id": "m", "engine": "politics", "type": "party_found", "from_movement": "canara", "years": [1956]}, 1956, None, force=True)
    return pw


def shares(pw):
    """(national shares (NP,), division shares (4, NP)) of the expected vote, every active party standing."""
    sh, v = pw.intention_cells()
    w = v[..., None] * sh
    nat = w.sum((0, 1, 2, 3))
    out = np.zeros((len(DIVS), nat.size))
    for d in range(len(DIVS)):
        m = pw.E.div == d
        out[d] = w[m].sum((0, 1, 2, 3)) / max(w[m].sum(), 1e-12)
    return nat / nat.sum(), out


def run(pw0, election: str, seed: int, with_campaign: bool):
    c = campaign.cfg()
    pw = pw0.copy()
    rng = np.random.default_rng(seed)               # the sentiment noise: the same in both runs
    rng_e = np.random.default_rng(seed + 10_000)    # the campaign draws: only used with the campaign
    news, prev, mom = [], None, {}
    y, m0 = int(election[:4]), int(election[5:7])
    labels = [f"{y}-{m:02d}" for m in range(1, m0 + 1)]
    for lab in labels:
        pw.year = float(y) + (int(lab[5:7]) - 1) / 12
        win = campaign.window(lab, election)
        if with_campaign and win:
            for n, e in enumerate(campaign.draw_events(pw, lab, rng_e, pw.intention())):
                news.append({"event": e["event"], "left": int(e["months"]), "start": lab})
                campaign.kick(pw, e["event"], float(c["campaign_news_mult"]))
        evs = [({**it["event"], "mult": float(c["campaign_news_mult"])} if (with_campaign and win and campaign.window(it["start"], election)) else it["event"]) for it in news]
        for it in news:
            it["left"] -= 1
        news = [it for it in news if it["left"] > 0]
        pw.step(1 / 12, {"events": evs, "policy_effects": list(pw.policies_in_force)}, rng, auto=False, legitimacy=pw.legitimacy())
        campaign.decay(pw, 1 / 12)
        if with_campaign and win:
            now = pw.intention()
            mom = campaign.momentum(prev, now)
            prev = now
    nat, div = shares(pw)
    keys = pw.keys()
    return keys, nat, div, np.array([mom.get(k, 0.0) for k in keys])


def main(reps: int = 100, election: str = "1956-02") -> dict:
    pw0 = prepared()
    keys, base_nat, _, _ = run(pw0, election, 0, False)
    big = [i for i, k in enumerate(keys) if base_nat[i] >= 0.05]
    e_nat, e_div = [], []
    for r in range(reps):
        _, n0, d0, _ = run(pw0, election, r, False)
        _, n1, d1, mom = run(pw0, election, r, True)
        en = np.log(np.maximum(n1, 1e-9)) - np.log(np.maximum(n0, 1e-9)) + mom        # utility-scale national shift (news path + momentum)
        ed = (np.log(np.maximum(d1, 1e-9)) - np.log(np.maximum(d0, 1e-9))) - (np.log(np.maximum(n1, 1e-9)) - np.log(np.maximum(n0, 1e-9)))[None, :]
        e_nat.append(en)
        e_div.append(ed)
    e_nat, e_div = np.array(e_nat), np.array(e_div)
    w = base_nat[big] / base_nat[big].sum()
    v_nat = float((w * e_nat[:, big].var(0)).sum())
    v_div = float(np.mean([e_div[:, d, big].var(0).mean() for d in (0, 1, 2)]))        # the three divisions that have all the big parties
    P = pw0.P
    out = {"reps": reps, "election": election, "added_sd_nat": v_nat ** 0.5, "added_sd_div": v_div ** 0.5,
           "sigma_nat_old": P["sigma_nat"], "sigma_div_old": P["sigma_div"],
           "sigma_nat_new": max(0.0, P["sigma_nat"] ** 2 - v_nat) ** 0.5, "sigma_div_new": max(0.0, P["sigma_div"] ** 2 - v_div) ** 0.5,
           "per_party_sd": {keys[i]: float(e_nat[:, i].std()) for i in big}, "mean_shift": {keys[i]: float(e_nat[:, i].mean()) for i in big}}
    return out


if __name__ == "__main__":
    import json
    a = sys.argv[1:]
    print(json.dumps(main(int(a[0]) if a else 100, a[1] if len(a) > 1 else "1956-02"), indent=1))
