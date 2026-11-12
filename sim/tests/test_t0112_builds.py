"""T-0112: the 1956 builds (G6 Acts counter, G5 annual poverty, C3 Suez, C1 export credit)."""
import pytest


def test_g6_gate_c_counts_the_acts_the_house_passed():
    from kerala_sim.world import gate_c
    r = gate_c.run_seed((1, "1952-08", {}))
    y = r["per_year"]["1952"]
    assert y["acts_passed"] > 5 and y["acts_passed"] > y["gov_votes_passed"]          # was 0: only the government agent's own votes were counted
