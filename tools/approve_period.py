"""Turn an approved period proposal (timeline/proposed/<a>-<b>.md) into year files and archive the proposal.

    python3 tools/approve_period.py timeline/proposed/1788-1797.md summaries.json "approval note"

``summaries.json`` maps year -> one-line summary. Each year file gets the period's sim_runs, the year's section
from the proposal, and (for the last year) the decade-wide sections that follow the year sections.
"""
import json
import re
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent.parent
src = Path(sys.argv[1]); summ = json.load(open(sys.argv[2])); note = sys.argv[3]
text = src.read_text(encoding="utf-8")
fm = yaml.safe_load(text.split("---")[1])
body = text.split("---", 2)[2]
parts = re.split(r"^## (\d{4})\n", body, flags=re.M)
years = {int(parts[i]): parts[i + 1] for i in range(1, len(parts), 2)}
last = max(years)
tail_split = re.split(r"^(## (?!\d{4}).*)$", years[last], maxsplit=1, flags=re.M)
if len(tail_split) == 3:
    years[last] = tail_split[0]
    tail = tail_split[1] + tail_split[2]
else:
    tail = ""
for y, txt in sorted(years.items()):
    txt = txt.strip()
    if y == last and tail:
        txt += "\n\n" + tail.strip()
    if y == min(years):
        pre = re.sub(r"^# (\d{4})[–-](\d{4}).*$", r"## The decade \1–\2", parts[0].strip(), count=1, flags=re.M)
        txt = pre + "\n\n" + txt if pre else txt
    head = {"period": y, "status": "approved", "summary": summ[str(y)], "sim_runs": fm["sim_runs"]}
    out = "---\n" + yaml.safe_dump(head, allow_unicode=True, sort_keys=False, width=1000) + "---\n\n" + f"# {y}\n\n*{note}*\n\n" + txt + "\n"
    (ROOT / "timeline" / f"{y}.md").write_text(out, encoding="utf-8")
arch = ROOT / "timeline" / "archive" / f"proposed-{src.stem}"
arch.mkdir(parents=True, exist_ok=True)
shutil.move(str(src), arch / src.name)
print(f"wrote {len(years)} year files; archived to {arch}")
