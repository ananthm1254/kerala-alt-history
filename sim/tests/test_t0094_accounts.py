"""T-0094: the national accounts module and engine (D14 phase 0).

The fixture is the committed 1955 run (`months.json`, read only). The facts it checks are the ones the task file
states: the current-flow rule, the government and balance-of-payments identities, and the 1955 trade totals.
"""
from __future__ import annotations

import json

from kerala_sim import paths
from kerala_sim.world import accounts as A
from kerala_sim.world.contract import Tick
from kerala_sim.world.engines.accounts import Accounts
from kerala_sim.world.modes import Modes

FIXTURE = paths.SIM / "runs" / "world-1955-01_1955-12-steer-s1955" / "months.json"


def fixture() -> dict:
    return json.loads(FIXTURE.read_text(encoding="utf-8"))


def labelled(rec: dict, label: str) -> dict:
    out = dict(rec)
    out["label"] = label
    return out


def months_of(data: dict, channels=None, add_labels: bool = True) -> list[dict]:
    """The twelve months through `month_accounts`, passing last month's reserves for `reserves_change`."""
    out, prev = [], None
    for label in sorted(data):
        rec = labelled(data[label], label) if add_labels else data[label]
        got = A.month_accounts(rec, channels=None if channels is None else channels(label, rec), prev_reserves_lakh=prev)
        out.append(got)
        prev = rec.get("indicators", {}).get("ledger_rbk_reserves_lakh")
    return out


# --------------------------------------------------------------------------------------------- the current-flow rule
def test_is_current_needs_no_instrument_and_no_capital():
    assert A.is_current({"kind": "wage:private", "amount_lakh": 1.0})
    assert A.is_current({"kind": "x", "instrument": None}) is False      # the key's presence is what matters
    assert A.is_current({"kind": "loan", "instrument": "gov_debt_dom", "amount_lakh": 1.0}) is False
    assert A.is_current({"kind": "bank_failure_loss", "capital": True, "amount_lakh": 1.0}) is False
    assert A.is_current({"kind": "bank_failure_loss", "capital": False, "amount_lakh": 1.0}) is True
    assert A.is_current({"kind": "export", "amount_lakh": 1.0, "sector": "plantations"}) is True


# --------------------------------------------------------------------------------------------- facts 2, 3 and 4
def test_government_identity_every_month():
    data = fixture()
    for label in sorted(data):
        got = A.month_accounts(labelled(data[label], label))
        want = data[label]["indicators"]["ledger_gov_net_lending_lakh"]
        assert abs(got["government"]["net_lending"] - want) <= 0.01, (label, got["government"]["net_lending"], want)


def test_balance_of_payments_identity_every_month():
    data = fixture()
    prev = None
    for label in sorted(data):
        got = A.month_accounts(labelled(data[label], label), prev_reserves_lakh=prev)
        now = data[label]["indicators"]["ledger_rbk_reserves_lakh"]
        if prev is not None:
            assert abs(got["external"]["overall"] - (now - prev)) <= 0.02, (label, got["external"]["overall"], now - prev)
        prev = now


def test_1955_year_totals():
    data = fixture()
    year = A.year_accounts(months_of(data))
    assert year["label"] == "1955" and year["months"] == 12
    ext = year["external"]
    assert abs(ext["exports"] - 7373.0) <= 1.0, ext["exports"]
    assert abs(ext["imports"] - 8308.0) <= 1.0, ext["imports"]
    assert abs(ext["remittances"] - 1000.0) <= 1.0, ext["remittances"]
    assert abs(ext["trade_balance"] - (ext["exports"] - ext["imports"])) <= 1e-6


def test_unclassified_is_empty_for_every_month():
    data = fixture()
    for got in months_of(data):
        assert got["unclassified"] == {}


def test_current_plus_capital_equals_overall_every_month():
    data = fixture()
    for label in sorted(data):
        ext = A.month_accounts(labelled(data[label], label))["external"]
        assert abs(ext["current_account"] + ext["capital_account"] - ext["overall"]) <= 1e-6, label


# --------------------------------------------------------------------------------------------- the year's sums
def _channels(label: str, rec: dict) -> dict:
    """A small, plain set of the five published channels, so every block is exercised."""
    m = int(label.split("-")[1])
    return {
        "econ_m.sector_month": {"label": label, "sectors": {
            "rice_food": {"value_lakh": 100.0 + m},
            "plantations": {"value_lakh": 50.5},
        }},
        "households.month": {"persons": 1000.0, "deprived_persons": 100.0 + m, "poverty_pct": 40.0 + 0.1 * m, "gini": 0.34},
        "labour.month": {"unemployment_rate": 0.05},
        "rbk.sheet": {"reserves_lakh": 5000.0 + 10.0 * m, "notes_lakh": 4600.0, "cover_months": 3.5, "backing_pct": 111.1},
        "ledger.balances": {"gov": {"main": {"gov_debt_dom": 2418.46, "gov_debt_ext": 155.56}},
                            "bank": {"main": {"deposits": 6524.05, "loans": 2231.03}}},
    }


def test_year_flows_equal_the_sum_of_the_months():
    data = fixture()
    months = months_of(data, channels=_channels)
    year = A.year_accounts(months)

    def walk(block: str):
        out = year[block]

        def rec(path, node):
            for k, v in node.items():
                if isinstance(v, dict):
                    rec(path + [k], v)
                else:
                    vals = []
                    for m in months:
                        cur = m[block]
                        for part in path + [k]:
                            cur = (cur or {}).get(part) if isinstance(cur, dict) else None
                        vals.append(cur)
                    nums = [x for x in vals if isinstance(x, (int, float)) and not isinstance(x, bool)]
                    if nums:
                        assert abs(v - sum(nums)) <= 1e-6, (block, path + [k], v, sum(nums))
        rec([], out)

    for block in ("output", "income", "government", "external"):
        walk(block)

    assert year["stocks"]["reserves_lakh"] == months[-1]["stocks"]["reserves_lakh"]
    assert year["welfare"]["december"] == months[-1]["welfare"]
    assert year["welfare"]["mean"]["poverty_pct"] == sum(m["welfare"]["poverty_pct"] for m in months) / 12


# --------------------------------------------------------------------------------------------- absent channels
def test_no_channels_leaves_none_and_does_not_raise():
    data = fixture()
    rec = {"label": "1955-01", "posts": data["1955-01"]["posts"], "indicators": {}}
    got = A.month_accounts(rec)
    assert got["output"] is None
    assert all(v is None for v in got["stocks"].values())
    assert all(v is None for v in got["welfare"].values())
    # with the fixture's own indicators only the population is known
    rec2 = {"label": "1955-01", "posts": [], "indicators": data["1955-01"]["indicators"]}
    got2 = A.month_accounts(rec2)
    assert got2["output"] is None
    assert got2["welfare"]["population_m"] == data["1955-01"]["indicators"]["demog_pop_m"]
    assert got2["welfare"]["poverty_pct"] is None


def test_blocks_are_empty_not_none_where_there_are_no_posts():
    got = A.month_accounts({"label": "1955-01", "posts": [], "indicators": {}})
    assert got["income"]["transfers"] == {} and got["government"]["revenue"] == {}
    assert got["external"]["exports_by_sector"] == {} and got["unclassified"] == {}


# --------------------------------------------------------------------------------------------- the engine
class StubWorld:
    """The smallest World the engine needs: `month_record`, `get` for the five channels, `put` into a dict."""

    def __init__(self) -> None:
        self.month_record: dict = {}
        self.vals: dict = {}
        self.puts: dict = {}

    def get(self, path: str, reader: str):
        if path not in self.vals:
            raise KeyError(path)
        return self.vals[path]

    def put(self, path: str, value, writer: str) -> None:
        self.puts[path] = value


def _step_year(engine: Accounts, world: StubWorld, data: dict, start: int = 1, upto: int = 12):
    for m in range(start, upto + 1):
        label = f"1955-{m:02d}"
        world.month_record = labelled(data[label], label)
        world.vals = _channels(label, data[label])
        engine.step(world, Tick(1955, m), [], None)


def test_engine_writes_month_each_month_and_year_in_december():
    data = fixture()
    w = StubWorld()
    acc = Accounts()
    for m in range(1, 12):
        _step_year(acc, w, data, upto=m)
        assert "accounts.month" in w.puts and "accounts.year" not in w.puts
    _step_year(acc, w, data, upto=12)
    assert "accounts.year" in w.puts and w.puts["accounts.year"]["label"] == "1955"
    assert len(w.puts["accounts.year"]["income"]) > 0


def test_engine_indicators_are_rounded_and_carry_the_residual():
    data = fixture()
    w = StubWorld()
    acc = Accounts()
    w.month_record = labelled(data["1955-01"], "1955-01")
    w.vals = _channels("1955-01", data["1955-01"])
    jan = acc.step(w, Tick(1955, 1), [], None)            # January: no previous reserves, so no residual
    assert "acc_bop_residual_lakh" not in jan.indicators
    w.month_record = labelled(data["1955-02"], "1955-02")
    w.vals = _channels("1955-02", data["1955-02"])
    res = acc.step(w, Tick(1955, 2), [], None)
    assert "acc_bop_residual_lakh" in res.indicators
    for key in ("acc_trade_balance_lakh", "acc_current_account_lakh", "acc_gov_net_lending_lakh", "acc_hh_balance_lakh"):
        assert key in res.indicators
        assert res.indicators[key] == round(res.indicators[key], 2)


def test_engine_save_and_load_mid_year_gives_the_same_year_accounts(tmp_path):
    data = fixture()

    unbroken_world = StubWorld()
    unbroken = Accounts()
    _step_year(unbroken, unbroken_world, data, upto=12)
    want = unbroken_world.puts["accounts.year"]

    first_world = StubWorld()
    first = Accounts()
    _step_year(first, first_world, data, upto=6)
    first.save(tmp_path)

    second_world = StubWorld()
    second_world.puts = dict(first_world.puts)             # the World keeps what the first engine wrote
    second = Accounts()
    second.load(tmp_path)
    _step_year(second, second_world, data, start=7, upto=12)

    assert second_world.puts["accounts.year"] == want


# --------------------------------------------------------------------------------------------- the mode table
def test_accounts_mode_is_off_to_1955_and_native_from_1956():
    modes = Modes.from_yaml(paths.SIM / "params" / "world_modes.yaml")
    assert modes.resolve("accounts", 1947) == "off"
    assert modes.resolve("accounts", 1955) == "off"
    assert modes.resolve("accounts", 1956) == "native"
    assert modes.resolve("accounts", 1960) == "native"
