status: done
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A-5a (sim/design/D8-build-phase-A.md)
depends: T-0038 merged (2026-10-24); independent of the World core tasks

# T-0039: K5 cohort kit and its real-Kerala backtest 1951–2011 (deep simulation A-5a)

## Read this first: how to work on this task
- **Follow this file literally.** Names, signatures and test names are fixed. If something is wrong or impossible,
  write `BLOCKED: <reason>` as the first line of your report. Do not design around a problem.
- **Where you are.** Worktree `C:\Users\anant\kerala-agy\wt\T-0039`, branch `agy/T-0039`. **Never touch
  `C:\Users\anant\OneDrive\...`.** Python as in T-0035.
- **Before you start** run the full suite and write the count in the report.
- **Read-only:** everything not in Scope, including the T-0038 CSVs in `sim/data/manual/`.
- **Don't fudge.** The backtest's pass bars are fixed below. A failure is reported with numbers, not tuned away.
  The only free choices are the assumptions listed in section 4; register each one in the module docstring.
- Commit message: `T-0039: K5 cohort kit and real-Kerala backtest`.

## Scope (the only files you may create or change)
- `sim/kerala_sim/world/kits/cohort.py` (new)
- `sim/backtests/bt_cohort.py` (new)
- `sim/backtests/REPORT_cohort.md` (new, written by the backtest)
- `sim/tests/test_cohort.py` (new)
- the task status line and `collab/reports/T-0039.md`

## Goal
**The array.** The deep simulation keeps the population as one array (`sim/design/D1-schema.md` §2.1): places ×
single-year age (0–99, 100+) × sex × community.

**What the kit does.** It steps that array monthly: deaths, births, migration out and in, and ageing. The
population identity must close exactly.

**The place axis is generic** (P places). The World will use the 80 taluk slots, or 80 × rural/urban if the
urban addendum is approved. So the kit must not assume P = 80.

## What to build: `sim/kerala_sim/world/kits/cohort.py`
```python
A = 101                      # ages 0..99, 100+
FERTILE = (15, 50)           # ASFR ages 15..49 in seven 5-year groups
MALE_SHARE_AT_BIRTH = 1.05 / 2.05    # A-CO1

@dataclass
class Rates:
    asfr: np.ndarray          # (P, 7, C) births per woman per year, 5-year groups 15-19 .. 45-49
    mx: np.ndarray            # (P, A, 2, C) central death rate per year (sex axis: 0 female, 1 male)
    male_share_birth: float = MALE_SHARE_AT_BIRTH

@dataclass
class MonthOut:
    births: np.ndarray        # (P, 2, C)
    deaths: np.ndarray        # (P, A, 2, C)
    out: np.ndarray           # (P, A, 2, C) persons leaving (emigration or moves out)
    inn: np.ndarray           # (P, A, 2, C) persons arriving

class Cohort:
    def __init__(self, N: np.ndarray): ...      # (P, A, 2, C) float64, copied; ValueError on bad shape or negatives
    N: np.ndarray
    def step_month(self, rates: Rates, mort_mult: np.ndarray | float = 1.0, fert_mult: np.ndarray | float = 1.0,
                   out_rate: np.ndarray | None = None, inn: np.ndarray | None = None) -> MonthOut:
        """One month, in this order (A-CO2):
        1. deaths = N * (1 - exp(-mx * mort_mult / 12));  N -= deaths
        2. births = sum over the seven 5-year groups of women in the group * asfr * fert_mult / 12, split by
           male_share_birth into age 0 by sex; N[:, 0] += births
        3. out = N * (1 - exp(-out_rate / 12)) if out_rate is given (annual rates, shape (P, A, 2, C) or
           broadcastable); N -= out
        4. N += inn if given (persons, shape (P, A, 2, C))
        5. ageing: a fraction 1/12 of each age 0..98 moves to the next age; of age 99, 1/12 moves into 100+;
           100+ keeps its people (A-CO3: uniform ages within a year)
        mort_mult and fert_mult broadcast against mx and asfr. Returns MonthOut. Raises ValueError if any N < -1e-9
        after a step (then clips tiny negatives to 0)."""
    def total(self) -> float
    def by_group(self) -> np.ndarray                    # (P, 21, 2, C), via 5-year groups (0-4 .. 95-99, 100+)
    def share_0_14(self) -> float
    def to_plain(self) -> dict ; @classmethod from_plain(cls, d) -> "Cohort"

def asfr_from_tfr(tfr: float, shape: np.ndarray) -> np.ndarray:
    """Scale a 7-group schedule `shape` (any positive numbers) so that 5 * sum(asfr) == tfr."""
def mx_from_e0(e0: float, sex: int, standard: np.ndarray) -> np.ndarray:
    """A-CO4: scale a standard mx schedule (A,) by one factor so the period life expectancy at birth equals e0
    (bisection on the factor; life table with a0 = 0.3 for age 0, 0.5 elsewhere, open interval 100+ at 1/mx)."""
def life_expectancy(mx: np.ndarray) -> float           # the life table used by mx_from_e0
```

**Identity test.** Over any month:
`N_after.sum() == N_before.sum() - deaths.sum() + births.sum() - out.sum() + inn.sum()`, to 1e-9 relative.

## The backtest: `sim/backtests/bt_cohort.py`
**Setup.**
- **Start.** Kerala, 1 March 1951, from `kerala_census_age.csv` (5-year groups split evenly into single years,
  A-CO5). P = 1 and C = 1: the backtest tests the mechanics and rates, not communities.
- **Rates by year.**
  - ASFR: from `kerala_vital_rates.csv` where given. Otherwise from TFR via `asfr_from_tfr`, with the nearest
    given ASFR schedule as the shape (A-CO6).
  - mx: from ASDR where given. Otherwise from e0 via `mx_from_e0`, with the nearest given ASDR schedule as the
    standard (A-CO7).
  - Linear interpolation between years. Before the first given year, hold the earliest values (A-CO8).
- **Migration.** Net emigration from the Kerala Migration Survey stock in `sim/data/manual/econ_kerala_migration_survey.csv`:
  - the change in the emigrant stock between survey years, spread evenly by month;
  - an age profile of 70% aged 20–34 and 30% aged 35–49, male share 0.85 (A-CO9, weak; documented as such);
  - zero before 1971 (A-CO10).
- **Run.** Monthly from 1951-03 to 2011-03.

**What the T-0038 data give** (reviewed 2026-10-24; labels are lower case, sex `t`/`m`/`f`, `e0` for life
expectancy):
- 1951 ages are the census's 10% sample in ten-year groups. Use the shape scaled to the 1951 total (Travancore-Cochin
  + Malabar), split evenly into single years (A-CO5).
- 1961 groups are `[W]`; use only the 1961 total and skip the 1961 0–14 bar.
- 2011 has no age rows. The 2011 total target is the sum of `pop2011` over the 63 Kerala-district taluks in
  `sim/data/politics/geography/taluks_base.csv` (districts 588–601); skip the 2011 0–14 bar.
- SRS rates: CBR, CDR, IMR and TFR yearly 1971–2011; ASFR and ASDR as given; pre-SRS decade CBR and CDR.

**Report** to `REPORT_cohort.md`:
- the total population and the 0–14 share at every census year (1961 … 2011), against the census;
- the error of each;
- a PASS or FAIL per bar:
  - **B1**: total within 3% at every census;
  - **B2**: 0–14 share within 2 points at every census;
- the sensitivity with migration off;
- the list of assumptions used.

## `sim/tests/test_cohort.py`
```python
def test_identity_closes():          # random N (P=3, C=2), random rates, out and inn: the identity to 1e-9, 24 months
def test_ageing_moves_everyone():    # no deaths, births or migration: after 12 months the age-0 cohort sits in age 1
                                     # (within 1e-12 of the original total of age 0 spread as the uniform rule implies)
def test_zero_rates_stationary_total()  # mx=0, asfr=0: total constant
def test_asfr_from_tfr():            # 5 * sum == tfr
def test_mx_from_e0():               # life_expectancy(mx_from_e0(60, 0, std)) within 0.01 of 60
def test_broadcast_mults():          # mort_mult of shape (P,1,1,1) works; place 0 with mult 2 has more deaths
def test_plain_roundtrip()
def test_backtest_runs():            # bt_cohort.run(quick=True) (1951-1961 only) returns a dict with B1/B2 keys
```

## Done when
- The tests pass, and the full suite passes with the new tests.
- `python backtests/bt_cohort.py` writes `REPORT_cohort.md` with B1 and B2 stated honestly (a FAIL is acceptable;
  report it).
- The run takes under 60 seconds.

## Checks to run (from `sim`)
- `python -m pytest -q tests/test_cohort.py`
- `python backtests/bt_cohort.py`
- `python -m pytest -q`

## Context to read first
- `sim/design/D1-schema.md` §2
- `sim/kerala_sim/engines/demography.py` (the old annual model, for style only)
- `sim/backtests/bt_demography.py` (report style)
- The three T-0038 CSVs and `research/real-kerala-vital-rates-1951-2011.md`

## Review
**Claude, 2026-10-24: accepted with corrections.** 0.63 M tokens.
- **The kit** (`kits/cohort.py`) is as specified. The identity closes to 1e-14, the eight tests pass, and the full
  suite passed (377).
- **The backtest's failures were mostly my spec's errors.** A year-by-year check of the simulated CBR and CDR
  against SRS found two problems, both in the spec, not in the kit:
  - **Start total.** The spec said to scale 1951 to the Travancore-Cochin + Malabar total (14.04 M). That includes
    the taluks that went to Madras in 1956 and leaves out Kasaragod. Kerala on its 1961 territory had 13,549,118
    in 1951 (Wikipedia, [W]; consistent with the census 1961 growth of 24.76%). The run started 3.6% high, and
    the good 1961 match hid a 1951–61 growth of 20% against the real 24.8%.
  - **Fertility before 1971.** It was held at the 1971 schedule (TFR 4.1), which gave a 1950s CBR near 34 against
    the census decade estimate of 38.9. That left too few women of childbearing age after 1971, so the CBR stayed
    about 3 points below SRS through 2010, and the emigration series took the blame.
- **Corrections in `bt_cohort.py`** (logged assumptions, no output tuning):
  - A-CO5 now scales the 1951 shape to 13,549,118.
  - New A-CO11: one fertility factor per pre-1971 decade, set so the decade CBR equals the census estimate
    (factors 1.163 and 1.210).
  - The report now has a CBR/CDR-against-SRS table; the hard-coded failure narrative is gone.
- **Result.** Totals are within 3% at 1961, 1981, 1991, 2001 and 2011 (2011: −0.8%).
  - **1971 fails at +4.4%.** The flat 1960s CBR (35.7 in 1970, against SRS 31.1 in 1971) and zero migration before
    1971 (A-CO10) overshoot; Kerala lost people to other states in the 1960s.
  - **0–14 fails at 2001 by 2.2 points.**
  - **The post-1971 CBR is still 1–3 points below SRS** with SRS's own ASFR. Either the SRS sample's age structure
    differs from the census's, or the ASFR schedule needs checking. This is open for T-0043.
- **For T-0043:** a census primary for the 1951 total on 1961 territory; 1960s interstate migration; a TFR path
  that falls within the 1960s, not flat by decade.
