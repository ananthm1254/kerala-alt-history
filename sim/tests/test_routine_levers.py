"""B4 (A-LG-B10): routine bills under the act-effects contract. Each routine title names the levers its Act could move (or none, and stays
paper); the order paper labels routine bills paper with those levers, and the route to effects is a pinned_bill with `existing` + `effects`."""
from __future__ import annotations

from types import SimpleNamespace

from kerala_sim.legislature import bills as B
from kerala_sim.world.params_tree import ParamTree


def test_every_mapped_lever_exists_in_the_param_tree():
    tree = ParamTree.load()
    names = set(tree.params)
    for stem, levers in B.ROUTINE_LEVERS.items():
        assert any(t[0].startswith(stem) for t in B.ROUTINE), f"{stem}: no routine title"
        for lv in levers:
            ok = any(n.startswith(lv) for n in names) if lv.endswith(".") else lv in names
            assert ok, f"{stem}: lever {lv} is not in the param tree"


def test_routine_levers_by_title():
    assert B.routine_levers("Kerala General Sales Tax (Second Amendment) Bill, 1960") == ["tax.sales."]
    assert B.routine_levers("Kerala Court Fees (Amendment) Bill, 1960") == []
    assert B.routine_levers("Kerala Essential Commodities (Control) (No. 2) Bill, 1960") == ["food.ration.", "food.imports."]


def test_order_paper_labels_routine_bills_paper():
    from kerala_sim.legislature import floor as F
    from kerala_sim.legislature import votes as V
    rb = SimpleNamespace(key="kerala_stamp_amendment_bill_1960", title="Kerala Stamp (Amendment) Bill, 1960", status="open", kind="government",
                         stage="introduced", notes="", sponsor="", portfolio="", priority=3, controversy=0.05, hours_left=1.0, canon_session="",
                         routine=True, earliest="")
    tb = SimpleNamespace(**{**vars(rb), "key": "gst", "title": "Kerala General Sales Tax (Amendment) Bill, 1960"})
    leg = SimpleNamespace(order=[rb.key, tb.key], bills={rb.key: rb, tb.key: tb}, house=None, sq=None, P={}, _pinned=lambda b: False)
    orig = V.expected_support
    V.expected_support = lambda *a, **k: 0.6
    try:
        rows = {r["bill"]: r for r in F.order_paper(leg, "1960-spring")}
    finally:
        V.expected_support = orig
    assert rows[rb.key]["paper"] and rows[rb.key]["levers"] == []
    assert rows["gst"]["paper"] and rows["gst"]["levers"] == ["tax.sales."]
