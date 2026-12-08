---
name: run-review
description: Review a year's World steering run before any page is written — hunt anomalies (dead or impossible people, implausible institutions, halt answers that did not take, data gaps, indicators out of band or mislabelled, comparisons against India and the real record), and triage each into a bug fix with a rerun from January, an item for next year's builds file, a canon choice for the user, or acceptance with page wording. Use in phase 4 of the year cycle (skill simulate), after any rerun, or when a figure in a draft looks wrong.
---

# Reviewing a steering run

The engines are good at consistency and bad at plausibility. A run is not canon material until someone has read it as a sceptical
historian would. Model: `collab/pilot/1959-run-review.md` (findings R1-R12 with triage). The 1952-58 version is in
`collab/archive/skills-pre-1960/`.

## Start here
`python tools/run_review_prep.py RUN` (from the repo root; writes `RUN/review_prep.md`): steer against December, month jumps, fired dated
levers, Acts and flags, table parity. Investigate what it lists; do not rewrite its scans over `months.json`. The checklist below covers what
a script cannot judge (people, institutions, plausibility).

## Read
- `summary.md`, the halts file and `proposals.json`.
- `python -m kerala_sim.world check RUN` (from `sim/`; from 1962 on Core v3: `-m kerala_sim.core_v3.year check RUN`, which writes `check.md` only, no `review.md`) first: it writes `review.md` beside `check.md` with the mechanical items (the dead
  in later events, December-to-January jumps, flat columns, the kickoff band, menu facts). Read it, then hunt the rest.
- `python ../tools/month_digest.py RUN`: one file a month, hidden items left out.
- `indicators.csv`: every column, January against December, and against the previous year.
- `PYTHONIOENCODING=utf-8 python ../tools/year_annual.py YYYY`.

## Hunt (a checklist; add to it when something new turns up)
1. **The halts took.** Every answer in the steer reached the World: each forced measure, set_param, budget pin, shock and session order
   (check the bill's stage, the budget head's figure, the lever's value in the month:
   `python tools/lever_index.py --run RUN --changed YYYY` lists every lever the year moved, by whom). A lever that moved but whose effect did not
   (1959: the ration cuts, overridden by A-RT9b) is a finding.
2. **People.** Anyone named after their death (grep the digests for registry `died` names); a real person dead before their real date;
   a minister or senator who is also a member where the rules forbid; one person holding two seats (1959: four senators in both halves);
   duplicate names or broken naming conventions.
3. **Institutions.** Bill pass and defeat rates; ordinances and their lapse; sessions and sittings against the calendar; the Act count
   (`leg_acts`) and titles; budget speech against the accounts (the speech leaves out the year's tax measures until A7; budgets book to
   the next ledger year).
4. **Numbers.** December-to-January jumps (most are by design: the ration margin reset, the January stock import, the yearly investment
   decision); bands against the kickoff; signs (prices against wages, the reserves, the Fund); a ratio or
   index that may not mean what its name says (read the code that writes it); annual-rate indicators summed by mistake; two owners for
   one number (C2).
5. **Projects.** A project that stalls and "finishes" the next month without a resumption (C5); money short in a Development Fund account.
6. **Against reality.** Kerala against India and Ceylon on one consistent series; a gap that grows or shrinks fast needs a cause.
7. **Automatic Kingdom decisions** (user, 2026-12-07): `python tools/audit_year_levers.py YYYY --run RUN` lists the Kingdom's choices dated
   in the lever table from the real record. Any OPEN row the run applied is a finding: hold it in the steer and rerun from January
   (1964: the RBK's Bank Rate in September and the family-planning step in January). Also look for January steps in the vitals and
   other series that come from such a date or from a build's level reset (1964: deaths -28% from the A13 recalibration, a decided reset).
8. **Data gaps.** Sudden fallbacks: a 0.98 default, a constant across years, an empty column.
9. **Draws.** Every alternate event recorded with its p and plausible for its place; nothing major that should have halted and did not.
10. **Menus and facts.** Every negotiation draw with effects has its fact; no two engines decide the same thing; nothing drawn twice.
11. **Hidden items** never reach a digest or page unless exposed.
12. **Continuity** with approved canon: the previous "State at 1 January", earlier pages, the Constitution, decisions already taken.

### From 1962 (v3 with the Rust engine), also hunt (see `../simulate/v3-rust-notes.md`)
- **Every halt answer took:** the lever's `changes` in the December pickle and `hist['steer_done']` (1962: the June answers had not, V3-328).
- **Which figure wins:** quote Rust's figure. Where a v3 core is more robust (by season, division or class), say why and use it.
- **Rust's known weak spots:**
  - devaluation pass-through;
  - the Plan's response;
  - the revenue basis (the ration off budget from April 1962; the residual heads in the corporation-tax line);
  - the cutover imports;
  - rice (Rust paddy against v3's crop series against the approved harvest).
- **Big moves in Rust's books:** bank loans, the current account, public and external debt, and the Corporation's cash and debt. Capture
  the month outputs (wrap `econ_rs_core._write`, as for a halt card) when a total looks off.
- **Bills the kernel passes that nobody asked for:** an old opposition bill resurfacing as a government Act. Settle its contents or drop
  it.

### From 1964 (Gemini writes the narrative)
- **Every mapped Gemini item took** (`collab/YYYY-gemini-map.md` status "took", with the month), or the review says why not.
- **The government agent enacted nothing** (`gov.flag_only` 1): its measures are in `hist["gov_flags"]`, listed for the close pack and the
  next proposal, never as canon choices.
- The review stays Claude's (engine faults and figures). After it, write the close pack (`tools/gemini_pack.py close YYYY`) for the user.

## Triage each finding
- **Breaking bug** (a crash, or a run that cannot go on; user 2026-11-21: only these are fixed mid-year): fix it; log an assumption in `sim/ENGINES.md`; add one quick test and run the touched file's tests
  (`-n 6` at most; light testing, user 2026-12-07); archive the run (a move: `runs/_archive_world-YYYY-steer-sYYYY-rN`) and **rerun from January** on the same
  seed. The halts' answers are in the steer as `accepted`, so the rerun passes them; check that each earlier outcome held and take any that
  moved back to the user. Regenerate the digests. Add a `LOG.md` row. A fix that would reshuffle the year is put to the user first
  (rerun, or defer and write the canon around it: 1959 R1).
- **Other faults** (wrong but not breaking: a mis-targeted effect, an implausible draw rule): no fix in the year. The builds file, with a
  ready patch if one is written (`collab/patches/`); the year keeps the run, and the pages word around it.
- **New need** (a missing lever, engine or halt form): no build in the year. Add it to `collab/BUILDS-BEFORE-<YYYY+1>.md` with its source
  (R-number) and why it matters next year; decide with the user how the pages describe the gap (e.g. "takes effect from January 1960").
- **Canon choice:** a fork the user should decide, in proposal form with a recommendation. Record the answer in `state/decisions.md` and
  the steering file; rerun only if it changes the run's data.
- **Accept, with page wording:** plausible though surprising, or a text fault in the engine's own wording (1959: "passes … lost 75-76",
  a stall "finished" next month). Note the wording the chronology and wiki pages use.
- **Open:** a real issue not blocking this year; log it open in `ENGINES.md` or the builds file.

Never edit an output, and never loosen a test to pass.

## Done when
A full pass finds nothing new. Write the review file (`collab/pilot/YYYY-run-review.md` or the year's folder) and report to the user in a
few lines: bugs fixed (with assumption ids), decisions needed, what was accepted with its page wording, and what went to the builds file.
