status: reviewed
runner: cli
model: gemini-3.8-flash-high
created: 2026-10-25 by Claude
refreshed: 2026-10-26 by the batch-1 Sonnet builder (against T-0050..T-0054 merged and T-0053 on `phaseB/T-0053`)
phase: B, wave 3 (D8 B-5; `sim/design/D11-build-phase-B.md`)
depends: T-0051 and T-0052 merged (T-0053 for the stack)
review: sim-validator (Opus) after Claude's review

# T-0056: Money and banking v2: the RBK sheet, banks and co-operatives, credit, CPI from econ_m

## Goal
- Today `money` sets Kerala's CPI as 0.8 x India's WPI plus the rice premium (A-K4, A-MO2). It holds RBK notes as a
  constant from 1951.
- There is no bank, no credit rate and no credit supply.
- From 1952 this task makes:
  - the Reserve Bank of Kerala a balance sheet on the ledger;
  - banks and co-operatives institutions with deposits, loans and failures;
  - prices come from econ_m's monthly block (D2 section 6.2).
- Money is a **rebuilt** engine. The legacy path stays to 1951-12, with a twin `money_v2` in 1949-51 (D11 R2).

## Scope (exact files)
- new: `sim/kerala_sim/world/kits/banking.py`, `sim/kerala_sim/world/engines/money_v2.py` (twin),
  `sim/kerala_sim/world/engines/rbk.py` (the RBK sheet, close phase)
- `sim/kerala_sim/world/engines/money.py` (the v2 path `_step_v2`, the bus handler)
- `sim/kerala_sim/econ/monthly.py` (the price block, the credit and WD01 forms)
- `sim/params/money_v2.yaml`, `sim/params/banking.yaml`, `sim/data/manual/banking_1948_1956.csv`
- `sim/kerala_sim/world/ledger.py` (`Ledger.delta_after`), `sim/kerala_sim/world/engines/ledger.py` (`ledger.month["balances"]`,
  `STRICT_FROM` read from the versions file, the owner getter for v2 reserves, runs after `rbk`)
- `sim/params/ledger_legs.yaml` (bank rules), `sim/params/ledger_opening.yaml` (treasury money line), `sim/params/stock_owners.yaml`,
  `sim/params/engine_versions.yaml`, `sim/params/engines.yaml`, `sim/params/world_modes.yaml`, `sim/params/schema.yaml`,
  `sim/params/conditioning.yaml`, `sim/params/econ_monthly.yaml` (input rows), `sim/params/matrix_map.yaml`
- `sim/kerala_sim/world/engines/econ_m.py` (one field: `demand` in `econ_m.sector_month`), `sim/design/interaction_matrix.csv` (M02, M03,
  M04, WD01 status text), `sim/ENGINES.md` (assumption ids)
- tests: `sim/tests/test_money_v2.py`, `sim/tests/test_banking_kit.py`, channel tests `c_M02`, `c_M03`, `c_M04`, `c_WD01`,
  `sim/tests/test_channels.py` (exists count), the T-0052 ledger tests that name `STRICT_FROM`

## Items
1. **RBK sheet (`engine rbk`, close phase, before the ledger).**
   - Assets: foreign-exchange reserves, government securities (balancing: notes + bank balances + government deposits less
     reserves, never below zero); liabilities: notes, bank reserve balances, government treasury deposits, the Stabilisation Fund.
   - Reserves of the month = the ledger's balance plus the legs of the month's posts (`Ledger.delta_after`), so every posted
     foreign-exchange flow is in; `rbk.sheet` is the owner of `rbk_reserves` from 1952-01 and `owner_drift` is 0 in every month.
2. **Banks and co-operatives (`kits/banking.py`, state in money).**
   - Commercial banks: deposits from the ledger, loans follow a credit-deposit rule, **A-BK-1** (target 53.62%, R-B1 [W] all-reporting
     1950, inside the [S] 50-60% scheduled-bank range), adjustment 25% a month, scaled by the credit-supply index (item 3).
   - Posts: `bank_credit` / `bank_repay` (loans with the deposit legs), `interest:bank_loans`, `interest:bank_deposits`.
   - Small banks: failure hazard on capital, **A-BK-2** (base annual rate of a small bank, sized to the order of the 1954
     survey's 136 small of 163 banks and the 1926-52 suspensions as a check), emits bus `bank_failed` and `bank_run`; money
     handles both kinds (hazards' own `bank` hazard also reaches it).
   - Co-operatives: reported at their opening stock, not modelled (no stock series; NEEDS-DATA).
3. **Credit rate and supply (M02, M03).**
   - Bank rate is a policy row of `money_v2.yaml` (3%, status quo); lending rate = bank rate + spread (A-BK-3, weak).
   - `money.user_cost` (the lending rate lagged 3 months in the channel) reaches econ_m by an `inputs:` row (form `relative_gap`, `demand`
     multiplier of the investment-intensive sectors). `money.credit_index` (loans over their reference path; failures cut it)
     reaches econ_m by a second row (`demand` multiplier). Both are `weak` (A-BK-4, A-BK-5).
4. **Prices from econ_m from 1952-01 (`econ/monthly.price_block`).**
   - Sector price relative to the handover month: India-priced sectors follow India's WPI (`drivers.month`, in Kerala rupees, A-MO6);
     rice_food also follows the open-market premium (A-MO2's food term kept as the rice channel); world-priced sectors follow A-EC50
     (`passthrough.real` from `econ_production.yaml`) with the border prices of `drivers.month["prices"]`; non-tradables add
     0.3 x ln(demand multiplier of econ_m) (A-EC20, monthly).
   - CPI by quintile = `econ.prices.cpi_by_quintile` with the plan's `w0`, `eps` and `quintile_sigma`. `money.month["cpi_kerala"]`
     keeps its key and its level (the canon end-1951 level times the basket's movement); `cpi_quintile` is new.
   - The 1952 reference's CPI wiggles are the rice premium (weight 0.35) alone: WPI is flat at 376 in drivers; explained in the report.
5. **Reserve cover (M04).** `rbk.sheet["cover_months"]` = reserves over the last three months' imports; under 1.5 months
   (A-EC31) a `proposals` entry (kind `reserve_crisis`), never canon.
6. **WD01.** India's prices (WPI) enter item 4. India's real growth (`india_ni_constant`, via `drivers.points`) enters econ_m as a
   `demand` multiplier on the sectors that sell to India (A-BK-6, elasticity 0.5, weak).
7. **Ledger housekeeping (T-0052/T-0051 review).** `STRICT_FROM` read from `engine_versions.yaml` (row `ledger`); the 1952-01 opening
   sheet gets the government's treasury balance (Rs 574.16 lakh, Travancore 1949, R-B-X part 2, weak, VERIFY); the other declared
   overdrafts (firms, state enterprises, banks' balances at the RBK) stay, with their reason.
8. **Twin `money_v2`** (1949-51 shadow, conditioned): runs the price block and the bank book beside the legacy engine; a price wedge
   per month (`A-CC-money-<label>`, 1.0 target) makes its CPI equal the canon CPI; bounds in `conditioning.yaml`.
9. **Tests:** the conditioned twin reproduces the canon CPI (1e-9); channel tests M02, M03, M04, WD01; `owner_drift` zero in every
   1952 month; the failure hazard; P'; the 1952 diff (CPI, approval move: explained).

## Done when
- The rows' tests pass, and so do P' and the full suite.
- The ledger closes with banks in every 1952 month.
- The 1952 CPI path is plausible against India's 1952 (WPI 434.6 in 1951-52 to 380.6 in 1952-53, March 1952 377.5, the all-India
  working-class CPI flat at 104 in 1951-52 and 1952-53, all RBI [S]): Kerala's December 1952 CPI within -6% to +4% of December 1951.
  The monthly Kerala CPI has no tagged series: `NEEDS-DATA: India WPI/CPI 1952 monthly` (Kerala index).

## Refresh log (2026-10-26)
- Scope fixed to exact files; the RBK sheet became its own close-phase engine because money cannot know the late posts of the month.
- The CPI basket is the annual model's `w0`/`eps` (calibrated); NSS rows (R-B-X part 1) are all-India rural and flagged: used only as
  the order-of-size check of the food share, never as a parameter.
- Bank failure base rate: R-B1 [W] 1954 survey; the 123 suspensions of R-B-X part 2 are flagged (ambiguous) and used as a check only.

## Review
Reviewed and merged 2026-10-27; sim-validator: merge with changes. Fixes go to T-0065 (small-bank failure spiral, RBK sheet net -727 lakh, bank hazard overlap, unlogged parameters). The CPI base (433.1 against canon's flat 376) and the twin's conditioning target are with the user.
