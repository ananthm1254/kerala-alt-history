"""A-PO-G3: vetoed pairs never govern together; the largest party with willing partners forms."""
from types import SimpleNamespace as NS

from kerala_sim.politics import government

P = [NS(key="cpk", pos=[-0.6]), NS(key="ksc", pos=[0.0]), NS(key="lists", pos=[0.3]), NS(key="ttnc", pos=[-0.1]), NS(key="ml", pos=[0.2])]


def test_without_veto_largest_takes_nearest():
    g = government.form({"cpk": 60, "ksc": 55, "lists": 20, "ttnc": 10, "ml": 15}, P)
    assert set(g["parties"]) == {"cpk", "ksc"}


def test_veto_blocks_pair():
    g = government.form({"cpk": 60, "ksc": 55, "lists": 20, "ttnc": 10, "ml": 15}, P, vetoes=[["cpk", "ksc"]])
    assert not {"cpk", "ksc"} <= set(g["parties"])
    assert sum({"cpk": 60, "ksc": 55, "lists": 20, "ttnc": 10, "ml": 15}[k] for k in g["parties"]) >= 81


def test_veto_formateur_falls_to_next_party():
    # the CPK cannot reach a majority without Congress or the lists, so Congress forms with the rest
    g = government.form({"cpk": 70, "ksc": 60, "lists": 20, "ttnc": 5, "ml": 5}, P, vetoes=[["cpk", "ksc"], ["cpk", "lists"]])
    assert "ksc" in g["parties"] and "cpk" not in g["parties"]
