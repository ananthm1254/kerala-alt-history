"""Tests for T-0081 Item 3: Regional language movements (D2, D3) and TTNC party."""
import math
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import election, regional
from kerala_sim.politics.world import PoliticalWorld
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.runner import step_month


def test_regional_movements_off_before_1953():
    """Movements and TTNC party are absent before 1953-01."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    src = CanonSource()
    for lbl in labels("1952-01", "1952-06"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)

    pw = w.by_key["politics"].pw
    mov_keys = [m.key for m in pw.movements]
    assert "tamil_taluk" not in mov_keys
    assert "canara" not in mov_keys
    party_keys = [p.key for p in pw.parties]
    assert "ttnc" not in party_keys


def test_regional_movements_seeded_1953_01():
    """Both movements and TTNC exist from 1953-01 with correct attributes."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    step_month(w, Tick(1953, 1), canon_source=src)

    pw = w.by_key["politics"].pw
    mov_map = {m.key: m for m in pw.movements}
    assert "tamil_taluk" in mov_map
    assert "canara" in mov_map

    m_tamil = mov_map["tamil_taluk"]
    assert m_tamil.demand == "language_rights"
    assert m_tamil.radicalism > 0.1
    assert m_tamil.endorse.get("ttnc") == 1.0

    m_canara = mov_map["canara"]
    assert m_canara.demand == "language_rights"
    assert m_canara.radicalism > 0.1

    party_keys = [p.key for p in pw.parties]
    assert "ttnc" in party_keys
    p_ttnc = pw.party("ttnc")
    assert p_ttnc.short == "TTNC"
    assert p_ttnc.contested_seats is not None
    assert len(p_ttnc.contested_seats) == 11


def test_ttnc_contests_only_target_seats():
    """TTNC stands in strictly the 11 target taluk seats."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    step_month(w, Tick(1953, 1), canon_source=src)

    pw = w.by_key["politics"].pw
    stand = election.contest(pw)
    j = [p.key for p in pw.parties].index("ttnc")
    standing_seats = set(pw.E.seats["name"][stand[:, j]])

    cfg = regional.cfg()
    expected_seats = set(cfg["movements"]["tamil_taluk"]["seats"])
    assert standing_seats == expected_seats, f"Diff: {standing_seats ^ expected_seats}"


def test_news_raises_receptiveness():
    """Andhra state news (1953-10) raises grievance in regional movement areas."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    for lbl in labels("1953-01", "1953-09"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)

    pw = w.by_key["politics"].pw
    t_cfg = regional.cfg()["movements"]["tamil_taluk"]
    tamil_seat_mask = np.isin(pw.E.seats["name"], t_cfg["seats"])
    g_pre = float(pw.griev["language"][tamil_seat_mask].mean())

    # Step October 1953 (Andhra State news fires + outside push starts)
    step_month(w, Tick(1953, 10), canon_source=src)
    g_post = float(pw.griev["language"][tamil_seat_mask].mean())
    assert g_post > g_pre, "Language grievance should increase in target seats after Andhra state news"


def test_demand_step_creates_proposal():
    """When a movement steps up to autonomy or transfer, a proposal is created for the user."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    step_month(w, Tick(1953, 1), canon_source=src)

    pw = w.by_key["politics"].pw
    m_tamil = next(m for m in pw.movements if m.key == "tamil_taluk")
    m_tamil.radicalism = 0.9
    m_tamil.unmet_years = 5.0

    class MockRNG:
        def random(self):
            return 0.0001  # Guaranteed to trigger hazard

    n_props_before = len(pw.proposals)
    regional.step(pw, Tick(1953, 2), MockRNG(), world=w)

    assert m_tamil.demand == "regional_autonomy"
    assert len(pw.proposals) > n_props_before
    new_prop = pw.proposals[-1]
    assert new_prop["kind"] == "regional_demand"
    assert new_prop["shock"]["approved"] is False
    assert "regional autonomy" in new_prop["text"]


def test_single_seed_run_stays_finite():
    """A 1953-1956 single-seed run stays finite without NaN/inf."""
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1953.yaml", 1953), 1953)
    src = CanonSource()
    for lbl in labels("1953-01", "1956-12"):
        y = int(lbl[:4])
        m = int(lbl[5:])
        step_month(w, Tick(y, m), canon_source=src)
        if w.halt:
            if str(w.halt.get("reason", "")).startswith("general election held"):
                w.halt = None
            else:
                pytest.fail(f"Unexpected halt at {lbl}: {w.halt}")

        ind = w.history[lbl]["indicators"]
        assert not math.isnan(ind.get("govt_approval_pct", 0.0))
        assert not math.isnan(ind.get("unrest", 0.0))

    pw = w.by_key["politics"].pw
    for m in pw.movements:
        if m.key in ("tamil_taluk", "canara"):
            sup = m.national(pw.E.W)
            assert not math.isnan(sup)
            assert not math.isnan(m.radicalism)
            assert 0.0 <= sup <= 1.0
            assert 0.0 <= m.radicalism <= 1.0
