"""G-BT1 (T-0069, D5 section 10): does the government agent pick the real acts, and not the decoys?

Fixture: the catalogue's transplants and mirrors dated in repo research (only acts dated there are allowed; the full list of
what is missing is NEEDS-DATA: R-C-BT). For each real entry, at its real month the harness lets the agent choose among everything
available (decoys included, `include_decoys=True`) over many seeds, with an empty context (so the scores are the weak priors),
and reports the real entry's choice rate, its mean rank, and the decoys' choice rate. It is a report, not a bar: with the
catalogue's effects unfilled (A-CT4/A-CT5) the answer mostly measures base_appeal. Run: `python -m backtests.g_bt1` from sim/.
"""
from __future__ import annotations

import numpy as np

from kerala_sim.world.catalogue import Catalogue
from kerala_sim.world.kits import agent as ag

REAL_ORIGINS = ("transplant", "mirror")


def fixture(cat: Catalogue) -> list[dict]:
    return [e for e in cat.entries if e.get("origin") in REAL_ORIGINS and not e.get("decoy") and (e.get("available") or {}).get("from")]


def run_bt1(cat: Catalogue | None = None, n_seeds: int = 200, family: str = "congress", ctx: dict | None = None) -> dict:
    cat = cat or Catalogue.load()
    cfg, pol = ag.load_config(), ag.load_politics_policies()
    w = ag.weights_for(family, cfg)
    rows = []
    for real in fixture(cat):
        label = real["available"]["from"]
        inforce = cat.in_force(label) | {e["id"] for e in cat.entries if e.get("origin") in REAL_ORIGINS and (e.get("available") or {}).get("from", "9999") < label}
        ids = [i for i in cat.available(label, inforce, include_decoys=True) if cat.get(i).get("origin") != "family"]
        if real["id"] not in ids:
            continue
        scored = [(i, ag.utility(cat.get(i), ctx or {}, w, cfg, pol)[0]) for i in ids]
        rank = 1 + sum(1 for i, s in scored if s > dict(scored)[real["id"]])
        hit, dec = 0, 0
        decoys = {i for i in ids if cat.get(i).get("decoy")}
        for s in range(n_seeds):
            picks = ag.choose(scored, int(cfg["capacity"]["bills_per_session"]), float(cfg["choice"]["temperature"]), int(cfg["choice"]["top_n"]), np.random.default_rng(s))
            hit += any(p["id"] == real["id"] for p in picks)
            dec += any(p["id"] in decoys for p in picks)
        rows.append({"id": real["id"], "label": label, "available": len(ids), "rank": rank, "real_rate": hit / n_seeds, "decoy_rate": dec / n_seeds})
    return {"rows": rows, "mean_real_rate": float(np.mean([r["real_rate"] for r in rows])) if rows else 0.0,
            "mean_decoy_rate": float(np.mean([r["decoy_rate"] for r in rows])) if rows else 0.0}


if __name__ == "__main__":
    out = run_bt1()
    for r in out["rows"]:
        print(f"{r['label']} {r['id']:55s} rank {r['rank']:2d}/{r['available']:2d} real {r['real_rate']:.2f} any-decoy {r['decoy_rate']:.2f}")
    print(f"mean real {out['mean_real_rate']:.2f}, mean any-decoy {out['mean_decoy_rate']:.2f}")
