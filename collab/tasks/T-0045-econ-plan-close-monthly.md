status: reviewed
runner: cli
model: gemini-3.8-flash-high   <!-- Sonnet only if Gemini fails review (agy usage limits, 2026-10-24) -->
created: 2026-10-24 by Claude
phase: A-7 (sim/design/D8-build-phase-A.md)
depends: T-0040 and T-0041 merged (both 2026-10-24). Finalised by Claude against the merged code, 2026-10-24; a
`sim-validator` review follows the merge

# T-0045: Econ split into plan and close, with the monthly block `econ_m` (deep simulation A-7)

## Read this first
- The working rules of T-0035 apply.
- **Hard constraints:**
  - (a) **Annual parity.** With no monthly shocks and flat seasonality, `plan(y)` + 12 × `econ_m` + `close(y)`
    reproduces `Model.advance()` for every year 1949–1960 (sovereign mode, the approved seeds) to 1e-9 relative on
    every EconState field.
  - (b) **World parity.** `econ_m` is `enabled: true` but in `shadow` in every year, until Claude promotes it in
    phase B. `tests/test_parity_1951.py` passes.
- Commit message: `T-0045: econ plan/close and the monthly block`.

## Scope
- `sim/kerala_sim/econ/pipeline.py` (`Model.plan`, `Model.close`; `advance` becomes plan + flat months + close)
- `sim/kerala_sim/econ/monthly.py` (new: the arithmetic of the monthly block, pure functions)
- `sim/kerala_sim/world/engines/econ_m.py` (new; phase `market`; key `econ_m`)
- `sim/kerala_sim/world/engines/econ.py` (call plan at January and close at December when `econ_m` is native;
  otherwise as today)
- `sim/params/econ_monthly.yaml` (new: seasonal profiles by sector, all flat at first except the crop sectors, which
  come from the agriculture calendar; A-EM1 smoothing)
- `sim/params/engines.yaml`, `world_modes.yaml`, `schema.yaml` (lines for `econ_m`)
- `sim/tests/test_econ_plan_close.py` (new)
- the task status line and `collab/reports/T-0045.md`

## Goal
Build `sim/design/D2-ledger.md` §6:
- **plan** at January: capacity, trend prices, the expected budget;
- **twelve monthly steps**:
  - utilisation = seasonal × power × labour days × damage × demand;
  - output = Y*/12 × utilisation;
  - incomes and spending are posted to the ledger;
  - prices: tradables from border prices, non-tradables from demand over capacity;
  - imports close the goods market;
- **close** at December: the year's SAM and stock-flow checks from the realised months, then factor movement and
  investment for next year.

All the multipliers are 1.0 in this task (no events feed them yet). Phase B tasks wire them.

## Posting to the ledger (the merged T-0041 conventions)
- A post is a dict with `kind`, `frm`, `to`, `amount_lakh` (Rs lakh). These are optional:
  - `sub` (`{"frm_sub", "to_sub"}`);
  - `instrument` (one of `world/ledger.py` `INSTRUMENTS`) for a financial flow; with none it is a current flow;
  - `direction` (`transfer` | `increase` | `decrease`);
  - `"capital": True` for a capital transfer;
  - `ref`.

  The runner adds `engine`. Declare every kind prefix in the engine's `posts` (prefix match), or the runner raises
  `PostError`.
- Institutions are `hh`, `firm`, `se`, `coop`, `bank`, `rbk`, `gov`, `row`.
- Kinds for `econ_m`: `wage:` (firm or se to hh), `tax:` (hh, firm or se to gov), `gov_purchase:` (gov to firm),
  `transfer:` (gov to hh), `import:` and `export:` (with row), `profit:` (firm to hh). These are current flows. Post the
  money leg only if its amount is in `econ_m`'s own month output. Otherwise list it as `MISSING-FLOW` in the report,
  as T-0041 did. Never invent a leg to close I-3.
- **While `econ_m` is in shadow, its posts never reach the ledger**: the runner keeps shadow posts in
  `record["shadow"]["econ_m"]["posts"]`. So test the posts on that record. The ledger's books and parity are
  untouched.
- Do not double-post. `development`, `commodities`, `money` and `agriculture` already post their own flows (project
  spending, duty, notes, food imports). `econ_m` posts only the sector incomes and spending those engines do not
  cover. List the boundary in the report.

## Tests
```python
def test_plan_close_equals_advance():   # constraint (a), 1949-1960
def test_month_sums_equal_year():       # invariant I-6: sum of 12 months of output, incomes, taxes == close's year
def test_utilisation_cut():             # a 10% labour-day cut in one sector-month lowers that month's output by 10%
                                        # and the year's by about 10/12% (shape test, not canon)
def test_shadow_parity():               # constraint (b)
def test_shadow_posts():                # econ_m's posts are in the shadow record, use declared kinds, and leave the
                                        # ledger engine's balances unchanged
```

## Done when
- The tests pass, the full suite passes, the parity tests pass, and `backtests/run_all.py` econ results are
  unchanged (attach the before and after counts).

## Context
- `sim/design/D2-ledger.md` §6
- `sim/kerala_sim/econ/pipeline.py` (`Model.advance`), `production.py`, `fiscal.py`, `external.py`, `accounts.py`
- `sim/kerala_sim/econ/STATUS.md`
- `sim/kerala_sim/world/engines/econ.py`

## Review
**Claude, 2026-10-24: accepted.** Built by a Sonnet session while agy's quota was out.
- **Annual parity.** `advance()` is now plan + 12 flat months + close.
  - The task's own test compares `advance()` with that same path, so it is nearly circular.
  - Claude therefore added `tests/fixtures/econ_advance_1949_1960.npz`: all 624 numeric EconState arrays for
    1949–1960 from the pre-refactor code (main at 16218bd).
  - `test_advance_matches_pre_refactor_fixture` matches them all to 1e-9.
- **Other checks.**
  - The econ backtest output is byte-identical before and after (16 of 24 pass).
  - Full suite: 411 pass.
- **For phase B:**
  - `econ_m` runs in phase `market`, before `econ` plans in phase `public`, so a World year posts only 11 months:
    plan before the market phase.
  - The native `econ_m` path is untested.
  - `backtests/run_all.py` rewrites tracked parameter files when run; fix it, or run it from a scratch copy.
  - The posting boundary (budget purchases against Development Fund spending; budget indirect tax against
    stabilisation duty) is assumed disjoint and not verified.
  - The MISSING-FLOW list is in the report.
- **A sim-validator review follows.**
