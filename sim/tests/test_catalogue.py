from __future__ import annotations

import pytest
import yaml

from kerala_sim.world.catalogue import (Catalogue, CatalogueError, eval_when, generate_family_entries,
                                        spending_heads)
from kerala_sim.world.params_tree import ParamTree, Param


def _tree(*paths):
    return ParamTree({p: Param(path=p, unit="x", default=1.0, changes=[]) for p in paths})


def _entry(i, **kw):
    e = {"id": i, "title": i, "domain": "land", "kind": "act", "origin": "transplant", "importance": "normal",
         "evidence": ["x"]}
    e.update(kw)
    return e


def _write(folder, name, entries):
    (folder / name).write_text(yaml.safe_dump(entries), encoding="utf-8")


def _validate(entries, tmp_path, **kw):
    cat = Catalogue(entries)
    return cat.validate(tree=kw.pop("tree", _tree("a.b")), politics_keys=kw.pop("politics_keys", {"p1"}),
                        matrix_ids=kw.pop("matrix_ids", {"G01"}), root=tmp_path)


def test_real_catalogue_loads_and_validates_clean():
    cat = Catalogue.load()
    assert len(cat.entries) > 40
    assert cat.validate() == []
    assert not cat.duplicates


def test_load_skips_underscore_files_and_reads_folder(tmp_path):
    _write(tmp_path, "a.yaml", [_entry("x.one")])
    _write(tmp_path, "_skip.yaml", [_entry("x.two")])
    cat = Catalogue.load(tmp_path, tree=_tree())
    assert [e["id"] for e in cat.entries] == ["x.one"]


def test_duplicate_ids_across_files(tmp_path):
    _write(tmp_path, "a.yaml", [_entry("x.one")])
    _write(tmp_path, "b.yaml", [_entry("x.one")])
    cat = Catalogue.load(tmp_path, tree=_tree())
    assert any("duplicate id" in e for e in cat.validate(tree=_tree(), politics_keys=set(), matrix_ids=set()))


def test_validator_catches_each_fault(tmp_path):
    (tmp_path / "src.md").write_text("x")
    good_canon = {"adopted": "1950-01", "decision": "d", "source": "src.md"}
    cases = {
        "unknown kind": _entry("a", kind="nope"),
        "unknown domain": _entry("a", domain="nope"),
        "unknown origin": _entry("a", origin="nope"),
        "unknown importance": _entry("a", importance="nope"),
        "missing required field 'title'": {k: v for k, v in _entry("a").items() if k != "title"},
        "requires 'zzz' does not exist": _entry("a", available={"requires": ["zzz"]}),
        "excludes 'zzz' does not exist": _entry("a", available={"excludes": ["zzz"]}),
        "instrument param 'q.r'": _entry("a", instrument=[{"param": "q.r", "value": 1}]),
        "politics key 'bad'": _entry("a", politics="bad"),
        "matrix row 'X9'": _entry("a", matrix=["X9"]),
        "canon.adopted missing": _entry("a", origin="canon", canon={"decision": "d", "source": "src.md"}),
        "canon.decision missing": _entry("a", origin="canon", canon={"adopted": "1950-01", "source": "src.md"}),
        "canon.source missing": _entry("a", origin="canon", canon={"adopted": "1950-01", "decision": "d"}),
        "does not exist": _entry("a", origin="canon", canon=dict(good_canon, source="nofile.md")),
        "stance": _entry("a", stances={"class": {"owner": -1.5}}),
        "controversy": _entry("a", controversy=1.2),
        "bad when": _entry("a", available={"when": "__import__('os')"}),
    }
    for needle, e in cases.items():
        errs = _validate([e], tmp_path)
        assert any(needle in x for x in errs), (needle, errs)
    ok = _entry("a", origin="canon", canon=good_canon, instrument=[{"param": "a.b", "value": 1}], politics="p1",
                matrix=["G01"], stances={"class": {"owner": -0.5}}, controversy=0.5)
    assert _validate([ok], tmp_path) == []
    np_ok = _entry("a", instrument=[{"param": "new.p", "value": 2}], new_params=[{"param": "new.p", "value": 2}])
    assert _validate([np_ok], tmp_path) == []


def _fixture():
    canon = {"decision": "d", "source": "s"}
    return Catalogue([
        _entry("base", origin="canon", canon=dict(canon, adopted="1950-01")),
        _entry("old", origin="canon", canon=dict(canon, adopted="1948-01"), repealed="1949-06"),
        _entry("later", origin="canon", canon=dict(canon, adopted="1960-01")),
        _entry("needs_base", available={"from": "1952-01", "requires": ["base"]}),
        _entry("needs_old", available={"from": "1952-01", "requires": ["old"]}),
        _entry("blocked_by_base", available={"from": "1952-01", "excludes": ["base"]}),
        _entry("expires", available={"from": "1952-01", "until": "1953-12"}),
        _entry("not_yet", available={"from": "1955-01"}),
        _entry("cond", available={"from": "1952-01", "when": "land.tenant_share > 0.25"}),
        _entry("decoy", decoy=True, available={"from": "1952-01"}),
    ])


def test_in_force():
    c = _fixture()
    assert c.in_force("1949-05") == {"old"}
    assert c.in_force("1949-06") == set()
    assert c.in_force("1952-01") == {"base"}
    assert c.in_force("1960-01") == {"base", "later"}


def test_available():
    c = _fixture()
    inf = c.in_force("1952-01")
    av = set(c.available("1952-01", inf, {"land.tenant_share": 0.3}))
    assert av == {"needs_base", "expires", "cond"}
    assert "cond" not in c.available("1952-01", inf, {"land.tenant_share": 0.2})
    assert "cond" not in c.available("1952-01", inf, {})            # a missing name is false
    assert "expires" not in c.available("1954-01", inf)
    assert "not_yet" in c.available("1955-01", inf)
    assert "decoy" in c.available("1952-01", inf, include_decoys=True)


@pytest.mark.parametrize("text,ctx,want", [
    ("a > 1", {"a": 2}, True), ("a >= 2 and b < 1", {"a": 2, "b": 0.5}, True),
    ("a == 2 or b == 9", {"a": 1, "b": 9}, True), ("not (a < 1)", {"a": 2}, True),
    ("a < 1", {"a": 2}, False), ("zzz > 1", {"a": 1}, False), ("x.y >= 0.25", {"x.y": 0.25}, True),
])
def test_when_grammar(text, ctx, want):
    assert eval_when(text, ctx) is want


@pytest.mark.parametrize("text", ["__import__('os')", "a + 1 > 2", "a[0] > 1", "a > 1; b", "a > 'x'", "(a > 1",
                                  "lambda: 1", "a > 1 b", "open('f')"])
def test_when_refuses_outside_grammar(text):
    with pytest.raises(CatalogueError):
        eval_when(text, {"a": 2, "b": 1})


def test_families_generate_expected_ids():
    fam = {
        "tax_rate_step": {"params": ["tax.sales.rate", "tax.absent"], "step": 0.01, "variants": {"raise": 1, "cut": -1}},
        "spending_head_growth": {"variants": {"up5": 0.05, "cut10": -0.1}},
        "wage_floor_step": {"prefix": "labour.min_wage.", "step": 0.1, "variants": {"raise": 1}},
    }
    tree = _tree("tax.sales.rate", "labour.min_wage.coir", "labour.min_wage.cashew")
    out, counts = generate_family_entries(fam, tree, ["Public works", "the Kerala Defence Force"])
    ids = {e["id"] for e in out}
    assert ids == {
        "family.tax_rate_step.tax.sales.rate.raise", "family.tax_rate_step.tax.sales.rate.cut",
        "family.spending_head_growth.public_works.up5", "family.spending_head_growth.public_works.cut10",
        "family.spending_head_growth.the_kerala_defence_force.up5",
        "family.spending_head_growth.the_kerala_defence_force.cut10",
        "family.wage_floor_step.labour.min_wage.coir.raise", "family.wage_floor_step.labour.min_wage.cashew.raise"}
    assert counts == {"tax_rate_step": 2, "spending_head_growth": 4, "wage_floor_step": 2}
    assert all(e["origin"] == "family" for e in out)
    none, c0 = generate_family_entries(fam, _tree(), [])
    assert none == [] and set(c0.values()) == {0}


def test_real_families_generate_for_real_heads_only():
    cat = Catalogue.load()
    fam = [e for e in cat.entries if e["origin"] == "family"]
    # T-0068b item 2: the tax params (sales, plantation acreage, agricultural income, excise) and the three wage floors now exist
    assert cat.family_counts["tax_rate_step"] == 2 * 4 and cat.family_counts["wage_floor_step"] == 3
    assert cat.family_counts["spending_head_growth"] == 3 * len(spending_heads())
    assert len(fam) == sum(cat.family_counts.values())
    wage = cat.get("family.wage_floor_step.labour.min_wage.coir.raise")["instrument"][0]
    assert wage["relative"] is True and abs(wage["delta"] - 0.10) < 1e-9
    plant = cat.get("family.tax_rate_step.tax.plantation.rs_per_acre.raise")["instrument"][0]
    assert plant["delta"] == 1.0 and "relative" not in plant


def test_in_force_1952_includes_every_unrepealed_canon_entry():
    cat = Catalogue.load()
    canon = [e for e in cat.entries if e.get("canon")]
    want = {e["id"] for e in canon if not e.get("repealed")}
    got = cat.in_force("1952-01")
    assert want == got
    assert all(e["id"] not in got for e in canon if e.get("repealed"))
    assert all(e["canon"]["adopted"] <= "1951-12" for e in canon)
