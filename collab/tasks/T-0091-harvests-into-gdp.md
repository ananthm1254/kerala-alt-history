status: open
runner: cli
model: opencode/deepseek-v4.1-flash-free
created: 2026-11-04 by Claude

# T-0091: Harvests into annual GDP (A-EC-G5)

## Goal
The econ engine's annual accounts (GDP, real growth, income per head, poverty) are the January plan's. The year's
realised farm output (harvests, floods), which the monthly engine `econ_m` computes, is only stored in
`state.meta["realised"]` by `Model.close` (`sim/kerala_sim/econ/pipeline.py`, around line 379: "the monthly multipliers
are 1.0 until phase B wires them"). So 1955's +6.9% rice harvest is not in its 1.6% growth, and annual growth is the
same in all 30 kickoff seeds. Wire the realised output of the crop sectors (rice_food, cashew, coconut_coir) into the
year's real volumes, **from model year 1956 only**, so every approved year (1950-55) reproduces exactly.

## Scope (the only files you may create or change; one path per bullet, or the dispatcher's scope check misreads it)
- `sim/kerala_sim/econ/pipeline.py`
- `sim/kerala_sim/econ/monthly.py`
- `sim/kerala_sim/world/engines/econ.py`
- `sim/kerala_sim/world/engines/econ_m.py`
- `sim/params/world_adapters.yaml`
- `sim/params/econ_pipeline.yaml`
- `sim/tests/test_t0091_harvests_gdp.py`
- `collab/reports/T-0091.md`

## Steps
1. Read first: `pipeline.py` (`plan`, `close`, `_assemble`), `monthly.py` (`year_totals`, the native by-sector path from
   about line 149), `world/engines/econ_m.py` (the harvest ratio, `ratio.json`, lines about 180-215; the `close_year`
   calls) and `world/engines/econ.py` (`close_year`). Work out exactly what `realised` holds per sector and how it
   compares with the plan's annual value of the same sector.
2. In `close`, when `realised` is given and `plan.year >= realised_from`, scale the planned real output `Y` of the three
   crop sectors by (realised crop output / planned crop output) for that sector, before the accounts are assembled, so
   GDP, real growth, income per head and poverty follow the harvest. Leave TFP (`lnA`), capital and the other sectors
   alone. Next year's growth is then measured from the realised level (a bumper year followed by a normal year shows a
   fall: that is correct).
3. `realised_from` is a parameter: default 9999 in `params/econ_pipeline.yaml` (the standalone model and its fixtures do
   not move), set to 1956 for the World in `params/world_adapters.yaml` (econ section), and read where the World builds
   its model (`world/engines/econ.py`, `_ensure_model`). Comment it `# A-EC-G5 (T-0091)` as the files do.
4. Keep the stock-flow and SAM checks consistent. If the fiscal or external accounts were planned on the old output and
   a check fails, say so in the report rather than loosening a check.
5. Tests in `sim/tests/test_t0091_harvests_gdp.py`:
   - with `realised_from` 9999 the annual state is identical to today's (same GDP and growth to 1e-9);
   - a synthetic realised year with the rice sector 10% above plan raises real growth by about the rice sector's GDP
     share x 10% (a tolerance you justify), and leaves the non-crop sectors' volumes unchanged;
   - a year before `realised_from` is unchanged even with a realised dict.

## Done when
- The three tests pass, and the full suite has no new failures. Two known old failures may appear:
  `test_calendar.py::test_eligibility_follows_memberships`, and `test_world_elections::test_reports_written`
  (intermittent).
- The report states what `realised` holds, the formula used, and the size of the effect for a +10% rice harvest.

## Checks to run
- From `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests/test_t0091_harvests_gdp.py -q | tail -5`
- Full suite from `sim/`: `C:\Users\anant\OneDrive\Documents\Claude\kerala-alt-history\.venv\Scripts\python.exe -m pytest tests -q -n auto --dist loadgroup | tail -15`
- Do **not** run `python -m kerala_sim.world run`, `approve`, `kickoff`, or any command that writes to `sim/runs/`.

## Context to read first
- `AGENTS.md` (your rules); `sim/ENGINES.md` rows A-EC-G3, A-EC-G4 and A-EC-G5.

## Review
<!-- Claude fills this in: merged / rejected and why -->
