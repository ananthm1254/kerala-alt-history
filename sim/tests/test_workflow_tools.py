"""The year-cycle workflow tools: lever audit, run-review prep, Gemini packs."""
import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import audit_year_levers as audit  # noqa: E402
import gemini_pack  # noqa: E402
import run_review_prep as prep  # noqa: E402

RUN = ROOT / "sim" / "runs" / "v3-1964-01_1964-12-steer-s1964"
need_run = pytest.mark.skipif(not (RUN / "months.json").is_file(), reason="the 1964 run is not on disk")


def test_audit_buckets():
    rows = audit.audit_year_levers(1965, use_pickle=False)
    got = {(r["lever"], r["month"]): r for r in rows}
    assert got[("health.fp_index", "1966-01")]["bucket"] == "kingdom"          # next January is looked ahead to
    assert got[("health.fp_index", "1966-01")]["status"] == "OPEN"
    assert got[("india.demand", "1965-08")]["bucket"] == "exogenous"
    assert got[("rice.crop_real", "1965-07")]["bucket"] == "calibration"
    assert got[("ration.price", "1965-01")]["status"].startswith("set in steer")
    assert got[("health.fp_index", "1966-01")] in audit.unreviewed(rows)
    assert audit.classify("fdi.ftz", "policy") == "kingdom"
    assert all("1965-01" <= r["month"] <= "1966-01" for r in rows)


def test_jumps_flags_only_the_step():
    flat = {f"1964-{i:02d}": 100.0 + i * 0.1 for i in range(1, 13)}
    flat["1964-07"] = 130.0
    found = prep.jumps({"CPI": flat}, 1964)
    assert len(found) == 2 and "1964-07" in found[0] and "1964-08" in found[1]
    assert prep.jumps({"CPI": {k: 100.0 for k in flat}}, 1964) == []


@need_run
def test_review_prep_on_1964():
    text = prep.report(RUN)
    assert len(text.splitlines()) <= 100
    months = json.loads((RUN / "months.json").read_text(encoding="utf-8"))
    par = "\n".join(prep.parity(RUN, months, 1964))
    assert "**imports**" in par and "24,680" in par and "24,022" in par
    assert "**bank loans (Dec)**" in par and "11,972" in par and "13,343" in par


@need_run
def test_pack_single_source_and_planned_stop():
    rows = gemini_pack.with_rs(gemini_pack.read_csv(RUN / "indicators.csv"), [RUN])
    table = gemini_pack.years_table(rows, [1964])
    detail = gemini_pack.year_detail(RUN, None, "1964")
    for label, value in (("Imports (Rs lakh)", "24,022"), ("Bank loans to firms, gross", "13,343")):
        assert any(label in l and value in l for l in table.splitlines()), label
    assert "| Imports (sum) | 24,022 |" in detail and "| Bank loans to firms, gross | 13,343 |" in detail
    assert "11,972" not in table
    pack = gemini_pack.pack_halt(1964, "1964-11", RUN)                          # a planned stop: no card file
    first = pack.split("## 1. The halt")[1].split("## 2.")[0]
    assert "planned stop" in first and "strain risk" in first and "Open bills" in first and "no card file" not in pack
    assert "steer-delta" in pack
    assert "Do not write 1965's opening storyline" in gemini_pack.CLOSE_FORMAT.format(year=1964, next=1965)
