"""Economic engine tests (E0 framework). Run from sim/:  ../.venv/Scripts/python -m pytest tests/test_econ.py -q"""
import numpy as np
import pandas as pd
import pytest

from kerala_sim.econ import accounts
from kerala_sim.econ.__main__ import main
from kerala_sim.econ.state import FIELDS, Dims, EconState


# ------------------------------------------------------------------------------------------------ E0-1 state
def test_zero_state_shapes_and_roundtrip(tmp_path):
    s = EconState.zeros(1948, Dims(D=3), note="x")
    assert all(s[k].shape == Dims(D=3).shape(FIELDS[k][0]) and s[k].dtype == np.float64 for k in FIELDS)
    s["gva"] = np.random.default_rng(1).random(s["gva"].shape)
    p = s.save(tmp_path / "st")
    assert p.suffix == ".npz" and (tmp_path / "st.json").exists()
    t = EconState.load(tmp_path / "st")
    assert t.year == 1948 and t.dims == s.dims and t.meta == {"note": "x"}
    assert np.array_equal(t["gva"], s["gva"])


def test_setitem_checks_shape_and_name():
    s = EconState.zeros()
    with pytest.raises(ValueError):
        s["gva"] = np.zeros((1, 2, 3))
    with pytest.raises(KeyError):
        s["nonsense"] = 1.0


def test_zero_state_passes_invariants():
    accounts.check_all(EconState.zeros(), EconState.zeros())


def _balanced():
    s = EconState.zeros()
    sam = np.zeros((1, 6, 6))
    sam[0, 0, 1], sam[0, 1, 4], sam[0, 4, 0] = 10.0, 10.0, 10.0     # a closed circuit
    s["sam"] = sam
    return s


def test_sam_imbalance_raises():
    s = _balanced()
    accounts.check_sam(s)
    s["sam"][0, 2, 3] += 1.0
    with pytest.raises(accounts.InvariantError):
        accounts.check_sam(s)


def test_stock_flow_identity():
    prev, new = EconState.zeros(1947), EconState.zeros(1948)
    new["saving"][0, :2] = [5.0, 2.0]
    new["investment"][0, :2] = [1.0, 6.0]
    new["saving"][0, 5], new["investment"][0, 5] = 0.0, 0.0
    new["investment"][0, 5] = 0.0
    new["saving"][0, 5] = 0.0
    new["nfa"][0] = new["saving"][0] - new["investment"][0]
    new["nfa"][0, 5] -= new["nfa"][0].sum()           # the rest of the world takes the balance
    new["saving"][0, 5] = new["nfa"][0, 5]
    accounts.check_stocks(prev, new)
    new["nfa"][0, 0] += 0.5
    with pytest.raises(accounts.InvariantError):
        accounts.check_stocks(prev, new)


def test_regions_sum_to_national():
    s = EconState.zeros()
    s["gva"] = np.random.default_rng(2).random(s["gva"].shape) * 100
    s["gva_nat"] = s["gva"].sum(axis=1)
    accounts.check_regions(s)
    s["gva_nat"][0, 0] += 1.0
    with pytest.raises(accounts.InvariantError):
        accounts.check_regions(s)


def test_cli_stub(capsys):
    assert main(["run", "--zero"]) == 0
    assert main(["budget", "--year", "1949"]) == 2
    assert "not built yet" in capsys.readouterr().out
