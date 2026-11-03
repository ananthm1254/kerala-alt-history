"""Kerala at the 2nd Asian Games (Manila, 1-9 May 1954) and the Commonwealth Games (Vancouver, 30 July - 7 August 1954).

F1 (a) and F2 (a) of timeline/1954/_year.md, approved 2026-11-03: a Kerala team at each, results drawn. The World's sport
engine has only domestic football, so this is a discrete event run (seed 1954, run id games-1954-s1954). A-SPG1..6 (weak),
sim/ENGINES.md. Real anchors (research/real/1954.md item 14, [S]): India at Manila 5 G, 4 S, 8 B; India at football beat
Japan 3-2 and lost 0-4 to Indonesia; India at Vancouver: four athletes in athletics, no medal (Wikipedia, India at the
1954 British Empire and Commonwealth Games).
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from kerala_sim import paths
from kerala_sim.monthly import kits

RUN = "games-1954-s1954"
SEED = 1954
INDIA_POP_1951_M = 361.1          # census of India 1951 (R)
INDIA_MANILA = {"gold": 5, "silver": 4, "bronze": 8}
SHARE_ATH_SWIM = 0.6              # A-SPG2 (weak): share of India's Manila medals in the sports Kerala enters
DEV_FACTOR = 1.5                  # A-SPG3 (weak): Kerala's sports base (schools, clubs, the Defence Force) per head against India's
# A-SPG4 (weak): football strength on one Elo scale with India 1500, from India's real results (3-2 Japan, 0-4 Indonesia) and the
# medal order (Republic of China gold, Burma bronze over Indonesia); Kerala 100 below India (a league of eight clubs)
ELO = {"India": 1500, "Japan": 1470, "Indonesia": 1640, "Burma": 1650, "Republic of China": 1700, "Kerala": 1400}
VANCOUVER_P_MEDAL = 0.03          # A-SPG6 (weak): India's four athletes won none; a medal a Kerala entrant at most 1 in 30


def kerala_pop_m() -> float:
    rows = list(csv.DictReader(open(paths.RUNS / "world-1954-01_1954-12-steer-s1954" / "indicators.csv", encoding="utf-8")))
    return float(rows[0]["population_m"])


def medals(rng, lam: float) -> dict:
    """A-SPG1: Kerala's medals ~ Poisson(lam), split gold/silver/bronze in India's Manila shares."""
    n = int(rng.poisson(lam))
    tot = sum(INDIA_MANILA.values())
    kinds = rng.choice(list(INDIA_MANILA), size=n, p=[v / tot for v in INDIA_MANILA.values()])
    return {k: int((kinds == k).sum()) for k in INDIA_MANILA}


def play(rng, a: str, b: str, knockout: bool = False) -> tuple[int, int]:
    ga, gb = kits.match(rng, ELO[a], ELO[b], home_adv=0)
    while knockout and ga == gb:                 # extra time and a replay folded into one redraw (A-SPG5)
        ga, gb = kits.match(rng, ELO[a], ELO[b], home_adv=0)
    return ga, gb


def football(rng) -> dict:
    """A-SPG5: Kerala drawn into a three-team group with two of Japan, Indonesia and Burma; the group winner reaches the
    semifinal against the Republic of China, then the final or the bronze match against Burma or Indonesia."""
    opp = list(rng.choice(["Japan", "Indonesia", "Burma"], size=2, replace=False))
    teams = ["Kerala"] + opp
    pts = {t: 0 for t in teams}; gd = {t: 0 for t in teams}; games = []
    for i in range(3):
        for j in range(i + 1, 3):
            a, b = teams[i], teams[j]
            ga, gb = play(rng, a, b)
            games.append(f"{a} {ga}-{gb} {b}")
            gd[a] += ga - gb; gd[b] += gb - ga
            pts[a] += 2 if ga > gb else 1 if ga == gb else 0
            pts[b] += 2 if gb > ga else 1 if ga == gb else 0
    order = sorted(teams, key=lambda t: (pts[t], gd[t], rng.random()), reverse=True)
    out = {"group": teams, "games": games, "points": pts, "goal_difference": gd, "group_winner": order[0], "kerala_place": order.index("Kerala") + 1}
    if order[0] == "Kerala":
        ga, gb = play(rng, "Kerala", "Republic of China", True)
        out["semifinal"] = f"Kerala {ga}-{gb} Republic of China"
        other = "Burma" if "Burma" not in opp else "Indonesia"
        ga2, gb2 = play(rng, "Kerala", other, True)
        out["final" if ga > gb else "bronze_match"] = f"Kerala {ga2}-{gb2} {other}"
    return out


def main() -> dict:
    rng = np.random.default_rng(SEED)
    share = kerala_pop_m() / INDIA_POP_1951_M
    lam = sum(INDIA_MANILA.values()) * SHARE_ATH_SWIM * share * DEV_FACTOR
    manila = {"lambda": round(lam, 3), "kerala_share_of_india_pop": round(share, 4), "athletics_swimming": medals(rng, lam), "football": football(rng)}
    entrants = 4                                  # A-SPG6: a small team, the size of India's
    vm = rng.random(entrants) < VANCOUVER_P_MEDAL
    vancouver = {"entrants": entrants, "sports": ["athletics", "boxing", "weightlifting"], "p_medal_each": VANCOUVER_P_MEDAL,
                 "medals": int(vm.sum())}
    n = sum(manila["athletics_swimming"].values())    # drawn last, so the draws above are unchanged
    manila["medal_sports"] = [str(x) for x in rng.choice(["athletics", "swimming"], size=n, p=[0.75, 0.25])]   # A-SPG2b (weak)
    res = {"run": RUN, "seed": SEED, "manila": manila, "vancouver": vancouver}
    out = paths.RUNS / RUN
    out.mkdir(parents=True, exist_ok=True)
    (out / "result.json").write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
