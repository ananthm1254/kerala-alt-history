status: built (tests: tests/test_second_plan.py; full suite run before the commit)
runner: pilot-inline (Opus session, branch pilot/1958-builds)
created: 2026-11-15 by Claude

# T-0132: The Second Plan from the steer (G2 working session)

## Goal
The engine knew one plan (the First, 1953-08..1958-07) and carried its shares on after it ended. The user sized the Second Plan in the Planning Board
working session (collab/pilot/1958-planning-board-session.md); the World must carry it.

## Built
- steer.py: top-level `plans` list (id, title, start, end, adopt, review_year, outlay_lakh, core_lakh, reserve_lakh, shares, text, heads, note), validated.
- government.py: `_steer_plan` adopts a steer plan in its adopt month (once), with an event; the old plan is kept in `previous`, its fulfilment and departure
  carry until the next budget; a steer plan's outlay is never recomputed; the review year is the plan's own; event titles use the plan's title.
- ENGINES.md A-J3j. steer/1958.yaml `plans: second` (adopt 1958-12).

## Not built (1959 cycle)
The Second Plan's project list in projects.yaml (new schemes start in 1959 through the 1959 proposal), the reserve list's triggers (start when a foreign
credit or partner is signed), budget-head pins (teacher and bed targets bind only through the heads), plan spending against outlay (A8).
