status: reviewed
runner: Sonnet session phaseb-builder (collab/PHASE-B-RUNBOOK.md)
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 1 (D8 B-12, ledger part; `sim/design/D11-build-phase-B.md`)
depends: gate A (T-0049); runs alongside T-0050 (disjoint Scope)

# T-0052: The money legs that close I-3; one owner per stock; I-5 and I-6 in World code

## Read this first
- The working rules of T-0035 apply: follow the spec literally, work only in the worktree, use the interpreter, write
  `BLOCKED:` when stuck. Commit after each numbered item.
- Read `sim/design/D11-build-phase-B.md` §2 (rules R1–R8) and `sim/design/D2-ledger.md` §3–5.
- **Hard constraint: no engine's indicator changes in any year.**
  - This task changes ledger posts, the ledger and checks only.
  - `tests/test_parity_1951.py`, `tests/test_phaseA_1949_51.py` and the econ fixture test must pass.
  - So must `tests/test_canon_parity_B.py`, if T-0050 has merged first.
  - Anything that would change an engine's output is written in the report as `PHASE-B: <what>`.
- Last commit message: `T-0052: money legs, stock owners, I-5 and I-6 in World code`.

## Why
- On the 1951 replay path the summed absolute I-3 gap is about 7,140 lakh over ten months (T-0049 report, finding
  2).
- I-3 says stocks follow flows. Every gap is a current flow posted without its financial leg:
  - the rice import, gov to row;
  - the export duty, firm to gov;
  - the wages, taxes, purchases and transfers of econ_m;
  - the Development Fund legs, which show in bank and rbk.
- Engines also disagree on the same stock (validator F8): money has RBK notes and reserves at Rs 49.0 crore, econ has
  20.62 crore.

## Scope
- `sim/kerala_sim/world/ledger.py`
- `sim/kerala_sim/world/engines/ledger.py`
- `sim/kerala_sim/world/kits/development.py` (`interest_due` rebuild on load only)
- `sim/kerala_sim/world/engines/development.py` (load only)
- `sim/kerala_sim/world/engines/agriculture.py` (the import post's amount only, item 4)
- `sim/params/ledger_legs.yaml` (new)
- `sim/params/stock_owners.yaml` (new)
- `sim/params/ledger_opening.yaml` (labels and comments only)
- `sim/ENGINES.md` (A-LD2, A-LD3, A-FB4 note)
- `sim/tests/test_world_ledger.py`
- `sim/tests/test_ledger_legs.py` (new)
- the task status line and `collab/reports/T-0052.md`

## Items
1. **Leg rules** (`params/ledger_legs.yaml`).
   - One row per current-flow kind prefix that engines post today:
     - `import`;
     - `tax:export_duty`;
     - `wage:private`, `wage:public`;
     - `tax:direct`, `tax:indirect`;
     - `gov_purchase:`;
     - `transfer:`;
     - `interest:`;
     - `aid_grant`.
   - Each row gives the payment instrument for the payer and for the payee, and the sub-accounts. For example:

     | Kind | Pays from | Paid into | Note |
     |---|---|---|---|
     | `import` (gov to row) | gov deposits at rbk | rbk `reserves` fall | paid in foreign exchange |
     | `tax:export_duty` (firm to gov) | firm deposits | gov deposits | |
     | `wage:private` (firm to hh) | firm deposits | hh currency and hh deposits | split by A-LD2 |

   - **A-LD2** (weak): households take the currency and deposits split from the Indian scheduled banks' figures in
     `research/gemini/R-B1-banking-1948-56.md`. Use the four [S] rows (Dec 1950, Mar 1951) against currency with the
     public 1950-51. Cite the rows and state the ratio. India stands in for Travancore-Cochin, as A-LD1 does.
   - A kind with no row is reported by `world check` as `MISSING-LEG`, not guessed.
2. **Apply the legs in the ledger.**
   - At close, `Ledger.apply` adds the financial legs of each current post from the rules.
   - Each leg is tagged `"leg_of": <kind>` and kept in the month's posts record.
   - Engines do not post legs themselves. Remove any leg an engine already posts that would double, and list each
     removal.
   - A leg that would drive a stock negative is still posted, and appears in `negative_stocks` (warning).
   - Tests (`test_ledger_legs.py`):
     - one test per rule: a current post with its leg gives an I-3 gap of 0 for both institutions;
     - an unknown kind gives `MISSING-LEG`;
     - I-1 and I-2 still hold.
3. **The I-3 bar.**
   - On the 1951-03..12 replay path (as `backtests/bt_phaseA_1949_51.py` Part 1 runs it), the summed absolute I-3 gap
     must fall from about 7,140 to below 5% of that.
   - Measure it before and after on the same commit base and report both.
   - Any remaining gap is listed by kind and month, with the reason.
   - Add a test that asserts the bar on 1951-03..05.
4. **A-FB4 indexed to the rice price.** The import post's amount is `imports_t × landed cost`. The landed cost moves
   with the drivers' rice price index from the 1948 benchmark (`params/econ_benchmark_1948.yaml`) instead of
   staying fixed. This changes the post amount only, not agriculture's indicators. Test on 1951-03..05.
5. **One owner per stock** (`params/stock_owners.yaml`).
   - One owner engine per stock: RBK notes, RBK reserves, gov domestic debt, gov external debt, the stabilisation
     fund, the Development Fund accounts, the rice stock. Proposed owners:
     - notes and reserves: `money`;
     - debt: `econ` (domestic) and `development` (external, the kit's loans);
     - the funds: `commodities` and `development`;
     - rice: `agriculture`.
   - The ledger's opening and its checks read each stock from its owner only.
   - Where another engine holds a different figure (econ's 20.62 crore of notes and reserves at 1951), do not change
     that engine. List the difference by month in a new `ledger.month["owner_conflicts"]` and in the report.
   - **A-LD3:** the owner choice, with this reason: the ledger already uses money's figure, and money's figure is
     the one the approved month pages show. Check that claim in `canon/` and `timeline/1951.md` and quote the line.
     If the pages show econ's figure, say so and stop at listing.
6. **I-5 and I-6 in World code.** `world/ledger.py` gets `check_totals(world, label)`.
   - **I-5, tolerance 1e-6:**
     - population: `demography` against legacy `population` against econ's per-head denominator;
     - output: econ_m crop sectors against agriculture's crop value, where both exist.
   - **I-6, December only:** the posted months of econ_m summed per flow, against econ's closed year.
   - Both run in the ledger engine's close step and write `ledger.month["i5"]`, `["i6"]`.
   - **In 1947–51 they are report-only.** The engines are known to disagree there (two population engines; econ_m in
     shadow), and canon owns those years.
   - **From 1952-01** (`World.v2("ledger", label)` once T-0050 is merged; until then a constant in the file, marked
     TODO) a failure raises `InvariantError` unless the pair is listed in `stock_owners.yaml` `known_conflicts` with a
     reason.
   - Tests:
     - a toy World where two engines disagree gives an I-5 record;
     - an I-6 mismatch in December raises from 1952.
7. **`interest_due` on old Worlds.**
   - Worlds saved before T-0048 lack development's `interest_due`, so the interest computed in December 1950 for 1951
     is never posted on the replay path.
   - On load, the development engine rebuilds `interest_due` from the saved loans by the kit's own rule, if it is
     missing.
   - Ledger only. Test that the 1951 replay posts the 1951 interest in the month the kit says.
8. **Labels.** In `ledger_opening.yaml`:
   - every line's source or assumption id is current;
   - A-LD1's Ceylon and India analogues name the [S] R-B1 rows where they use them.
   Comments only; no number changes.

## Done when
- Every item is done, or its number-changing part is listed as `PHASE-B`.
- The I-3 bar (item 3) holds.
- The new tests pass, and so do the full suite, parity, the econ fixture test and the phase-A smoke test.
- The report lists:
  - the leg table;
  - every leg removed from an engine;
  - the I-3 gap before and after, by institution;
  - every `MISSING-LEG`;
  - the owner conflicts;
  - the I-5 and I-6 records on the 1951 replay.

## Context
- `collab/reviews/validator-T-0041-T-0045.md` (F2, F6, F7, F8, F12), `collab/reports/T-0048.md`, `collab/reports/T-0049.md`
- `sim/design/D2-ledger.md`, `research/gemini/R-B1-banking-1948-56.md`

## Review
**Claude, 2026-10-25: accepted after one fix.** 486 tests pass (450 + 36 new), and P′ and both parity tests hold. On the
1951 replay the I-3 gap fell from 8,087 lakh to 0.
- **Fix (item 7):** the rebuilt `interest_due` was not saved, so a mid-1952 save lost the December interest. It now
  moves into `interest_due` on the first step after load. An unrun re-save is unchanged. Test:
  `test_interest_survives_a_save_in_the_middle_of_the_year`.
- **Deviations accepted:**
  - Dev 2: A-LD4 declared overdrafts. The opening sheets' money lines go to T-0056.
  - Dev 7: the spec's import leg is kept, so the ledger's reserves fall from 4,900 to 430 lakh over 1952 with no
    exports or remittances posted. T-0051 and T-0056 must post those flows (runbook §7).
  - Dev 8: one line in `Development.step` outside the Scope.
  - Dev 4: `STRICT_FROM` is a constant until `engine_versions.yaml` is in a Scope.
- **Noted:** running `test_world_steer.py` first in one pytest call breaks later replay tests (path redirection). This
  predates the task; the suite order is fine.
