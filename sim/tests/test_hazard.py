from __future__ import annotations

import json
from pathlib import Path
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.monthly import economy_m as eco
from kerala_sim.monthly import kits
from kerala_sim.world import runner, labels
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.kits.hazard import (
    Catalogue,
    HazardSpec,
    load_catalogue,
    facts_at,
    eval_rule,
    multipliers,
    draw_month,
)
from kerala_sim.world.kits import hazard_outcomes
from kerala_sim.world.engines.hazards import Hazards


@pytest.fixture(scope="module", autouse=True)
def restore_wpi_anchors():
    saved = dict(eco.WPI_ANCHORS)
    yield
    eco.WPI_ANCHORS.clear()
    eco.WPI_ANCHORS.update(saved)


def _runs() -> dict:
    recs = {}
    for r_name in ["month-1947-1948-s1948", "month-1949-s1949"]:
        p = paths.SIM / "runs" / r_name / "months.json"
        recs.update(json.loads(p.read_text(encoding="utf-8")))
    return recs


def _haz(rec: dict) -> list[dict]:
    return [d for d in rec.get("draws", []) if d.get("kind") == "hazard"]


def _ctx_1949(recs: dict, label: str, cat: Catalogue) -> dict:
    y, m = int(label.split("-")[0]), int(label.split("-")[1])
    prev_label = f"{y - 1}-{m:02d}"
    cpi = recs[label]["money"]["cpi_kerala"]
    cpi_prev = recs[prev_label]["money"]["cpi_kerala"]
    infl_yoy = cpi / cpi_prev - 1
    rec = recs[label]
    return {
        **facts_at(cat.facts, label),
        "infl_yoy": infl_yoy,
        "food_short": rec["food"]["shortfall"],
        "flood": rec["climate"]["flood"],
        "strike_now": False,
    }


def test_catalogue_loads():
    cat = load_catalogue()
    expected_keys = [
        "strike", "general_strike", "firing", "land_clash", "jenmi",
        "communal_minor", "communal_deadly", "tamil", "kannada",
        "epidemic", "landslide", "cyclone", "bank", "crown",
    ]
    assert list(cat.hazards.keys()) == expected_keys
    expected_bases = [
        1.2, 0.05, 0.15, 0.3, 0.2, 0.6, 0.06, 0.4, 0.15, 0.5, 0.4, 0.05, 0.1, 0.02
    ]
    actual_bases = [cat.hazards[k].base for k in expected_keys]
    assert actual_bases == expected_bases


def test_bases_match_canon_draws():
    cat = load_catalogue()
    recs = _runs()
    for lbl, rec in recs.items():
        for d in _haz(rec):
            key = d["hazard"]
            assert d["base"] == cat.hazards[key].base


def test_monthly_p_is_kits():
    cat = load_catalogue()
    mults_cases = [
        {"a": 1.0},
        {"a": 1.5, "b": 0.8},
        {},
    ]
    for spec in cat.hazards.values():
        h_kit = kits.Hazard(spec.key, spec.title, spec.base, spec.section, spec.note)
        for mm in mults_cases:
            assert spec.hazard().monthly_p(mm) == h_kit.monthly_p(mm)


def test_eval_rule_forms():
    # number
    assert eval_rule(1.5, {}, 1949, 1) == 1.5
    # flag
    assert eval_rule({"flag": "f", "then": 0.9, "else": 1.8}, {"f": True}, 1949, 1) == 0.9
    assert eval_rule({"flag": "f", "then": 0.9, "else": 1.8}, {"f": False}, 1949, 1) == 1.8
    # months
    assert eval_rule({"months": [6, 7, 8], "then": 1.5, "else": 1.0}, {}, 1949, 7) == 1.5
    assert eval_rule({"months": [6, 7, 8], "then": 1.5, "else": 1.0}, {}, 1949, 5) == 1.0
    # since
    assert eval_rule({"since": "1949-04", "then": 0.7, "else": 1.0}, {}, 1949, 4) == 0.7
    assert eval_rule({"since": "1949-04", "then": 0.7, "else": 1.0}, {}, 1949, 3) == 1.0
    # window
    assert eval_rule({"window": ["1949-10", "1949-12"], "then": 1.5, "else": 1.0}, {}, 1949, 11) == 1.5
    assert eval_rule({"window": ["1949-10", "1949-12"], "then": 1.5, "else": 1.0}, {}, 1949, 9) == 1.0
    # squeeze
    assert eval_rule({"squeeze": "infl", "k": 4, "x0": 0.08}, {"infl": 0.10}, 1949, 1) == pytest.approx(1.08)
    assert eval_rule({"squeeze": "infl", "k": 4, "x0": 0.08}, {"infl": 0.05}, 1949, 1) == pytest.approx(1.0)
    # linear
    assert eval_rule({"linear": "fs", "a": 1, "b": 2}, {"fs": 0.25}, 1949, 1) == pytest.approx(1.5)
    # var
    assert eval_rule({"var": "lm"}, {"lm": 0.8}, 1949, 1) == 0.8
    # nested else
    nested = {"flag": "f", "then": 6.0, "else": {"months": [6, 7, 8], "then": 0.5, "else": 0.0}}
    assert eval_rule(nested, {"f": False}, 1949, 7) == 0.5
    assert eval_rule(nested, {"f": False}, 1949, 2) == 0.0
    # ValueError for {"bogus": 1}
    with pytest.raises(ValueError):
        eval_rule({"bogus": 1}, {}, 1949, 1)


def test_facts_at():
    cat = load_catalogue()
    f_4901 = facts_at(cat.facts, "1949-01")
    assert f_4901["rss_ban"] is True
    f_4902 = facts_at(cat.facts, "1949-02")
    assert f_4902["rss_ban"] is False
    f_4903 = facts_at(cat.facts, "1949-03")
    assert f_4903["cpk_parl"] is False
    f_4904 = facts_at(cat.facts, "1949-04")
    assert f_4904["cpk_parl"] is True
    f_5006 = facts_at(cat.facts, "1950-06")
    assert f_5006["cpk_parl"] is True
    assert f_4901["league_mult"] == 0.8


def test_regime_guard():
    cat = load_catalogue()
    spec = cat.hazards["strike"]
    with pytest.raises(ValueError):
        multipliers(spec, {}, 1948, 12, cat.valid_from)


def test_1949_mults_parity():
    cat = load_catalogue()
    recs = _runs()
    for m in range(1, 13):
        lbl = f"1949-{m:02d}"
        ctx = _ctx_1949(recs, lbl, cat)
        haz_draws = {d["hazard"]: d for d in _haz(recs[lbl])}
        for k, spec in cat.hazards.items():
            if k == "firing":
                ctx["strike_now"] = haz_draws["strike"]["fired"]
            mm = multipliers(spec, ctx, 1949, m, cat.valid_from)
            mm_round = {name: round(v, 3) for name, v in mm.items()}
            assert mm_round == haz_draws[k]["mults"]


def test_1949_p_parity():
    cat = load_catalogue()
    recs = _runs()
    count = 0
    for m in range(1, 13):
        lbl = f"1949-{m:02d}"
        ctx = _ctx_1949(recs, lbl, cat)
        haz_draws = {d["hazard"]: d for d in _haz(recs[lbl])}
        for k, spec in cat.hazards.items():
            if k == "firing":
                ctx["strike_now"] = haz_draws["strike"]["fired"]
            mm = multipliers(spec, ctx, 1949, m, cat.valid_from)
            p = spec.hazard().monthly_p(mm)
            assert abs(p - haz_draws[k]["p"]) <= 1e-12
            count += 1
    assert count == 168


def test_1949_full_replay():
    cat = load_catalogue()
    recs = _runs()
    SEED = 1949
    rng_hz = np.random.default_rng(SEED * 10 + 1)
    rng_out = np.random.default_rng(SEED * 10 + 6)
    MN = hazard_outcomes.MN

    for m in range(1, 13):
        lbl = f"1949-{m:02d}"
        ctx = _ctx_1949(recs, lbl, cat)
        when = f"{MN[m]} 1949"
        out = draw_month(cat, ctx, 1949, m, rng_hz, rng_out, when)
        rec = recs[lbl]
        logged_haz = _haz(rec)
        assert len(out["draws"]) == len(logged_haz)
        for d_out, d_log in zip(out["draws"], logged_haz):
            for k in d_log:
                if k == "p":
                    assert abs(d_out[k] - d_log[k]) <= 1e-12
                else:
                    assert d_out[k] == d_log[k]
        assert out["outcomes"] == rec.get("outcomes", {})


def test_1947_1948_uniform_replay():
    cat = load_catalogue()
    recs = _runs()
    SEED = 1948
    rng_hz = np.random.default_rng(SEED * 10 + 1)
    rng_out = np.random.default_rng(SEED * 10 + 6)
    MN = hazard_outcomes.MN

    labels_list = [f"1947-{m:02d}" for m in range(8, 13)] + [f"1948-{m:02d}" for m in range(1, 13)]
    for lbl in labels_list:
        y, m = int(lbl.split("-")[0]), int(lbl.split("-")[1])
        when = f"{MN[m]} {y}"
        rec = recs[lbl]
        logged_haz = {d["hazard"]: d for d in _haz(rec)}
        mults_fn = lambda k, lh=logged_haz: lh[k]["mults"]
        out = draw_month(cat, {}, y, m, rng_hz, rng_out, when, mults_fn=mults_fn)
        for d_out in out["draws"]:
            k = d_out["hazard"]
            d_log = logged_haz[k]
            assert d_out["draw"] == d_log["draw"]
            assert d_out["fired"] == d_log["fired"]
        assert out["outcomes"] == rec.get("outcomes", {})


def test_engine_import_emits_nothing():
    canon = CanonSource()
    w = runner.make_world(
        seed=1949,
        only=["canon", "climate", "population", "agriculture", "money", "hazards"],
    )
    runner.run(w, "1949-01", "1949-03", canon_source=canon, calendar_fn=None)
    for lbl in labels("1949-01", "1949-03"):
        c_month = canon.month(lbl)
        hist = w.history[lbl]
        assert hist["events"] == c_month.record["events"]
        assert hist["draws"] == c_month.record["draws"]
        assert hist["indicators"] == c_month.record["indicators"]


def test_engine_native_1950():
    canon = CanonSource()
    w = runner.make_world(
        seed=1950,
        only=["canon", "climate", "population", "agriculture", "money", "hazards"],
    )
    runner.run(w, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
    months_1950 = labels("1950-01", "1950-12")
    for lbl in months_1950:
        haz_draws = [d for d in w.history[lbl]["draws"] if d.get("kind") == "hazard"]
        assert len(haz_draws) == 14

    haz_events = [e for lbl in months_1950 for e in w.history[lbl]["events"] if e.get("engine") == "hazards"]
    if not haz_events:
        for s in range(1951, 1956):
            ws = runner.make_world(
                seed=s,
                only=["canon", "climate", "population", "agriculture", "money", "hazards"],
            )
            runner.run(ws, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
            evs = [e for lbl in months_1950 for e in ws.history[lbl]["events"] if e.get("engine") == "hazards"]
            if evs:
                haz_events = evs
                break
    assert len(haz_events) >= 1


def test_engine_deterministic():
    canon = CanonSource()
    w1 = runner.make_world(
        seed=1950,
        only=["canon", "climate", "population", "agriculture", "money", "hazards"],
    )
    runner.run(w1, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
    w2 = runner.make_world(
        seed=1950,
        only=["canon", "climate", "population", "agriculture", "money", "hazards"],
    )
    runner.run(w2, "1947-08", "1950-12", canon_source=canon, calendar_fn=None)
    for lbl in labels("1950-01", "1950-12"):
        draws1 = [d for d in w1.history[lbl]["draws"] if d.get("kind") == "hazard"]
        draws2 = [d for d in w2.history[lbl]["draws"] if d.get("kind") == "hazard"]
        assert draws1 == draws2


def test_engine_save_load(tmp_path):
    eng = Hazards()
    eng.cpi_hist = [100.0, 101.5, 102.3]
    eng.save(tmp_path)
    assert (tmp_path / "hazards.json").is_file()

    eng2 = Hazards()
    eng2.load(tmp_path)
    assert eng2.cpi_hist == [100.0, 101.5, 102.3]
    assert eng2.cat is not None
