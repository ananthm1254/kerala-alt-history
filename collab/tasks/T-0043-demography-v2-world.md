status: open
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A-5b (sim/design/D8-build-phase-A.md)
depends: T-0035, T-0039, T-0040, T-0046 merged. D9 is approved (2026-10-24): the place axis is 80 taluk slots ×
3 settlement classes (rural, town, city). **Claude finalises this spec before dispatch**

# T-0043: Demography v2 in the World, conditioned to canon 1947–51, in shadow (deep simulation A-5b)

## Read this first
- The working rules of T-0035 apply.
- **Hard constraints:**
  - (a) Parity: the engine runs in `shadow` for every year, so no canon engine reads it. `tests/test_parity_1951.py`
    passes.
  - (b) Conditioning never edits output. It solves the named offsets of `sim/design/D7-canon-conditioning.md` §3,
    inside their bounds, and logs them. An offset outside its bounds is a **clash** record, not a clip.
- Commit message: `T-0043: demography v2 in the World (shadow, conditioned)`.

## Scope
- `sim/kerala_sim/world/engines/demography.py` (new; phase `physical`; key `demography`)
- `sim/params/demography_v2.yaml` (new), `sim/params/conditioning.yaml` (new)
- `sim/params/engines.yaml` (one line, `enabled: true`), `sim/params/world_modes.yaml` (`demography` shadow in all
  years until the user promotes it), `sim/params/schema.yaml` (`demography.N`, `demography.edu`, `demography.act`,
  `demography.offsets`, `demography.clashes`)
- `sim/tests/test_world_demography_v2.py` (new)
- the task status line and `collab/reports/T-0043.md`

## Goal
**The engine.** The cohort kit (T-0039) becomes the World's demography engine on the schema's place × age × sex ×
community array, with `pop.edu` and `pop.act` shares (D1 §2.2).

**Canon years.** Over the approved months 1947-08 to 1951-12 it is **conditioned**: monthly fertility and mortality
level offsets per division-year are solved so the population totals equal the approved population path. The path
comes from `population.total` and `population.groups` in the imported or native canon state.

**Native years.** From 1952 it runs natively, still in shadow until the user promotes it.

## Initial state (August 1947)
- **Totals and shares.** Division totals and community shares come from the canon `population.groups` at 1947-08.
- **Age structure.** Single-year ages come from the 1951 census age structure (T-0038, `kerala_census_age.csv`),
  scaled to the 1947 totals (A-DM2-1).
- **Taluk split.** Each division's 2011 taluk shares × community mix are rescaled to the canon division totals
  (A-DM2-2, as A-PO-G1).
- **Settlement split.** Each taluk's 1947 rural/town/city split is back-cast from the 1951 census town populations
  (T-0046), scaled to the canon taluk totals (A-DM2-6). Canon has no urban figures for 1947–51, so the split is new
  detail for the retro-fill amendment (D7).
- **Education.** `pop.edu` comes from the society engine's literacy by division × stratum at 1947. Grades above
  literacy come from Census 1961 ratios (T-0038 CSV) or, if absent, A-DM2-3 placeholders listed in the report.
- **Activity.** `pop.act` comes from the politics electorate's class shares (`politics/electorate.py`) and the
  Census 1961 worker ratio (A-DM2-4).

## Rates
- ASFR and mx by community and division come from the legacy demography engine's 1947–51 rates (its CBR and CDR
  with the community differentials A-D3), mapped onto the standard schedules of T-0039 (A-DM2-5).
- Migration out and in uses the `flows` engine's yearly draws (returns, Hajj, Pakistan), spread by month with the
  A-CO9 age profile.

## Tests
```python
def test_conditioned_totals():   # shadow run 1947-08..1951-12: division totals equal canon each January to 1e-9
def test_offsets_logged():       # every division-year has its offsets and bounds; clashes listed if any
def test_identity():             # population identity closes monthly
def test_native_1952_smoke():    # 1952 native in shadow from the conditioned end-1951 state completes
def test_no_canon_reads_shadow():# parity holds with the engine enabled
```

## Done when
- The tests pass, the full suite passes, and parity passes.
- The report gives the offset ranges and any clashes, with the 1952 CBR, CDR and the first native month's jump
  against December 1951.

## Notes from the T-0039 review (Claude, 2026-10-24; fold into the spec before dispatch)
- The cohort backtest starts from Kerala's 1951 total on 1961 territory (13,549,118, [W] from Wikipedia); find a census primary.
- Pre-1971 fertility is one factor per decade fitted to the census decade CBR (A-CO11). A TFR path falling within the 1960s would fix the 1971 overshoot (+4.4%).
- Migration before 1971 is zero (A-CO10). The 1960s interstate out-migration needs a source.
- After 1971 the simulated CBR runs 1–3 points below SRS with SRS's own ASFR: check the ASFR schedule against the SRS age structure.

## Context
- `sim/design/D1-schema.md` §2, `D7-canon-conditioning.md`
- `sim/kerala_sim/world/kits/cohort.py` (T-0039)
- `sim/kerala_sim/world/engines/population.py`, `society.py`, `flows.py`
- `sim/kerala_sim/engines/demography.py`

## Review
<!-- Claude fills this in -->
