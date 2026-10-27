status: done
runner: Sonnet builder (one task), Claude reviews
created: 2026-10-27 by Claude
phase: B (fixes from the batch 1-2 review and the T-0056 sim-validator review), before T-0064
depends: T-0053 to T-0063 merged (main 39eff2a)

# T-0065: Phase B review fixes: small-bank spiral, RBK sheet, bank hazard overlap, unlogged parameters, the 1975 rice halt

## Goal
Fix what the review of the merged batch 1-2 stack found, before gate B runs anything past 1952. Approved canon
(1947-08..1951-12) must not move: P′ is the guard.

## Items
1. **Small-bank failure spiral (validator finding 1, high).** `sim/kerala_sim/world/kits/banking.py` (`step_capital`,
   `mean_small_liabilities`) and `sim/kerala_sim/world/engines/money.py` (the failure block, about lines 259-295).
   On a failure: scale the small banks' capital and deposit share by (n-1)/n; stop charging the depositors' loss to the
   surviving banks' capital; make the retained margin at least cover loan losses at the reference capital ratio. Add a
   20-year kit test on the 1952 book (3 seeds): the capital ratio stays near its reference and the open-bank count
   does not collapse (state the bar you use and why).
2. **RBK sheet insolvent (finding 2, medium).** `engines/rbk.py` reads securities from the ledger's `gov_debt_dom`, so
   `net_lakh` is -727.3 every month. Make securities the balancing asset as the T-0056 spec says (or add an opening RBK
   securities line in `params/ledger_opening.yaml`), so the sheet shows the 100% backing canon states. Test `net_lakh`
   is about 0 at 1952-01. Also record the Cochin treasury balance (Rs 60.41 lakh, the same R-B-X part 2 row, [W]) beside
   Travancore's 574.16 in A-BK-10, or say why it is left out.
3. **Two sources of bank failures (finding 5, low).** Give the hazards' `bank` hazard `native_until: "1951-12"` in
   `params/hazards.yaml` (as done for epidemics and strikes), so A-BK-2 alone makes failures from 1952.
4. **Unlogged parameters (finding 6, low).** Move the run probability 0.3 (`money.py` about line 273), `panic_per_share`,
   `panic_decay`, `retain`, `hazard_power`, `capital_ratio_ref` and `deposit_share` into `params/banking.yaml` with ids
   and ranges in `sim/ENGINES.md`; add the `A-CC-money-<label>` row.
5. **The 1975 rice halt (T-0063 finding).** A native run 1952-1981 halts in 1975-06: `InvariantError: I-4 failed:
   physical account 'rice' does not close` (expected stock -29,240 t, actual 0; the failing post is the rice import).
   Trace the cause (agriculture v2's food balance, the import rule or the ledger) and fix it at the cause; a run to
   1981 must finish. Do not loosen the invariant.
6. **Report the reference's failure count (finding 7).** After item 1, report 1952 failures for seeds 1952 and 7
   against the 4.1 expected.

7. **Money twin target (finding 4).** `money_v2.py` (about line 98): condition the twin on the approved `money.month`
   (canon's CPI), not the fresh replay's legacy CPI. Add a test that a fresh run to 1952 and the loaded approved World
   hand over the same CPI.
8. **Weak power supply path (the user, 2026-10-27: "Add a weak supply path").** In the status-quo run Sengulam stalls on
   money and supply stays at Pallivasal's 38.5 MW (25% shortfall by 1958). Add a `weak` default supply path in
   `params/development.yaml`: Sengulam's 48 MW online about 1954 (the real size and year, already cited in
   `params/projects.yaml` A-51l) unless the steering changes it. Count it once: when `hydro_sengulam` opens through the
   Development Fund, the default path does not add it again (test). Later schemes only from tagged research; otherwise
   `NEEDS-DATA: Kerala hydro capacity additions 1955-65`. Report the 1955-58 shortfall after the change.

The 1952 CPI base (finding 3) is settled by the user: the Korean-war boom goes into 1950-51 canon through the gate B
amendment bundle (T-0064), and 1952 keeps the real 433.1 base. Log the base as an assumption id (A-BK-11) here.

## Checks
Light: the tests of every module touched, P′, `test_parity_1951.py`, `test_phaseA_1949_51.py`, `world check --coupling`,
native 1952 with `world diff --ref 1952`. Then the full suite once, in parallel:
`python -m pytest -q -n auto --dist loadfile 2>&1 | tail -15`.

## Review
<!-- Claude fills this in -->
