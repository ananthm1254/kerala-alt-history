status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-24 by Claude
phase: A (fixes after the sim-validator review of T-0041 and T-0045, `collab/reviews/validator-T-0041-T-0045.md`)
depends: T-0041 and T-0045 merged (2026-10-24)

# T-0048: Ledger and econ_m fixes from the validator review

## Read this first
- The working rules of T-0035 apply: follow the spec literally, work only in the worktree, use the interpreter,
  write `BLOCKED:` when stuck.
- **Write as you go:** commit after each numbered item below.
- **Hard constraint: no engine's numbers change.**
  - `tests/test_parity_1951.py` passes.
  - `tests/test_econ_plan_close.py::test_advance_matches_pre_refactor_fixture` passes. It holds every EconState field
    for 1949–1960.
  - Every fix here is in posts, the ledger, labels, checks or tests. A fix that would change an engine's output is out
    of scope: write it in the report as `PHASE-B: <what>`.
- Read the validator report first. The items below cite its finding numbers (F1–F12) and line references.
- Commit message for the last commit: `T-0048: ledger and econ_m fixes from the validator review`.

## Scope
- `sim/kerala_sim/world/kits/development.py` (F1: return loans and grants separately; no change to any other output)
- `sim/kerala_sim/world/engines/development.py`, `commodities.py` (posts only)
- `sim/kerala_sim/econ/monthly.py`, `sim/kerala_sim/world/engines/econ_m.py`, `sim/kerala_sim/world/engines/econ.py`
  (F3, F12: publish `econ.plan`; posts only)
- `sim/kerala_sim/world/ledger.py`, `sim/kerala_sim/world/runner.py` (F10 validation only)
- `sim/params/ledger_opening.yaml`, `sim/params/econ_monthly.yaml`, `sim/params/schema.yaml` (the `econ.plan` field)
- `sim/data/manual/finance_stocks_1948_1955.csv` (F2: relabel row 21; add a sourced advances row if you find one)
- `sim/ENGINES.md` (register A-LD1, A-EM1, A-EM2)
- `sim/tests/test_world_ledger.py`, `sim/tests/test_econ_plan_close.py`
- the task status line and `collab/reports/T-0048.md`

## Items
1. **F1, grants booked as debt.**
   - The kit returns `external_loan_lakh` (only the `DEBT_KINDS` entries) and `external_grant_lakh` (the rest).
     `external_secured_lakh` stays as it is (other engines read it).
   - The development engine posts loans as `loan` on `gov_debt_ext` (row to gov, increase), and grants as
     `aid_grant` row to gov with `"capital": True` and no instrument.
   - New test: from 1951-03 to 1953-12 (the native replay path the validator used), the ledger's `gov_debt_ext` equals
     the sum of the kit's `loans[].outstanding` every month.
2. **F2, the bank-credit opening line.**
   - In the CSV, relabel row 21 `net_liabilities`, keeping its note. Search for the scheduled banks' advances
     (credit) for 1950–51 in the RBI *Report on Currency and Finance*, at most 10 minutes. Add it as a new `[S]` row
     only if you open the page and quote it.
   - In `ledger_opening.yaml`, recompute firm loans from that row if found. Otherwise mark the line
     `assumption: A-LD1` with the ratio you used and why, flagged weak.
3. **F3, government wages.**
   - `econ_m` posts `wage:public` (gov to hh) for `gw = govt_wage_share × G`, and `gov_purchase:budget` (gov to firm)
     for `G − gw`.
   - Test both against the SAM cells for 1952.
4. **F6, the payer of the export duty (posts only).**
   - `commodities` posts `tax:export_duty` from `firm` (exporters) to `gov`, not from `row`.
   - Econ's sector incomes are not changed here: write `PHASE-B: econ deducts the export duty from plantation and
     coir incomes`.
5. **F7, Development Fund balances.**
   - Post the Fund credit as `fund` rbk to gov (decrease), with the deposit leg into the account's gov deposits.
   - Post project spending from that account's deposits to firm deposits. Use what the engine's month output
     already holds; anything missing is a `MISSING-FLOW`.
   - Post releases as `transfer:fund_release` gov to hh.
   - New test: the ledger's Development Fund accounts equal `development.month.accounts` every month 1951-03..1953-12.
6. **F9, opening sheet labels and dates.**
   - The 1951-03 sheet: domestic debt is the end-1950 stock from the econ state (or interpolated to end-February
     1951, saying which), not the end-1951 planned stock.
   - Holder lines (banks hold the public debt; deposits by household) become `assumption`, not `source`.
   - Co-operative loans: correct to a stock if the CSV has one; otherwise label the line a flow-based estimate under
     A-LD1.
   - Equity: state 4.67%, not 5%.
   - The 1952-01 `gov_debt_ext`: cite the kit's loans stock.
   - Log the India-for-Ceylon deposit analogue under A-LD1, with its reason.
7. **F10, silent passes.**
   - The runner's post check also rejects:
     - `frm` or `to` not in `ledger.INSTITUTIONS`;
     - `instrument` not in `INSTRUMENTS`;
     - amounts that are not finite or are below 0.
   - `Ledger.check` raises on a non-finite balance, and lists negative stocks in `ledger.month["negative_stocks"]`
     (warning, not error).
   - Tests for each.
8. **F11, debt-service timing.** Post the debt service in the year it is due (December of y+1 for the service the kit
   computes as due in y+1), not a year early. Test the year against the kit.
9. **F12, the small items.**
   - Rename the harvest smoothing in `econ_monthly.yaml` to `A-EM2`. Register `A-LD1`, `A-EM1` (D2's consumption
     smoothing, not yet used) and `A-EM2` in `sim/ENGINES.md`.
   - `econ` publishes its plan as `econ.plan` (schema field). `econ_m` reads `econ.plan` through `world.get`, not
     `world.by_key["econ"].model`.
   - Copy the fiscal state into the `Plan` when it is made, so `close()`'s `drop_before_year` cannot change what
     `econ_m` reads. Test: `rev_spend` of 1951 read by `econ_m` before and after close is the same.
   - The I-6 test checks the month sums against the SAM's tax and transfer cells, not only against `annual_flows`.

## PHASE-B items (do not do; list them in the report, and add any you meet)
- F4: flows by sector and by budget release profile, not one aggregate scale.
- F5: plan before the market phase, `plan()` raising on an unclosed year, and `realised` counting only posted months.
- F8: one owner for RBK notes and reserves; I-5 and I-6 in World code.
- F6: econ's deduction of the duty.
- F12: the rice profile on the paddy share only, or with a floor; the rice-stock clamp and A-FB4's 5% handling loss
  (both change numbers); A-FB4 indexed to the drivers' rice price; state ventures as `se`; budget-year calendar.

## Done when
- Every item is done, or its part that would change numbers is listed as `PHASE-B`.
- The new tests pass, the full suite passes, parity and the econ fixture test pass.
- The report lists each item's outcome, every `MISSING-FLOW` and `PHASE-B`, and the I-3 gap at 1953-12 before and
  after (it should fall).

## Context
- `collab/reviews/validator-T-0041-T-0045.md` (the findings, with line references)
- `collab/reports/T-0041.md`, `collab/reports/T-0045.md`, `sim/design/D2-ledger.md`

## Review
Claude, 2026-10-25. **Accepted and merged** (b7f995b). Items 1-3 came from agy before its weekly quota ran out; items
4-9 from a Haiku subagent (0.38 M tokens, 68 min).
- **Numbers:** parity 1951 and the econ fixture test pass, and the full suite passes. The T-0049 backtest (run after the
  merge) still reproduces 1951 exactly, and the fresh 1947-51 run is unchanged.
- **Accepted deviations:**
  - `econ/pipeline.py` was changed outside the listed scope. The Plan's copy of the fiscal state needs it.
  - `test_world_contract_v2.py` now uses real institutions, because item 7 rejects `a`/`b`.
- **I-3 caveat.** The report's "falls" is measured at 1953-12 on the native replay path. On the 1951 replay path
  (T-0049) the summed absolute I-3 gap rises, from about 4,070 to about 7,140 lakh over the ten months:
  - item 4 moved the export duty's payer from row to firm, which uncovers the rice-import gap (gov to row, no financial
    leg) in full;
  - the duty now has no cash leg from firms;
  - the Fund's legs show in bank and rbk.
  These are MISSING-FLOW items, not errors.
- **Found in review:** `interest_due` is not in the saved 1950 World, so on the replay path the interest computed in
  December 1950 for 1951 is never posted. This is ledger-only; it is listed for phase B.
- **PHASE-B items** are carried to D8 row B-12.
