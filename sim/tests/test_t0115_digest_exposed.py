"""T-0115 (1956 decision 6): the month digest keeps an exposed covert item (with its draw p when recorded) and still
drops the hidden ones."""
import importlib.util
import json

from kerala_sim.paths import ROOT

spec = importlib.util.spec_from_file_location("month_digest", ROOT / "tools" / "month_digest.py")
md = importlib.util.module_from_spec(spec)
spec.loader.exec_module(md)


def test_exposed_kept_hidden_dropped(tmp_path, monkeypatch):
    run = tmp_path / "world-1957-x"
    run.mkdir()
    months = {"1957-09": {
        "events": [{"marker": "(S)", "date": "1 September", "section": "politics", "text": "covert payment", "kind": "covert_spend"}],
        "bus": [{"kind": "covert_exposed", "sponsor": "ussr", "funded": ["communist_party"], "size": {"annual_lakh": 11.79}}],
        "draws": [{"kind": "covert_spend", "p": 0.2}],
        "proposals": [{"kind": "covert_exposed", "id": "covert-ussr-1957-09", "text": "ussr: covert funding of communist_party is exposed",
                       "event": {"actor": "ussr", "p": 0.0312}}]}}
    (run / "months.json").write_text(json.dumps(months), encoding="utf-8")
    (run / "indicators.csv").write_text("period\n1957-09\n", encoding="utf-8")
    monkeypatch.setattr(md, "RUNS", tmp_path)
    txt = md.digest("world-1957-x", tmp_path / "out")[0].read_text(encoding="utf-8")
    assert "covert_exposed" in txt and "communist_party" in txt and "p = 0.0312" in txt
    assert "covert payment" not in txt and "covert_spend" not in txt
