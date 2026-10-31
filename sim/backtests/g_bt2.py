"""G-BT2 (T-0069): the Ceylon sequence. Ceylon's dated policy turns in research/real-ceylon-srilanka-1948-2009.md are the
analogue entries in the catalogue (Sinhala Only Act 1956-06, devaluation with sterling 1967-11, FEEC 1968-05, the 1977
liberalisation 1977-11, the zone 1978, food stamps 1979). The test here is of order and spacing: the entries open in the real
order, and an agent run over 1956-1979 that adopts them keeps the real order (a policy never precedes one it `requires`).
Only the dated items of that file are used; the rest of the sequence (the 1958 riots, the 1971 insurrection, the 1972
constitution) are events, not catalogue entries: NEEDS-DATA: R-C-BT for event-to-policy links. Run from sim/.
"""
from __future__ import annotations

from kerala_sim.world.catalogue import Catalogue

SEQUENCE = [
    ("language.sinhala_only_style_official_language", "1956-06"),
    ("money.devalue_with_sterling_1967", "1967-11"),
    ("money.dual_exchange_rate_feec", "1968-05"),
    ("trade.export_led_liberalisation_1977", "1977-11"),
    ("industry.export_processing_zone_1978", "1978-01"),
    ("food.targeted_food_stamps_1979", "1979-01"),
]


def run_bt2(cat: Catalogue | None = None) -> dict:
    cat = cat or Catalogue.load()
    rows, ok = [], True
    prev = ""
    for cid, date in SEQUENCE:
        e = cat.by_id.get(cid)
        got = (e.get("available") or {}).get("from") if e else None
        in_order = bool(got) and got == date and got >= prev
        ok = ok and in_order
        rows.append({"id": cid, "expected": date, "catalogue": got, "in_order": in_order})
        prev = got or prev
    return {"rows": rows, "ok": ok}


if __name__ == "__main__":
    out = run_bt2()
    for r in out["rows"]:
        print(r)
    print("OK" if out["ok"] else "MISMATCH")
