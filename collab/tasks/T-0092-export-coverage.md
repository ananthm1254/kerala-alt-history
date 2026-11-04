status: done
runner: cli
model: opencode/deepseek-v4.1-flash-free
created: 2026-11-04 by Claude

# T-0092: Export coverage and real trade shares (A-EC-G6)

## Goal
Exports in the econ engine cover eight commodities (`COMMODITIES` in `sim/kerala_sim/econ/state.py`; shares in
`sim/params/econ_external.yaml`, all grade C guesses). Everything else exports nothing: the rest of plantations
(coffee, cardamom, spices), 40% of coconut and coir, forestry and mining (timber, ilmenite and monazite sands),
traditional industry (handloom, tiles) and modern manufacturing. Rubber's export share, 0.15, looks far too low (the
user's view): in this world Kerala is sovereign, so rubber sold to India's tyre makers is an export. The task has two
parts: (A) real research, (B) the export lines in code. Nothing may change before model year 1956.

## Scope (the only files you may create or change; one path per bullet, or the dispatcher's scope check misreads it)
- `research/real-trade-1950s.md`
- `sim/kerala_sim/econ/state.py`
- `sim/kerala_sim/econ/external.py`
- `sim/params/econ_external.yaml`
- `sim/tests/test_t0092_exports.py`
- `collab/reports/T-0092.md`

## Part A: research (`research/real-trade-1950s.md`)
Real facts only. Every line is sourced and tagged: `[S]` checked, `[W]` weak, `[C]` conflicting, `[?]` not found
(AGENTS.md rule 4). Never invent a number: "not found" is a good answer. Cover Travancore-Cochin (and Malabar and South
Canara where possible), about 1950-56:
1. **Rubber first:**
   - output (tonnes);
   - how much went to Indian manufacturers outside the state;
   - India's rubber consumption and imports;
   - any foreign exports.

   Sources to try: the Rubber Board / Indian Rubber Statistics, the Travancore-Cochin administration reports, the
   Economic Survey.
2. For pepper, tea, coffee, cardamom, coir and coir products, cashew kernels, coconut oil, copra, fish, timber, ilmenite
   and monazite, where found:
   - output;
   - exports abroad;
   - sales to the rest of India;
   - the main destinations.
3. Travancore-Cochin's total exports and imports, foreign and with the rest of India, if any source gives them.
4. A summary table: commodity, share of output sold outside the state (India and abroad separately), source, tag.

## Part B: code
1. Add export lines for what exports nothing now: the rest of plantations, the rest of coconut and coir, forestry and
   mining, traditional industry, and modern manufacturing.
   - Each is a new entry in `COMMODITIES`, with a row in `econ_external.yaml`: `sector`, `sector_share`,
     `export_share` and partner shares.
   - Values are grade C, commented, and taken from Part A where Part A found something.
2. **A `from` year.** The new lines' exports are zero before model year 1956 (a key such as `active_from: 1956`, per row
   or for the block), so the approved years 1950-55 reproduce exactly.
   - Keep the existing eight rows' numbers as they are, **including rubber**.
   - Put the rubber value you recommend, with its source, in the report. Claude sets it after review.
3. **Manufactured exports.** Give the modern manufacturing line a parameter hook that a later export-credit policy can
   raise (e.g. an `export_share_slope` on the firms engine's output, or a multiplier key). Describe it in the report.
   No policy is switched on.
4. Check that every array shaped by `COMMODITIES` still works (grep `COMMODITIES` and the `C` dimension in `state.py`).
5. **Report only, no code.** The commodities engine (`sim/kerala_sim/world/engines/commodities.py`) computes monthly
   export values that disagree with the annual accounts. In 1955 (Rs crore) it gives rubber 5.4, pepper 4.1 and tea
   12.7, against the accounts' 5.0, 11.3 and 16.7. Find why, and propose which should be the single source.
6. Tests in `sim/tests/test_t0092_exports.py`:
   - before 1956, exports are identical to today's;
   - from 1956, the new lines export;
   - every commodity's partner shares sum to 1.

## Done when
- The research file exists, with tags and sources.
- The tests pass.
- The full suite has no new failures. Known old failures:
  - `test_calendar.py::test_eligibility_follows_memberships`;
  - `test_world_elections::test_reports_written` (intermittent).
- The report gives:
  - the recommended rubber export share, with its source;
  - the new lines and their values;
  - the commodities-engine finding.

## Checks to run
- From `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests/test_t0092_exports.py -q | tail -5`
- Full suite from `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests -q -n auto --dist loadgroup | tail -15`
- Do **not** run `python -m kerala_sim.world run`, `approve`, `kickoff`, or any command that writes to `sim/runs/`.

## Context to read first
- `AGENTS.md` (your rules).
- `sim/ENGINES.md` rows A-EC28 to A-EC32 and A-EC-G6.
- `sim/kerala_sim/econ/external.py`.

## Review
<!-- Claude fills this in: merged / rejected and why -->
