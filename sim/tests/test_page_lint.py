"""T-0107: tools/page_lint.py on a made-up page (it only reports)."""
import importlib.util
from pathlib import Path

SPEC = importlib.util.spec_from_file_location("page_lint", Path(__file__).resolve().parents[2] / "tools" / "page_lint.py")
PL = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(PL)

PAGE = """---
title: March 1956
period: 1956-03
status: finished
summary: x
sim_runs: []
---
# March 1956
- The run's index is high. See [[No Such Page Anywhere]] and [[Kerala]].
- Covert funds arrive.
- Old Member speaks.
## Births and deaths
- Old Member
## Draws and decisions
- The seed was 5 and the engine ran.
"""


def test_lint_page(tmp_path):
    f = tmp_path / "03.md"
    f.write_text(PAGE, encoding="utf-8")
    ctx = {"titles": {"kerala"}, "dead": {"Old Member": 1955}, "runs": {}, "fig_checked": 0}
    got = PL.lint_file(f, "timeline", ctx)
    kinds = [k for k, _, _ in got]
    assert kinds.count("meta") == 1                      # only the body line, not Draws and decisions
    assert "hidden" in kinds and "front" in kinds        # status 'finished' is outside the vocabulary
    assert [m for k, _, m in got if k == "links"] == ["[[No Such Page Anywhere]]"]
    assert [ln for k, ln, _ in got if k == "dead"] == [11]   # not the Births and deaths section
