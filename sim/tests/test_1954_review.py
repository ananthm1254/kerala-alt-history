"""Fixes from the 1954 run review: routine-bill numbering (A-LG-B4, A-LG-B4b) and the budget's recapitalisation head (A-GV31, A-GV32)."""
from kerala_sim.legislature import bills as B
from kerala_sim.world.engines import government as G


class _R:
    def __init__(self, k):
        self.k = k

    def integers(self, *a):
        return self.k if len(a) == 1 else 5

    def uniform(self, a, b):
        return 0.1

    def normal(self, a, b):
        return 0.0


def _k(prefix):
    return [i for i, r in enumerate(B.ROUTINE) if r[0].startswith(prefix)][0]


def test_third_amendment_numbered_from_1954_only():
    used = {"Kerala Agricultural Income Tax (Amendment)", "Kerala Agricultural Income Tax (Second Amendment)"}
    r = _R(_k("Kerala Agricultural Income Tax"))
    assert B.routine_bill(1954, r, set(used)).title == "Kerala Agricultural Income Tax (Third Amendment) Bill, 1954"
    assert B.routine_bill(1953, r, set(used)).title == "Kerala Agricultural Income Tax (Second Amendment) Bill, 1953"   # approved years unchanged


def test_carried_bill_counts_in_the_new_year():
    from kerala_sim.legislature.engine import Legislature
    leg = Legislature.__new__(Legislature)
    leg.used_titles = {}
    b = B.Bill(key="x", title="Kerala Municipalities (Amendment) Bill, 1953", kind="government", tags=[], shift={}, routine=True)
    leg.bills = {"x": b}
    assert "Kerala Municipalities (Amendment)" in leg._used_titles(1954)
    leg2 = Legislature.__new__(Legislature)
    leg2.used_titles, leg2.bills = {}, {"x": b}
    assert leg2._used_titles(1953) == set()


def test_recap_head_is_a_named_one_off():
    assert G.RECAP_HEAD == "Development Fund industry recapitalisation (new)"


def test_ordinance_numbers_follow_dates():
    import numpy as np
    from kerala_sim.legislature.engine import Legislature
    leg = Legislature.__new__(Legislature)
    leg.ordinances, leg.counters, leg.bills, leg._month_stats = [], {"ord": {}}, {}, {"ordinances": 0}
    leg.add_agenda = lambda bs: None
    leg._ev = lambda *a, **k: None
    rng = np.random.default_rng(3)
    for i in range(6):
        b = B.Bill(key=f"k{i}", title=f"Kerala Test{i} (Amendment) Bill, 1954", kind="government", tags=[], shift={})
        leg._promulgate(b, 1954, 9, rng, routine=True)
    isos = [o["iso"] for o in leg.ordinances]
    assert isos == sorted(isos)
