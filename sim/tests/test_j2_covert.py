"""T-0079 item 2 (J2): covert powers."""
import numpy as np
import pytest

from kerala_sim import paths
from kerala_sim.politics import covert
from kerala_sim.world import steer as ST
from kerala_sim.world.canon import CanonSource
from kerala_sim.world.catalogue import Catalogue
from kerala_sim.world.contract import Tick, labels
from kerala_sim.world.runner import step_month


class _PW:
    """The few fields covert.step_month touches."""
    def __init__(self):
        self.movements = []
        self.covert = None


def test_budgets_follow_chance_and_temperature():
    pw = _PW()
    covert.init(pw)
    rng = np.random.default_rng(0)
    for m in range(1, 13):
        covert.step_month(pw, f"1952-{m:02d}", 1952, m, rng, chance=0.0 if m > 1 else 0.0)
    low = pw.covert["us"]["budget"]
    pw2 = _PW()
    covert.init(pw2)
    rng = np.random.default_rng(0)
    for m in range(1, 13):
        covert.step_month(pw2, f"1952-{m:02d}", 1952, m, rng, chance=0.8 if m == 1 else None)
    assert pw2.covert["us"]["budget"] > low + 2.0                      # a likelier CPK majority raises the US budget
    assert pw.covert["us"]["budget"] < 12                              # "both actors start low in 1952"
    assert all(e["visible"] is False for e in pw.covert["log"] if not pw.covert["exposures"])


def test_exposure_makes_log_visible_and_hurts_funded():
    pw = _PW()
    covert.init(pw)
    cfg = covert.cfg()
    rng = np.random.default_rng(3)
    ex = []
    for i in range(600):
        m = i % 12 + 1
        ex += covert.step_month(pw, f"{1952 + i // 12}-{m:02d}", 1952 + i // 12, m, rng, chance=0.9 if m == 1 else None)
        if ex:
            break
    assert ex, "with a high chance the hazard fires within 50 years of draws"
    e = ex[0]
    assert e["sponsor"] in ("usa", "ussr")
    assert all(x["visible"] for x in pw.covert["log"] if x["actor"] == e["actor"])
    assert all(pw.covert["scandal"][p] < 0 for p in e["funded"])
    assert pw.covert[e["actor"]]["retreat"] == cfg["exposure"]["retreat_months"]


def test_laws_cut_effects():
    base, laws = _PW(), _PW()
    for pw in (base, laws):
        covert.init(pw)
    for i, pw in enumerate((base, laws)):
        rng = np.random.default_rng(5)
        for m in range(1, 13):
            covert.step_month(pw, f"1952-{m:02d}", 1952, m, rng, chance=0.9 if m == 1 else None,
                              laws={"disclosure": 1, "foreign_contributions": 1} if i else None)
    assert laws.covert["alpha"]["kerala_state_congress"] < base.covert["alpha"]["kerala_state_congress"]
    assert abs(laws.covert["press_tone"]) <= abs(base.covert["press_tone"]) + 1e-12


def test_catalogue_entries_and_world_run():
    cat = Catalogue.load()
    for i in ("constitution.party_funding_disclosure_law", "foreign.foreign_contributions_law", "defence.police_counter_intelligence_branch"):
        assert i in cat.by_id
    w = ST.load_world(ST.load_file(paths.SIM / "steer" / "1952.yaml", 1952), 1952)
    assert w.by_key["politics"].pw.covert is None                       # off before 1952-01
    src = CanonSource()
    for lbl in labels("1952-01", "1952-04"):
        step_month(w, Tick(int(lbl[:4]), int(lbl[5:])), canon_source=src)
    cv = w.by_key["politics"].pw.covert
    assert cv and 0 < cv["us"]["budget"] < 40 and 0.0 <= cv["chance"] <= 1.0
    assert cv["log"] and cv["log"][0]["visible"] is False
