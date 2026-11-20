---
name: run-review
description: Review a year's World steering run before any page is written — hunt anomalies (dead or impossible people, implausible institutions, data gaps, indicators out of band or mislabelled, comparisons against India and the real record), triage each into a method fix with a logged assumption and test, a canon decision for the user, or acceptance, then archive and rerun until clean. Use in phase 4 of the year cycle (skill simulate), after any rerun, or when a figure in a draft looks wrong.
argument-hint: <run id or year>
---

# Reviewing a steering run

The engines are good at consistency and bad at plausibility. A run is not canon material until someone has read it
as a sceptical historian would. In 1953 the review found:
- a Senate rejecting 18 of 25 bills;
- the high ranges as Malayalam-speaking;
- Pattom killed by the life table;
- a member dead since 1952 moving a bill;
- a growth figure that was not what its name said.

## Read
- `summary.md`, the halts, `proposals.json`.
- `python ../tools/month_digest.py RUN`: one file a month, hidden items left out.
- `indicators.csv`: every column, January against December, and against the previous year.
- `python ../tools/year_annual.py YYYY`: the annual engines.
- `python -m kerala_sim.world check RUN`.

## Hunt (a checklist; add to it when something new turns up)
**Run `python -m kerala_sim.world check RUN` first** (T-0107; from `sim/`): it writes `review.md` beside `check.md` with the mechanical
items (the dead in later events, December-to-January jumps, flat columns, the kickoff band, menu facts). Read it, then hunt the rest.

1. **People.**
   - Is anyone named after their death? Grep the digests for every registry `status: died` name.
   - Is a real person dead before their real date, or alive after it?
   - Is a minister or senator also an Assembly member where the rules forbid it?
   - Is a name duplicated, or does it break the community naming conventions?
2. **Institutions.**
   - Does the legislature pass and reject bills at plausible rates?
   - Do the senate, the ordinances, sessions and sittings match the calendar?
   - Do budgets match the speech, and do the Act count and titles match the catalogue labels?
3. **Numbers.**
   - Look for level jumps between December and January.
   - Check bands against the kickoff ensemble.
   - Check the signs: prices against wages, the reserves, the Fund.
   - Does a ratio or index mean what its name says? Read the code that writes it before quoting it.
4. **Against reality.**
   - Kerala against India and Ceylon on one consistent series: income per head, growth, prices, harvests.
   - The real Travancore-Cochin figures, where the premise says they should be close.
   - A gap that grows or shrinks fast needs a cause.
5. **Data gaps.** Sudden fallbacks: a 0.98 default, a constant across years, an empty column. A movement or engine
   that behaves oddly often sits on missing input data.
6. **Draws.**
   - Is every alternate event (death, riot, failure) recorded with its p, and is it plausible for its place?
   - Is anything major that should stop for the user mid-year (an election, a crisis)?
7. **Menus and facts.** Every negotiation draw with effects has its fact in `effects.facts`, carried-over menus included (A-NG6). No two engines decide the same thing (the development kit timed out Canada's Sengulam share that a menu had granted). An outcome drawn in one year must not be drawn again later.
8. **Hidden items.** Covert actors must never reach a digest or page unless exposed.
9. **Continuity.** Compare against approved canon: the previous "State at 1 January", earlier pages, the Constitution.

## Triage each finding
- **Method fault**:
  1. fix the engine or the data;
  2. log an assumption in `sim/ENGINES.md` (`A-xx`, with source and range);
  3. add a test;
  4. run the full suite;
  5. archive the run (`runs/_archive_world-YYYY-steer-sYYYY-rN`), rerun, and add a `LOG.md` row.
     Archiving is a **move** (the runner refuses to overwrite a run). `world diff A B` writes `diff_A.md` into B, so
     drop that file before comparing folders. Then regenerate the digests (`tools/month_digest.py RUN_ID`, the run id
     only, not a path).

  Never edit an output, and never loosen a test to pass. Refit to a real target instead.
- **Canon question**: a fork the user should decide, such as the shape of an institution or a reservation policy. Put
  it to the user in the proposal form (skill year-proposal), with a recommendation. Record the answer in
  `state/decisions.md` and the steering file, then rerun.
- **Accept**: plausible though surprising. Note it for the batch's "Decisions for you", as an alternate draw for the
  user.
- **Open**: a real issue not blocking this year (e.g. A-EC-G2, the growth trend). Log it as open in `ENGINES.md` and
  raise it with the user before the next year.
- **Too late for the run**: the data has to change after it (e.g. seating by-election winners). Correct the page
  with a dated note under Draws and decisions, fix the engine, and do the rest at approval.

## Done when
A full pass of the checklist finds nothing new. Report to the user in a few lines:
- the faults fixed, with their assumption ids;
- the decisions taken;
- what was accepted;
- the open items.
