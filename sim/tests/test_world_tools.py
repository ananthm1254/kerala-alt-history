from __future__ import annotations

import json
from pathlib import Path
import shutil
import pytest

from kerala_sim import paths
from kerala_sim.world.__main__ import main
from kerala_sim.world.check import check
from kerala_sim.world.diff import diff, report_md


def setup_pair(tmp_path: Path) -> tuple[Path, Path]:
    src = paths.RUNS / "month-1949-s1949"
    a = tmp_path / "a"
    b = tmp_path / "b"
    a.mkdir(parents=True, exist_ok=True)
    b.mkdir(parents=True, exist_ok=True)
    shutil.copy(src / "months.json", a / "months.json")
    if (src / "indicators.csv").is_file():
        shutil.copy(src / "indicators.csv", a / "indicators.csv")
    shutil.copy(src / "months.json", b / "months.json")
    if (src / "indicators.csv").is_file():
        shutil.copy(src / "indicators.csv", b / "indicators.csv")
    return a, b


def test_diff_identical(tmp_path: Path):
    a, b = setup_pair(tmp_path)
    d = diff(a, b)
    assert d["only_a"] == []
    assert d["only_b"] == []
    assert d["indicators"] == []
    assert d["events_added"] == []
    assert d["events_removed"] == []
    assert d["draws_changed"] == []
    rep = report_md(d, "a", "b")
    assert rep.strip() == "No differences."


def test_diff_indicator(tmp_path: Path):
    a, b = setup_pair(tmp_path)
    b_months_file = b / "months.json"
    data = json.loads(b_months_file.read_text(encoding="utf-8"))
    data["1949-05"]["indicators"]["cpi_1939_100"] += 1.0
    b_months_file.write_text(json.dumps(data), encoding="utf-8")

    d = diff(a, b)
    assert len(d["indicators"]) == 1
    item = d["indicators"][0]
    assert item["label"] == "1949-05"
    assert item["column"] == "cpi_1939_100"
    assert abs((item["b"] - item["a"]) - 1.0) < 1e-6


def test_diff_tolerance(tmp_path: Path):
    a, b = setup_pair(tmp_path)
    b_months_file = b / "months.json"
    data = json.loads(b_months_file.read_text(encoding="utf-8"))
    data["1949-05"]["indicators"]["cpi_1939_100"] += 1e-12
    b_months_file.write_text(json.dumps(data), encoding="utf-8")

    d = diff(a, b, tol=1e-9)
    assert len(d["indicators"]) == 0


def test_diff_event_removed(tmp_path: Path):
    a, b = setup_pair(tmp_path)
    b_months_file = b / "months.json"
    data = json.loads(b_months_file.read_text(encoding="utf-8"))
    target_month = None
    for m in sorted(data.keys()):
        if data[m].get("events"):
            target_month = m
            del data[m]["events"][0]
            break
    b_months_file.write_text(json.dumps(data), encoding="utf-8")

    d = diff(a, b)
    assert len(d["events_removed"]) == 1
    assert len(d["events_added"]) == 0
    assert d["events_removed"][0]["label"] == target_month


def test_diff_event_added(tmp_path: Path):
    a, b = setup_pair(tmp_path)
    b_months_file = b / "months.json"
    data = json.loads(b_months_file.read_text(encoding="utf-8"))
    new_ev = {"y": 1949, "m": 7, "day": 12, "section": "test", "text": "New event added"}
    data["1949-07"]["events"].append(new_ev)
    b_months_file.write_text(json.dumps(data), encoding="utf-8")

    d = diff(a, b)
    assert len(d["events_added"]) == 1
    assert len(d["events_removed"]) == 0
    assert d["events_added"][0]["label"] == "1949-07"
    assert d["events_added"][0]["event"]["text"] == "New event added"


def test_diff_draw_changed(tmp_path: Path):
    a, b = setup_pair(tmp_path)
    b_months_file = b / "months.json"
    data = json.loads(b_months_file.read_text(encoding="utf-8"))
    target_month = None
    for m in sorted(data.keys()):
        if data[m].get("draws"):
            target_month = m
            data[m]["draws"][0]["fired"] = not data[m]["draws"][0]["fired"]
            break
    b_months_file.write_text(json.dumps(data), encoding="utf-8")

    d = diff(a, b)
    assert len(d["draws_changed"]) == 1
    assert d["draws_changed"][0]["label"] == target_month
    assert d["draws_changed"][0]["index"] == 0


def test_diff_month_only_one_side(tmp_path: Path):
    a, b = setup_pair(tmp_path)
    b_months_file = b / "months.json"
    data = json.loads(b_months_file.read_text(encoding="utf-8"))
    del data["1949-12"]
    b_months_file.write_text(json.dumps(data), encoding="utf-8")

    d = diff(a, b)
    assert d["only_a"] == ["1949-12"]
    assert d["only_b"] == []


def test_diff_shadow(tmp_path: Path):
    a, b = setup_pair(tmp_path)
    shadow_dir = b / "shadow" / "health"
    shadow_dir.mkdir(parents=True, exist_ok=True)
    shadow_months = {
        "1949-03": {
            "events": [{"y": 1949, "m": 3, "day": 10, "section": "health", "text": "Shadow event"}],
            "indicators": {},
            "draws": [],
        }
    }
    (shadow_dir / "months.json").write_text(json.dumps(shadow_months), encoding="utf-8")

    d = diff(a, b, shadow="health")
    assert len(d["events_added"]) == 1
    assert len(d["only_a"]) == 11


def test_check_clean(tmp_path: Path):
    a, _ = setup_pair(tmp_path)
    findings = check(a)
    errors = [f for f in findings if f.get("severity") == "error"]
    assert len(errors) == 0


def test_check_continuity(tmp_path: Path):
    a, _ = setup_pair(tmp_path)
    a_months_file = a / "months.json"
    data = json.loads(a_months_file.read_text(encoding="utf-8"))
    pop_05 = data["1949-05"]["indicators"]["population_m"]
    factor = (1.05 * pop_05) / data["1949-06"]["indicators"]["population_m"]
    for m in sorted(data.keys()):
        if m >= "1949-06":
            data[m]["indicators"]["population_m"] *= factor
    a_months_file.write_text(json.dumps(data), encoding="utf-8")

    findings = check(a)
    errs = [f for f in findings if f.get("id") == "pop-continuity" and f.get("severity") == "error"]
    assert len(errs) == 1
    assert errs[0]["label"] == "1949-06"


def test_check_range(tmp_path: Path):
    a, _ = setup_pair(tmp_path)
    a_months_file = a / "months.json"
    data = json.loads(a_months_file.read_text(encoding="utf-8"))
    data["1949-02"]["indicators"]["govt_approval_pct"] = 120
    a_months_file.write_text(json.dumps(data), encoding="utf-8")

    findings = check(a)
    errs = [f for f in findings if f.get("id") == "approval-range" and f.get("severity") == "error"]
    assert len(errs) == 1
    assert errs[0]["label"] == "1949-02"


def test_check_sum(tmp_path: Path):
    a, _ = setup_pair(tmp_path)
    a_months_file = a / "months.json"
    data = json.loads(a_months_file.read_text(encoding="utf-8"))
    data["1949-04"]["indicators"]["intention_ksc"] = 0.9
    data["1949-04"]["indicators"]["intention_cpk"] = 0.3
    a_months_file.write_text(json.dumps(data), encoding="utf-8")

    findings = check(a)
    errs = [f for f in findings if f.get("id") == "intention-sum" and f.get("severity") == "error"]
    assert len(errs) == 1
    assert errs[0]["label"] == "1949-04"


def test_check_registry(tmp_path: Path):
    a, _ = setup_pair(tmp_path)
    offices_yaml = tmp_path / "offices.yaml"
    offices_yaml.write_text(
        "prime_minister:\n"
        "  title: Prime Minister of Kerala\n"
        "  holders:\n"
        '    - {name: "Test PM", from: "1947-08-15", died: "1949-03-01"}\n',
        encoding="utf-8",
    )
    findings = check(a, offices_path=offices_yaml)
    errs = [f for f in findings if f.get("id") == "office-dead" and f.get("severity") == "error"]
    assert len(errs) >= 1
    assert errs[0]["label"] == "1949-04"


def test_cli_diff_and_check(tmp_path: Path):
    a, b = setup_pair(tmp_path)
    main(["diff", str(a), str(b)])
    assert (b / f"diff_{a.name}.md").is_file()

    try:
        main(["check", str(a)])
    except SystemExit:
        pass
    assert (a / "check.md").is_file()
