status: draft
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 6 (D8 B-6; `sim/design/D11-build-phase-B.md`)
depends: T-0057 merged (and T-0051 to T-0056)

# T-0059: Politics on channels: monthly economic inputs, handlers in place of `politics_news.yaml`, electorate from `pop.N`

**Draft.** Claude refreshes it against the merged engines before dispatch.

## Goal
Politics today:
- reads econ's annual `politics_inputs`;
- reads news from `effects.news` and `~hazards.outcomes`, sized by `politics_news.yaml` (A-PO-N2);
- builds its own electorate.

From 1952 this task changes that:
- it reads the monthly channels (CPI per quintile, wages, food stress, unemployment);
- it handles bus events by kind, sized in `params/impacts/politics.yaml` (D3 §4.3);
- seat electorates come from `demography.N` by community and age (H05).

Politics is a **rebuilt** engine. The legacy path stays to 1951-12 and a twin runs in 1949–51 (D11 R2). The twin's
conditioning offset is a sentiment wedge per month, so approval equals canon.

## Scope (to be confirmed)
- `world/engines/politics.py`, `world/engines/politics_v2.py` (twin)
- the politics kit modules it calls
- `params/impacts/politics.yaml` (from `politics_news.yaml`, which is kept as the legacy path's file)
- `params/politics.yaml`
- tests and matrix rows H05, E01, L03, S01, PE01

## Items
1. **Monthly economy inputs:**
   - the CPI by quintile (T-0056);
   - wages and settlements (T-0057);
   - food stress (T-0053);
   - unemployment from econ (L03: finally passed to the jobs grievance; T-0044 found it never was).
2. **Handlers:**
   - every bus kind that `politics_news.yaml` sizes today, moved to `impacts/politics.yaml` with the same sizes;
   - then `epidemic_outbreak`, `flood`, `bank_failed`, `load_shedding` and `wage_settlement`, as new rows with
     weak sizes.
3. **Electorate from demography** (H05): adults by community and seat (seat weights from the taluk crosswalk). The
   jump at 1952-01 from politics' own electorate is reported.
4. **E01:** literacy and schooling from `demography.edu` instead of legacy society.
5. **S01, PE01:** caste agitations and notable deaths as bus events (`movement_emerged`, `notable_death`), emitted by
   society and people through the T-0050 bridge.
6. Tests:
   - the channel tests;
   - the 1949–51 twin reproduces canon approval by its wedge;
   - P′;
   - the 1952 diff. Approval and intention will move: explain each.

## Done when
- The rows pass, and so do P′ and the full suite.
- Loop 1 and loop 4 show in a single 1952 run: a rain shock moves approval through food and CPI, and a budget change
  moves approval through capacity and literacy. These are traced in the report.

## Refresh before dispatch
- List every news key in `politics_news.yaml` and map each one to a bus kind.
- Confirm the seat weights' source.

## Review
<!-- Claude fills this in -->
