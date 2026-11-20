> **Ported 2026-11-20 (1959 pilot), renumbered from adv/1959-spending's T-0134:** item 1 (the industry list, `params/projects.yaml`) and
> item 2 (steer `budget` pins, now applied after the engine's pass and before the D21 Annual Plan; tests `sim/tests/test_t0145_budget_pins.py`) ported; the steer `soviet` entry ported as a record only (no money moves: builds queue Q3).

status: built 2026-11-16 (session B); see collab/reports/T-0144-T-0145.md
runner: inline Sonnet session with the advisor (one call 2 covering T-0144 and this task if they touch the same budget code); branch `adv/1959-spending` from main
created: 2026-11-16 by Claude (user asked for items 1-3 of the 1958 gaps in a task of their own)

# T-0145: Plan project list, budget-head pins, and the budget-balance gap

Found in the 1958 cycle ("Gaps (method)" in the State at 1 January 1959; "Open for the 1959 cycle" in the 1958 batch). Not in the approved 1959 proposal's C2, which builds
only spending against outlay and the reserve triggers (T-0144). Read T-0132 and T-0144 first. These three feed the June 1959 budget session (proposal C1 (b)).

## 1. The Second Plan's project list
The Second Plan (Rs 19,200 lakh; core 15,700, reserve 3,500; shares social 0.33, industry 0.345, works 0.325) has no project list in the engine; new schemes were left to the
1959 proposal. Add the list as data (`projects.yaml` rows or a plan `projects` key): each project with cost, sector, start month, jobs and power where relevant, and core or
reserve. Sources: collab/pilot/1958-planning-board-session.md (Kayamkulam unit 1 and the reserve unit 2, Neriamangalam, the Aluva tyre works, the export mill, the Kottayam estate,
Vizhinjam harbour and the Rs 50 lakh engineering, the four coastal urban centres Rs 1,200 lakh, the High Range scheme). Projects start only as T-0144's pacing allows.

## 2. Pins on budget heads
The teacher and bed targets bind only through the heads. Add steer `budget` pins (head, amount or growth, from month) that the government engine honours in the budget
month, validated like `plans`. The June 1959 session writes its decisions into them (skill simulate, "Working sessions"). Include tax-rate pins (the sales tax) and the ration subsidy.

## 3. The budget-balance gap
Econ shows -1.14% of GDP against -1.8% in the ledger (T-0128, F7). Split the gap into definition (what each counts: loans, the Fund, ration sales gross or net) and substance,
by listing the lines of both; fix definition differences by one stated convention, log any remainder as an assumption (A-id in sim/ENGINES.md), never adjust an output.
Also check F7's second half: in-year inflation uses the previous December's rate.

## Done when
Tests pass (from sim/: ../.venv/Scripts/python -m pytest tests -q -n auto --dist loadgroup); a short ensemble shows each effect; ENGINES.md ids added; collab/BOARD.md updated;
the 1958 approved years still reproduce (steer tests). Line endings checked with `git diff --stat` after each bulk edit.
