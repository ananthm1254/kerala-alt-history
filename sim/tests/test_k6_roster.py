import json

import pandas as pd

from kerala_sim import paths
from kerala_sim.politics import candidates as C

W = paths.RUNS / "world-1951-03_1951-12-month-1951-am1-s1951/world_approved"


def test_real_people_in_approved_world():
    state = pd.read_csv(paths.ROOT / "state/politicians.csv", dtype=str).fillna("")
    reg = pd.read_csv(W / "politics/politicians.csv", dtype=str).fillna("")
    real = state[state.real == "True"].set_index("pid")
    got = reg.set_index("pid").loc[real.index]
    assert list(got.name) == list(real.name)
    assert reg.pid.is_unique
    assert reg.set_index("pid").loc["P00018", "name"] == "A. K. Gopalan"


def test_kasaragod_member_has_own_pid():
    d = json.loads((W / "politics/state.json").read_text(encoding="utf-8"))
    pid = d["members"]["Kasaragod"]["pid"]
    assert pid != "P00321"
    reg = pd.read_csv(W / "politics/politicians.csv", dtype=str).fillna("").set_index("pid")
    assert reg.loc[pid, "name"] == "P. Ali Haji"
    assert len(d["members"]) == 160


def test_next_pid_skips_gaps():
    reg = pd.DataFrame({"pid": ["P00001", "P00005"]})
    assert C.next_pid(reg) == "P00006"
