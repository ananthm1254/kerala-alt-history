"""Kerala at the Melbourne Olympics (22 November - 8 December 1956): the first Kerala Olympic team.

F5 (a) of timeline/1956/_year.md (approved 2026-11-12): a small team in athletics, hockey and swimming, results drawn; no football
(Kerala did not qualify). The World's sport engine has only domestic football, so this is a discrete event run (seed 1956,
run id games-1956-s1956), drawn at the batch approval (decision 3, user 2026-11-13: "Approve as recommended"). A-SPG7..9 (weak),
sim/ENGINES.md.

Real anchors (R; Wikipedia "Field hockey at the 1956 Summer Olympics", olympedia.org/results/35641, read 2026-11-13): twelve teams,
23 November - 6 December; India gold without conceding a goal, Pakistan silver, the United Team of Germany bronze; the Netherlands
withdrew over Hungary; India beat the United States 16-0; Malaya, Kenya, the United States and Afghanistan played for places 5-8.
India's only medal of the Games was the hockey gold (research/real/1956.md, Melbourne row).
"""
from __future__ import annotations

import json

import numpy as np

from kerala_sim import paths
from kerala_sim.monthly import kits

RUN = "games-1956-s1956"
SEED = 1956

# A-SPG7 (weak): hockey strength on one Elo scale, ordered by the real 1956 result (India, Pakistan, Germany; then the semifinal
# and classification teams; the United States lost 16-0 to India). Kerala, a minor hockey country with no international record,
# sits with the weakest teams.
ELO = {"India": 1950, "Pakistan": 1850, "Germany": 1750, "Great Britain": 1650, "Australia": 1620, "Belgium": 1600,
       "New Zealand": 1600, "Kenya": 1520, "Malaya": 1500, "Singapore": 1450, "Afghanistan": 1450, "United States": 1350,
       "Kerala": 1430}
# A-SPG8 (weak): Kerala, as a thirteenth entry, is drawn into a pool of three with two of the nine teams that won no medal.
POOL_FROM = ["Great Britain", "Australia", "Belgium", "New Zealand", "Kenya", "Malaya", "Singapore", "Afghanistan", "United States"]
# A-SPG9 (weak): India won no medal outside hockey; a Kerala entrant's medal chance is 1 in 100 and a final 1 in 15 (athletics)
# or 1 in 20 (swimming).
ENTRANTS = {"athletics": 4, "swimming": 2}
P_MEDAL = 0.01
P_FINAL = {"athletics": 1 / 15, "swimming": 1 / 20}


def hockey(rng) -> dict:
    opp = [str(x) for x in rng.choice(POOL_FROM, size=2, replace=False)]
    teams = ["Kerala"] + opp
    pts = {t: 0 for t in teams}; gd = {t: 0 for t in teams}; games = []
    for i in range(3):
        for j in range(i + 1, 3):
            a, b = teams[i], teams[j]
            ga, gb = kits.match(rng, ELO[a], ELO[b], home_adv=0)
            games.append(f"{a} {ga}-{gb} {b}")
            gd[a] += ga - gb; gd[b] += gb - ga
            pts[a] += 2 if ga > gb else 1 if ga == gb else 0
            pts[b] += 2 if gb > ga else 1 if ga == gb else 0
    order = sorted(teams, key=lambda t: (pts[t], gd[t], rng.random()), reverse=True)
    return {"pool": teams, "games": games, "points": pts, "goal_difference": gd,
            "kerala_place_in_pool": order.index("Kerala") + 1,
            "note": "a pool winner would have met a medal team in the semifinal; Kerala's pool place ends its tournament unless first"}


def individual(rng) -> dict:
    out = {}
    for sport, n in ENTRANTS.items():
        medal = rng.random(n) < P_MEDAL
        final = rng.random(n) < P_FINAL[sport]
        out[sport] = {"entrants": n, "medals": int(medal.sum()), "finalists": int((final | medal).sum())}
    return out


def main() -> dict:
    rng = np.random.default_rng(SEED)
    res = {"run": RUN, "seed": SEED, "games": "Melbourne 1956", "hockey": hockey(rng), "individual": individual(rng)}
    # A-SPG9b (weak), drawn last so the draws above are unchanged: an outsider's medal is more often bronze
    for sport, r in res["individual"].items():
        r["medal_colours"] = [str(x) for x in rng.choice(["gold", "silver", "bronze"], size=r["medals"], p=[0.2, 0.3, 0.5])]
    out = paths.RUNS / RUN
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
