status: reviewed
runner: Sonnet session phaseb-builder (collab/PHASE-B-RUNBOOK.md)
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 2 (D8 B-3; `sim/design/D11-build-phase-B.md`)
depends: T-0050 merged; research R-B-H (verify R-H1, malaria and NMCP, cholera and smallpox). If R-B-H is not
merged, use only R-H1 rows, flagged weak, and list each one used.
review: sim-validator (Opus) after Claude's review

# T-0054: Health v1: diseases by division, the malaria stock model, programmes, mortality to demography

## Read this first
- The working rules of T-0035 apply: follow the spec literally, work only in the worktree, use the interpreter, write
  `BLOCKED:` when stuck. Commit after each numbered item.
- Read `sim/design/D11-build-phase-B.md` §2, rules R1–R8.
  - `health` is a **new** engine: `shadow` with `condition: true` in 1949–51, `native` from 1952-01.
  - It owns epidemics from 1952. The hazards catalogue's `epidemic` draw stops there (item 5).
- **Canon parity P′ must hold.** Demography stays shadow in 1949–51, and nothing canon-facing reads health before
  1952.
- **Never invent a real figure.** Rates, case-fatality ratios and programme effects come from R-H1 or R-B-H with their
  tags, or are `weak` assumptions with the reason.
- Last commit message: `T-0054: health v1`.

## Scope
- `sim/kerala_sim/world/kits/disease.py` (new)
- `sim/kerala_sim/world/engines/health.py` (new)
- `sim/kerala_sim/world/engines/demography.py` (the `mort_inputs` intake only, item 4)
- `sim/params/health.yaml` (new)
- `sim/params/demography_v2.yaml` (the `mort_inputs` block)
- `sim/params/hazards.yaml` (the `epidemic` hazard's `native_until: 1951-12` only)
- `sim/kerala_sim/world/engines/hazards.py` (honour `native_until`; nothing else)
- `sim/params/conditioning.yaml` (the health block)
- `sim/params/impacts/health.yaml` (new)
- `sim/params/world_modes.yaml`, `sim/params/engines.yaml`, `sim/params/schema.yaml` (health rows and fields)
- `sim/data/manual/health_1945_1965.csv` (new: the rows used, each with source and tag)
- `sim/backtests/bt_health_ceylon.py` (new)
- `sim/ENGINES.md` (A-HE-*)
- `sim/tests/test_disease_kit.py` (new)
- `sim/tests/test_health.py` (new)
- `sim/tests/test_channels.py` (rows C04, H01)
- `sim/design/interaction_matrix.csv` (`today` of C04, H01 and U04)
- `sim/runs/_ref/phaseB-1952/` (refresh)
- the task status line and `collab/reports/T-0054.md`

## Items
1. **The disease kit** (`kits/disease.py`), pure functions on arrays (division × age band), monthly.
   - **SEIR:** `seir_step(S, E, I, R, beta, sigma, gamma, cfr_by_age, imports)` for cholera and smallpox.
     - Beta is seasonal: a multiplier on the month's rain ratio from `climate.month["by_div"]` (C04, **A-HE-1**).
     - Smallpox has vaccination coverage moving S to R.
   - **Malaria stock model:** prevalence by division moves towards an endemic level, set by the rain-season
     multiplier and by spray coverage (DDT, **A-HE-2**). Deaths come from prevalence × a case-fatality ratio by age.
   - **Other causes:** a residual mortality multiplier by age that falls with health capacity:
     - beds and dispensaries per head, from `development.health` and later T-0058;
     - **A-HE-3**, replacing the CDR cut that development applies to legacy population.
   - **Output:** `mort_mult[div, age]`, the factor on demography's base mortality, plus cases and deaths by disease.
1b. **Demography's arrays saved as arrays** (found in the T-0050 review).
   - A saved World holds demography's channels (`demography.N`, `edu`, `act` and the like) in `world.json` as JSON
     lists: about 7.5 MB in the 1952 reference. `World.save` sends only numpy arrays to npz.
   - Write those channels as numpy arrays, so they save to npz.
   - Test: a saved and reloaded 1952 World gives identical demography arrays, and `world.json` is under 1 MB.
2. **Data** (`data/manual/health_1945_1965.csv`): one row per figure used, with source URL, quote and tag. At least:
   - Ceylon CDR 1945–55 and its malaria deaths;
   - Kerala or Travancore-Cochin CDR and IMR for 1951–61, where known;
   - the start and coverage of malaria control in Travancore-Cochin (R-B-H);
   - smallpox and cholera deaths by year where known.
3. **The health engine** (phase `physical`, before demography).
   - **In 1949–51 (shadow, conditioned):** canon epidemics reach it from the bus as `epidemic_outbreak` (T-0050
     bridge: the hazards' canon outcomes, with disease, division and deaths). For each outbreak it solves a beta
     multiplier so its deaths equal the canon count. That is the offset, logged as `A-CC-health-<year>`. An outbreak
     it cannot reach within the bounds is a clash record.
   - **From 1952:**
     - it runs the kit natively;
     - it emits bus `epidemic_outbreak` when weekly incidence crosses a threshold (**A-HE-4**), and `epidemic_end`
       when it falls back;
     - it writes `health.mort_mult`, `health.cases` and `health.deaths`.
   - **Programmes** (`params/health.yaml` `programmes:`): spray coverage, vaccination coverage and the sanitation
     index by division.
     - **Their 1952 values are the status quo of approved canon.** Search `canon/`, `timeline/1947.md`–`1951.md` and
       `wiki/` for any health programme. Quote each one found.
     - Where canon is silent, use the real Travancore-Cochin level from R-B-H as the analogue, flagged `analogue`.
       Never a made-up value.
     - Later acts change these through the param tree (C-1).
4. **The mortality intake in demography** (H01, and A06 later).
   - `demography_v2.yaml` gets `mort_inputs:`, a list of `{channel, form: multiply, by: [div, age], from: 1952-01,
     assumption}`.
   - From 1952-01, demography multiplies its base mortality by each input's value. Before that it ignores them, so
     the 1949–51 conditioning is unchanged.
   - Add `health.mort_mult` as the first row.
   - **Do not double count.** From 1952 demography no longer applies the CDR cut that development's health projects
     give the legacy path: the health kit's capacity term carries it. Document this in the yaml.
   - Test: with `mort_mult` = 1 everywhere, a native 1952 is identical to the demography of the reference.
5. **Hazards' epidemic ends at 1951-12.** In `hazards.yaml`, the `epidemic` hazard gets `native_until: "1951-12"`.
   - The hazards engine skips a hazard after its `native_until` month: no probability, no draw.
   - This must not shift any other hazard's draw (random streams per hazard). Test on 1952-01..03 against the
     reference: every other hazard's draws are identical.
6. **Backtests** (`backtests/bt_health_ceylon.py`, real mode, no World needed).
   - **Ceylon 1945–55:** with Ceylon's population by age (from `data/manual` if present; otherwise the age shape of
     the Kerala 1951 census, flagged), Ceylon's spray coverage path from the data and the same kit parameters, the CDR
     must fall as the real one did. **Bar:** within ±2.0 points each year, and the 1946–48 fall within ±25%.
   - **Kerala 1951–61:** with real Kerala vital rates (`data/manual/kerala_vital_rates.csv`), the CDR stays within
     ±2.0 points of the real series where it exists.
   - Report both tables. A bar missed is reported with the reason, not tuned silently. Any tuning must be a named
     parameter change in `health.yaml`, listed in the report.
7. **Channel tests.**
   - **C04:** a +30% monsoon rain month raises cholera transmission next month.
   - **H01:** a doubled malaria prevalence raises demography's deaths at ages 0–4 in that division.
   - Set `today` for each that passes. U04's first part (sanitation index into beta) is `partial`.
8. **Refresh the 1952 reference** and report the diff: deaths, CDR, IMR if computed, and population at 1952-12, each
   against the reference, with explanations.

## Done when
- Every item is done.
- The new tests pass, and so do the full suite and P′.
- The two backtests are reported against their bars.
- A native 1952 year runs in at most 60 s.
- The report has:
  - the data rows used;
  - the programmes' 1952 values with their canon quotes or analogue tags;
  - the 1949–51 offsets and clashes;
  - the 1952 diff;
  - every assumption.

## Context
- `research/gemini/R-H1-health-1945-65.md` ([W], to be verified), the R-B-H file when it exists
- `sim/kerala_sim/world/engines/demography.py`, `sim/design/D7-canon-conditioning.md` §3, `sim/design/D3-coupling.md` §4.3
- `collab/reports/T-0043.md` (demography v2 and the Christian clash, which this task does not touch)

## Review
**Claude and `sim-validator` (Opus), 2026-10-25: accepted after one fix round.** 554 tests pass, and P′ and both
parity tests hold. A 1952 run resumed from a mid-year save is now identical to a continuous one (items 1b and 1c, with
three resume bugs fixed). `world.json` is 64 KB.
- **Fixes:**
  1. The malaria share is 0.25 inside an endemic population. The 0.18 had been diluted twice. 0.25 comes from Ceylon's
     zone IMRs and the pyrexia ratio. Sensitivity 0.18 / 0.25 / 0.40.
  2. The import rate is calibrated to the catalogue's effective 0.27 outbreaks a year (over 100 deaths), with public
     health, the H2 drive (A-M50f), the monsoon and food stress kept; native 0.25.
  3. Focus size is lognormal and reproduces the catalogue's median of 250 and 90th percentile of 1,200. Conditioning
     solves size as well as beta.
  4. Canon and tags:
     - the vaccination citation is fixed;
     - Canara's ghats are sprayed (Claude's judgement: canon's "the Ghat taluks" does not exclude them);
     - vaccination is retagged `weak`;
     - Ceylon's 1945 rows have no stated source.
  5. A-HE-7: the base rate already contains the real DDT roll-out.
  6. A non-plain lag dict no longer leaves stray arrays.
- **For the user** (validator): approved canon in 1950 gives the malaria programme about 1.6 CDR points at full effect
  (17.9 with, 18.7 without at half effect, `timeline/1950/_year.md`). The kit, at its central share, gives about 0.4.
  Nothing moves at the status quo. A later decision to stop or extend spraying would show the smaller effect.
- **Open:**
  - NEEDS-DESIGN: no coastal stratum, so the pending H1(b) coastal extension would do nothing.
  - NEEDS-DATA: Kerala vaccination coverage, epidemic deaths by year, and malaria prevalence by taluk.
