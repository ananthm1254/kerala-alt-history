"""G-BT2 (D5 section 10, T-0068b item 3): the sovereign comparator, Ceylon 1948-77.

Same harness as G-BT1 on the Ceylon rows of `gbt_fixtures.yaml` that are [S] at source or agreed by two repo sources (the repo's Ceylon file and
R-C-X Part 7b), the analogue entries plus the decoys, and Ceylon's governments (UNP -> congress family; MEP, SLFP and the United Front ->
socialist family; the election months are general knowledge, NEEDS-CHECK). A second check keeps the old order test: the analogue entries
carry the real dates of the rows, in the real order. Run from sim/: `python -m backtests.g_bt2 [n_seeds]`.
"""
from __future__ import annotations

import sys

from backtests.gbt_real import Harness, fixture
from kerala_sim.world.catalogue import Catalogue

ORIGINS = ("analogue",)


def order_check(cat: Catalogue | None = None) -> dict:
    cat = cat or Catalogue.load()
    prev, ok, rows = "", True, []
    for r in fixture("ceylon")["rows"]:
        e = cat.by_id.get(r["id"])
        got = (e.get("available") or {}).get("from") if e else None
        in_order = bool(got) and got == r["date"] and got >= prev
        ok = ok and in_order
        rows.append({"id": r["id"], "expected": r["date"], "catalogue": got, "in_order": in_order})
        prev = got or prev
    return {"rows": rows, "ok": ok}


def run_bt2(n_seeds: int = 30, cfg: dict | None = None, harness: Harness | None = None) -> dict:
    h = harness or Harness("ceylon", ORIGINS, cfg=cfg)
    out = h.score(n_seeds, "agent", cfg)
    base = h.score(n_seeds, "random", cfg)
    return {"agent": out, "random": base, "bar": 0.50, "pass": out["score"] >= 0.50, "n_rows": len(h.rows), "order": order_check()}


if __name__ == "__main__":
    r = run_bt2(int(sys.argv[1]) if len(sys.argv) > 1 else 30)
    a, b = r["agent"], r["random"]
    print(f"G-BT2: agent {a['score']:.3f} (sd {a['sd']:.3f}) against random {b['score']:.3f}; {r['n_rows']} Ceylon rows; order check {'OK' if r['order']['ok'] else 'MISMATCH'}")
    for k, v in a["rows"].items():
        print(f"  {v:.2f}  (random {b['rows'][k]:.2f})  {k}")
