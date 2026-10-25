status: reviewed
runner: Sonnet session phaseb-builder (collab/PHASE-B-RUNBOOK.md)
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 2 (D8 B-12, econ part; `sim/design/D11-build-phase-B.md`)
depends: T-0050 merged (bus, v2 switch, P′ test, 1952 reference)

# T-0051: econ_m native from 1952: input registry, flows by sector, plan order, plan on load, labour from demography

## Read this first
- The working rules of T-0035 apply: follow the spec literally, work only in the worktree, use the interpreter, write
  `BLOCKED:` when stuck. Commit after each numbered item.
- Read `sim/design/D11-build-phase-B.md` §2 (rules R1–R8), `sim/design/D2-ledger.md` §6 and the validator findings F4,
  F5 and F6 in `collab/reviews/validator-T-0041-T-0045.md`.
- **Two hard constraints:**
  1. **Canon parity P′:** 1947–51 do not move. `test_parity_1951.py`, `test_phaseA_1949_51.py` and
     `test_canon_parity_B.py` pass.
  2. **The plan/close identity:** `tests/test_econ_plan_close.py::test_advance_matches_pre_refactor_fixture` passes.
     With no inputs and flat profiles, plan + 12 months + close equals `advance()` to 1e-9.
- So every change that moves econ's numbers is behind `World.v2("econ", label)` / `World.v2("econ_m", label)`, from
  1952-01. Before that month the legacy path runs unchanged.
- Report 1952 against the reference (`world diff --ref 1952`, D11 R3). Explain every canon-facing indicator that moves
  by more than 1%.
- Last commit message: `T-0051: econ_m native from 1952`.

## Scope
- `sim/kerala_sim/econ/monthly.py`
- `sim/kerala_sim/econ/pipeline.py`
- `sim/kerala_sim/world/engines/econ.py`
- `sim/kerala_sim/world/engines/econ_m.py`
- `sim/kerala_sim/world/engines/econ_plan.py` (new)
- `sim/params/econ_monthly.yaml`
- `sim/params/engine_versions.yaml` (rows for `econ`, `econ_m`, `econ_plan`)
- `sim/params/world_modes.yaml` (the econ_m row: shadow to 1951, native from 1952; `econ_plan` rows)
- `sim/params/engines.yaml` (the `econ_plan` row)
- `sim/params/schema.yaml` (new fields `econ_m.inputs_applied`, `econ_m.sector_month`)
- `sim/params/impacts/econ_m.yaml` (new; empty registry with the format documented)
- `sim/ENGINES.md` (A-EM3, A-EM4)
- `sim/tests/test_econ_plan_close.py`
- `sim/tests/test_econ_m_native.py` (new)
- `sim/tests/test_channels.py` (the H03 row)
- `sim/design/interaction_matrix.csv` (the H03 row's `today` only)
- `sim/runs/_ref/phaseB-1952/` (refresh at the end)
- the task status line and `collab/reports/T-0051.md`

## Items
1. **The plan made on load (finding 1 of T-0049).**
   - `econ.plan` is not plain, so `World.save` drops it, and a reloaded World has no plan until the next January.
   - On `load`, if the saved tick is inside year y and the plan of y is missing, econ re-plans y from its saved state
     by the same call it makes in January.
   - Test: reload the approved 1950 World. econ_m is active in 1951-03, and its 1951-03..12 posts equal those of a
     continuous run (T-0049 Part 2 extended to 1951-12, or a toy).
   - econ_m is shadow in 1951, so P′ is not affected. Check it anyway.
2. **The plan before the market phase (F5).**
   - From 1952-01, a new engine `econ_plan` (phase `decide`, cadence January) makes the year's plan. It reads only
     lagged state (`~development.ledger`, `~econ.year`).
   - The legacy `econ` keeps its January plan call for years before 1952, and skips it from 1952.
   - `Plan` raises `PlanError` if the previous year was not closed.
   - January is posted from 1952.
   - `realised` sums only the posted months.
   - Tests:
     - 1952-01 has econ_m posts;
     - planning twice without a close raises;
     - `realised` equals the sum of the posted months exactly.
3. **Flows by sector and by budget release (F4).**
   - From 1952:
     - wages are `Σ over private sectors of beta × va × u`, per sector and month;
     - indirect and direct taxes follow their bases in `econ_fiscal.yaml`: indirect on the value of the taxed
       sectors, direct on household income;
     - government purchases, public wages and transfers follow a budget release profile in `econ_monthly.yaml`.
       **A-EM3** (weak): the profile is flat until D5 §5's budget agent exists.
   - The sector month goes to `econ_m.sector_month`.
   - Posts carry `"sector": <name>` where they are by sector.
   - Tests:
     - the validator's probe: a 50% labour-day cut in public administration in one month leaves private wages
       unchanged, and the cashew cut gives that sector's share;
     - government purchases do not follow the rice harvest;
     - the year total per flow is unchanged with flat inputs (the fixture test).
4. **The input registry** (`econ_monthly.yaml` `inputs:` and `params/impacts/econ_m.yaml`). This is what later tasks
   use instead of editing `econ_m.py`.
   - **Channel inputs:** `{name, multiplier: power|labour_days|damage|demand, channel: <path>, lag: 0|1, sectors:
     [...], form: <name of a function in monthly.py>, params: {...}, assumption: <id>}`. econ_m reads them through
     `world.get` and adds them to `reads` from the file at init.
   - **Event inputs:** `params/impacts/econ_m.yaml`, keyed by event kind (D3 §4.3), for example:

     ```yaml
     strike: {multiplier: labour_days, sectors_from: sector, form: persons_days,
              params: {days_per_month: 25}, assumption: A-EM4}
     ```

     econ_m's `handles` come from the file's keys. `handle` accumulates the month's multipliers, which the month's
     step uses: next month for events from later phases, per the dispatch rule.
   - With both files empty, output equals today's.
   - `econ_m.inputs_applied` records, per month, each input's value by sector.
   - **A-EM4** (weak): persons × days / (employment × 25 working days).
   - Tests:
     - a toy channel input `power` at 0.9 for one sector cuts that sector's month output by 10% and nothing else;
     - a toy bus `strike` reaches `labour_days`;
     - the empty registry equals today's output.
5. **Ship one real input: the bus `strike` from hazards.**
   - Add the `strike` row to `impacts/econ_m.yaml`, so that from 1952 the hazards' strikes (T-0050 bridge) cut
     labour days in their sector.
   - Map the hazard's `sector` labels ("coir (Alappuzha)" and so on) to econ sectors in the same file.
   - Employment by sector is econ's labour allocation for the year.
   - This makes matrix row L01 partial in the World (the full L01 is T-0055). Leave L01's `today` text as is, but name
     the change in the report.
6. **Export duty deducted (F6), from 1952.** econ deducts the windfall export duty (from `commodities.month`) from
   the incomes of the plantation and coir sectors. Test against a toy duty.
7. **Labour supply from demography (H03), from 1952.**
   - econ's working-age population comes from `demography.act` and `demography.N` (native from 1952, D11 §5) instead
     of its own path (A-EC43).
   - Literacy comes from `demography.edu` (E02 stays as it is).
   - At 1952-01, report the jump between econ's own 1951 path and demography's figure.
   - Add the H03 channel test, and mark H03 `exists` if it passes.
   - **If demography is still `shadow` in 1952 when you start,** add the 1952 `native` row for demography in
     `world_modes.yaml`. D7 §5, approved, sets native from 1952-01. Say so in the report.
8. **The rice profile (F12).** The `rice_food` sector's seasonal profile applies only to its paddy share, with the
   rest flat. Take the paddy share from econ's sector composition, or **A-EM2b** (weak) if econ has none. No month's
   output value falls to 0.
9. **Refresh the 1952 reference** at the end, on this branch, and report the diff against the old one:
   - the indicators that moved;
   - why each one moved.

## Done when
- Every item is done.
- The new tests pass, and so do the full suite, P′ and the fixture test.
- A native 1952 year runs in at most 60 s.
- `world check --coupling` reports no more unread channels than before.
- The report has:
  - the 1952 diff with explanations;
  - the labour-supply jump at handover;
  - the input registry format;
  - every assumption added.

## Context
- `collab/reviews/validator-T-0041-T-0045.md` (F4, F5, F6, F12), `collab/reports/T-0045.md`, `collab/reports/T-0048.md`, `collab/reports/T-0049.md`
- `sim/design/D2-ledger.md` §6, `sim/design/D3-coupling.md` §4.3, `sim/design/D7-canon-conditioning.md` §5

## Review
**Claude, 2026-10-25: accepted after three fix rounds.** 511 tests pass, and P′ and both parity tests hold. econ_m is
native from 1952: it plans before the market phase (`econ_plan`), posts flows by sector, has an input registry, and
posts exports and remittances. The ledger's reserves now stay at Rs 49 crore through 1952.
- **Fixes:**
  1. Demography's 1952-01 anchor was canon's 1 January 1951 population (17.556 m). It is now the end-1951 state,
     18.022 m on 1 January 1952; test `test_demography_anchor_is_the_end_1951_population`.
  2. Two files had lost their line endings; restored.
  3. Literacy: econ's level is frozen at the handover, and only demography's change moves it (no definitional jump,
     no double trend); tests `test_no_literacy_jump_at_the_handover` and `test_literacy_moves_by_demographys_change_only`.
  4. The Rs 2 lakh Development Fund debt-service line had dropped out of the July 1952 budget: lagged reads fail on a
     loaded World. `_ledger_read` falls back to the held value.
- **Accepted:**
  - A-EC43b. `demography.act` cannot give a participation rate, so participation and unemployment go to T-0057.
  - Indicators at the December close: politics reads the previous year's economy until T-0059.
  - The T-0052 reserves-indicator fix (`sub="main"`).
- **Found, for T-0054:** `World.lag` is not saved, so any lagged read after a load is missing. A resumed run is not
  identical to a continuous one.
- **1952 diff:** `econ_gdp_crore` -0.4% (population alone), budget -0.4%. Nothing else canon-facing moves over 1%.
