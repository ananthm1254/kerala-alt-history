---
name: year-approve
description: Carry out the user's approval of a year's month batch — mark the pages approved, build the approved World (world approve), seat by-election winners, append indicators, update registries, storylines and the decision log, write "State at 1 January" of the next year, and test, commit and push. Use in phase 7 of the year cycle (skill simulate) when the user approves a batch, with or without changes.
argument-hint: <year>
---

# Approving a year

Approval turns a draft into canon and fixes the World the next year starts from. Do it in this order. Each step is
checked by `python tools/year_status.py YYYY`.

1. **Record the decision** in `state/decisions.md`: the user's words, and every outcome now canon, including alternate
   draws and their run ids. If the user changed anything, apply the change to the pages first. A change to the run's
   data means a rerun (skill run-review), not an edit.
2. **Pages:**
   - On every month page set `status: approved` and add `approved: "YYYY-MM-DD"` to the front matter.
   - Remove the "items waiting for the user" comments.
   - "Proposals for the user:" → "Proposals for the user (approved DATE (user: …)):".
   - Alternate draws "for the user to confirm" → "approved DATE".
3. **The year page:**
   - "(draft, for the user)" → "(approved)".
   - "Decisions for you" → "Decisions for the user (all approved as …, DATE)".
   - Note what was done on approval under any decision that required work.
4. **The World:** from `sim/`, `PYTHONPATH=. ../.venv/Scripts/python -m kerala_sim.world approve YYYY`. This builds
   `world_approved/` and never overwrites it. `--write` is optional and failed on a stale template in 1952; the next
   year's steering file names `start_from` directly.
5. **By-elections:** `periods/seat_byelections.py YYYY`.
   - It seats each by-election winner, reproduced from its seed, in the politics state and the House, and skips seats
     already filled.
   - It stops if a by-election changed the party; handle the seat counts first.
   - Back up `world_approved/politics` and `legislature/` before the first run.
6. **Load check:** `World.load` on `world_approved`, using the engines from `make_world(seed=YYYY)`. Confirm the House
   holds no dead member (`tools/year_status.py`).
7. **Indicators:** append the twelve months to `state/indicators.csv` in its columns. The mapping is the 1952–53 rows':
   reserves are `ledger_rbk_reserves_lakh / 100`, and the source string names the run and the approval date.
   From 1956 the run's own `indicators.csv` also carries the accounts engine's `acc_*` columns (T-0094: trade
   balance, current account, government net lending, household balance, balance-of-payments residual). They are not
   columns of `state/indicators.csv`; adding them is the user's decision (D15 section 5).
   From 1959 `python tools/finance_pages.py YYYY` writes the finance engines' `fin_*` indicators (D22 18) to `indicators.json`
   beside its draft pages; they are shadow figures until D22 17's switch, and adding their columns is the user's decision too.
8. **Registries** (`state/registries/`): offices (ministers, Speaker, senators, boards), memberships, foreign
   relations (each country's `next`), records (league and tournament winners). Update `state/storylines.md`: what
   moved, and each storyline's next check.
9. **World state:** add "## State at 1 January YYYY+1" above the previous one, in its form:
   - government;
   - the senate;
   - the Constitution and what is due;
   - planning;
   - money and budget;
   - economy (with the annual figures);
   - language and the border;
   - foreign;
   - society and sport;
   - gaps (method).

   Update the "As of" line and the year's status line ("approved …; next: the YYYY+1 kickoff").
10. **Tests**, then commit and push, staging only this cycle's files: the pages, the year page, `state/`, `world_approved`
    (tracked), and scripts and docs. Commit message: "YYYY month batch approved (user: …); run … approved
    (world_approved); indicators appended; State at 1 January YYYY+1".
11. Tell the user in a few lines what was done, and raise open method items (`A-` open in `sim/ENGINES.md`) before the
    next kickoff.
