"""A-J2k (1960 run review R3): an exposure's scandal term spares the funded party's own identifiers."""
import numpy as np

from kerala_sim.politics import covert


class _PW:
    def __init__(self, core):
        self.covert = {"alpha": {"communist_party": 0.05}, "scandal": {"communist_party": -0.08}, "core_pid": core}
        self.PID = {"communist_party": np.array([0.0, 0.2, 0.4, 0.6])}


def test_uniform_when_off():
    assert covert.alpha(_PW(0.0), "communist_party") == 0.05 - 0.08


def test_core_identifiers_spared_others_hit():
    a = covert.alpha(_PW(0.4), "communist_party")
    assert np.allclose(a, [0.05 - 0.08, 0.05 - 0.04, 0.05, 0.05])


def test_no_scandal_no_weighting():
    pw = _PW(0.4)
    pw.covert["scandal"] = {}
    assert covert.alpha(pw, "communist_party") == 0.05


def test_lever_dated_from_january_1961():
    from kerala_sim.world.params_tree import ParamTree
    from kerala_sim import paths
    t = ParamTree.load(paths.SIM / "policy" / "params") if hasattr(ParamTree, "load") else None
    if t is None:
        return
    assert float(t.value("politics.covert.scandal_core_pid", "1960-12")) == 0.0
    assert float(t.value("politics.covert.scandal_core_pid", "1961-01")) == 0.4


def test_endorse_leanings_lever_dated_from_january_1961():
    """A-PC-E1: the leanings switch is off through 1960 (approved years replay exactly) and on from 1961-01."""
    from kerala_sim.world.params_tree import ParamTree
    t = ParamTree.load()
    assert float(t.value("politics.campaign.endorse_leanings", "1960-12")) == 0.0
    assert float(t.value("politics.campaign.endorse_leanings", "1961-01")) == 1.0
