status: draft
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
phase: B, wave 3 (D8 B-5; `sim/design/D11-build-phase-B.md`)
depends: T-0051 and T-0052 merged
review: sim-validator (Opus) after Claude's review

# T-0056: Money and banking v2: the RBK sheet, banks and co-operatives, credit, CPI from econ_m

**Draft.** Claude refreshes it against the merged T-0051 and T-0052 before dispatch.

## Goal
- Today `money` sets Kerala's CPI as 0.8 × India's WPI plus the rice premium (A-K4, A-MO2). It holds RBK notes as a
  constant from 1951.
- There is no bank, no credit rate and no credit supply.
- From 1952 this task makes:
  - the Reserve Bank of Kerala a balance sheet on the ledger;
  - banks and co-operatives institutions with deposits, loans and failures;
  - prices come from econ_m's monthly block (D2 §6.2).
- Money is a **rebuilt** engine. The legacy path stays to 1951-12, with a twin `money_v2` in 1949–51 (D11 R2).

## Scope (to be confirmed)
- `world/kits/banking.py` (new)
- `world/engines/money.py`, `world/engines/money_v2.py` (twin)
- `econ/monthly.py` (the price block)
- `params/money_v2.yaml`, `params/banking.yaml`
- `world/ledger.py` (bank and co-operative sub-accounts only)
- `data/manual/banking_1948_1956.csv` (from R-B1's [S] rows and any verified more)
- tests and matrix rows M02, M03, M04, WD01

## Items
1. **RBK sheet.**
   - Assets: notes backed by reserves (100% at par, canon) and the government's securities.
   - Liabilities: notes and bank reserves.
   - One owner, per T-0052's `stock_owners.yaml`.
2. **Banks and co-operatives.**
   - Deposits come from household and firm posts (T-0052 legs).
   - Loans follow a credit-deposit ratio rule: **A-BK-1**, anchored on R-B1's [S] 50–60% for India's scheduled banks,
     flagged as an analogue.
   - Bank failures are a hazard on small banks' capital (the 1954 survey: 163 banks, 136 small, R-B1 [W]), emitting
     bus `bank_failed` and `bank_run`.
3. **Credit rate and supply** (M02, M03).
   - The RBK bank rate is a policy parameter (status quo from canon), passed through to the lending rate.
   - The user cost of capital reaches econ_m investment demand with a lag of 3.
   - A credit constraint reaches firms and households.
4. **Prices from econ_m from 1952** (D2 §6.2, §6.5).
   - Tradables follow border prices (`drivers`, `commodities`) with A-EC50's pass-through.
   - Non-tradables follow 0.3 × ln(demand / capacity), monthly.
   - CPI per quintile from the basket (NSS weights), replacing A-K4 and A-MO2. `money.month["cpi_kerala"]` keeps its
     key, so hazards and politics read it as before.
5. **Reserve cover** (M04). Low reserve cover raises a crisis proposal (A-EC31, monthly).
6. **WD01.** India's prices and growth enter through `drivers` with elasticities.
7. Tests:
   - the conditioned 1949–51 twin reproduces the canon CPI by a price wedge per month (D7's econ_m offset);
   - channel tests;
   - P′;
   - the 1952 diff. CPI and approval will move: explain each.

## Done when
- The rows' tests pass, and so do P′ and the full suite.
- The ledger closes with banks in every 1952 month.
- The 1952 CPI path is plausible against India's 1952 (WPI fell after Korea): within the envelope in the report.

## Refresh before dispatch
- Fix the institutions' sub-accounts after T-0052.
- Decide the CPI basket source (NSS round 1952 if R-B-* finds it, else the India analogue).
- Set the bank-failure hazard's base rate from the data.

## Review
<!-- Claude fills this in -->
