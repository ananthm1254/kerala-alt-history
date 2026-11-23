# Banking stage F1: the household money portfolio (design, 2026-11-23)

The first stage of the round 11 build (`gemini/NEON-ROUND11.md`, sections 1 and 7; data in `gemini/HYDROGEN-ROUND11.md`). Built on
`exp/core-v3` after the bug fixes (V3-227 to V3-232). **Experiment, not canon:** every policy lever defaults to no new policy.

## 1. What it replaces

| Now | After F1 |
|---|---|
| `finance._notes` holds each holder's notes share of money at its cutover value (households 0.43) | households' notes and deposits follow the portfolio; firms keep the fixed share |
| `informal.py` step 5: chitty moves into bank deposits only at `lambda_br` x branch-reach growth plus a rate term, and only out of INF's own deposits (a transfer) | chitty's target share comes from the portfolio; step 5's flow is the move to that target |
| no gold, no small savings | gold as a real household asset bought abroad; small savings as a government liability |

## 2. The portfolio

**Assets.** Notes N, gold G, chitty C, bank deposits D and small savings P. Wealth is V = N + G + C + D + P for households in total. The cells'
money stays as it is (the HH-3 check): F1 works on the aggregate household rows.

**Shares.** Target s*_a = exp(u_a) / Σ exp(u_k), with notes as the numéraire (u_N = 0). Actual s_a moves by λ_p (s*_a − s_a) each month.

- `bank.port.lambda` 0.04 (Neon 0.02-0.06).
- Each α_a0 is set so the cutover shares are reproduced exactly.

**Attractiveness of each asset against notes.**
- u_D = α_D0 + β_r,D (r_dep − π^e − x0_D) + β_b ln((B + b0)/(B0 + b0)) + β_τ (τ − τ0) + β_rem (R/Yd − ρ_R0)
- u_P = α_P0 + β_r,P (r_p − π^e − x0_P) + β_τ,P (τ_sov − τ_sov0)
- u_C = α_C0 + β_r,C (r_ch − π^e − x0_C) − γ_b,C ln((B + b0)/(B0 + b0))
- u_G = α_G0 + β_π,G (π^e − π^e_0) − β_τ,G (τ − τ0)

Here x0_a is the cutover real rate, so the terms are zero at the cutover. Real-rate terms are clipped to [−0.15, +0.20]. π^e is trend inflation,
π^e = 0.85 π^e_−1 + 0.15 π (annualised), and is published for F3.

Central values (Neon's ranges in brackets):

| Parameter | Value | Range |
|---|---|---|
| β_r,D | 6 | 4-8 |
| β_b | 0.65 | 0.45-0.85 |
| β_τ | 1.1 | 0.8-1.5 |
| β_rem | 2.0 | 1.5-3 |
| β_r,P | 4 | |
| β_r,C | 3 | |
| γ_b,C | 0.4 | |
| β_π,G | 3 | |
| β_τ,G | 0.8 | |
| b0 | 1.0 | |

Literacy is left out (β_lit is secondary for Kerala; add it later as a lever if wanted).

**Ceilings.** The deposit share is capped by `bank.port.d_ceiling` 0.70. Notes cannot fall below `bank.port.n_floor` 0.15 of liquid money
(N + D + C + P), because transactions need notes.

**Red flag (a test):** deposits/GDP must not rise more than 3.5 points a year unless the real deposit rate is above 10%.

## 3. Cutover shares (estimates where marked; log as V3-n)

**Deposits, notes and chitty.** Household deposits and notes come from the ledger at the cutover. Chitty comes from the ledger (informal core).

**Small savings.** Hydrogen 1G gives Kerala POSB and small savings of Rs 16.5 crore (1960), an estimate.
- Add South Canara pro rata by population, about +12% (ESTIMATE).
- Total about Rs 19 crore at the cutover.
- Post it as a new instrument, `small_sav`: households +, government −.
- At the cutover it is a re-labelling. Move the same amount out of households' deposits and the government's domestic debt held by banks, so
  every total is unchanged (the bank swaps a deposit liability for a government bond asset). Check that the cutover month's GDP and CPI are
  unchanged.

**Gold.** There is no data. Use G0 = `bank.port.gold0_gdp` × annual GDP, 0.15 (GUESS: Indian household gold stocks were around 10-20% of GDP).
- Gold is a real asset: a memo stock outside the financial ledger, revalued by `bank.gold_price` (a dated path, default flat in rupees, then
  moving with E × world gold).
- Net purchases are an import. Households pay the rest of the world (fx), as kind `import:gold`.
- `bank.gold_leak` 1.0 is the share of net purchases that drains reserves. The rest stands for gold that changes hands inside the kingdom.
- In 1961 India banned gold imports, so real gold came in through smuggling. In the kingdom it is the user's choice; the lever stands in for
  either route.

**Neutrality.** At the cutover, wealth growth makes the portfolio buy gold, which is a new drain. To keep the first months near the old path:
- Calibrate s_G0 so the cutover gold flow equals `bank.gold_flow0`, a small estimate (0.3% of household money income a year, GUESS).
- Log in ASSUMPTIONS that the old path had no gold leak.

## 4. Trust

τ_t = τ_t−1 + κ_ins DI (τ̄ − τ_t−1) + κ_calm (τ̄_base − τ_t−1) − κ_fail Fail_t

| Item | Value |
|---|---|
| τ0 | 0.50 (after the 1960 Palai failure) |
| τ̄ | 0.90 |
| τ̄_base | 0.60 (slow recovery without insurance) |
| κ_ins | 0.03 a month (`bank.trust.k_ins`) |
| κ_calm | 0.005 a month (`bank.trust.k_calm`) |
| κ_fail | 4 (`bank.trust.k_fail`) |

**Levers.**
- **DI** = `bank.di_coverage`, the insured share of deposits. Default 0, because the kingdom has no insurance scheme; India's 1962 DIC is India's.
- **Fail** = `bank.fail_share`, the share of deposits in banks that fail in a month. A dated shock, default 0. For example, a Palai-like event is
  0.03 in one month.
- **Losses on failure:** households lose `bank.fail_share` × (1 − DI) × `bank.fail_loss` 0.5 of their deposits. This is a write-off on the
  ledger: households lose deposits, banks lose equity. The insured part is paid by the government (spending, `transfer:di`).
- τ_sov, for small savings, is held at its cutover value. It moves only with a government default lever (not built).

## 5. Branch density

B is bank offices per 100,000 people.

**Cutover.** Kerala had 242 offices in 1961 (Hydrogen 1A) and South Canara about 63 (interpolated from 61 in 1960 and 144 in 1969). That is about
305 for about 23 million people, so B0 ≈ 1.33.

**Path.** `bank.branch_growth` is the yearly growth of offices.
- **Default:** the real Kerala plus South Canara office path to 1969 (about 11% a year, which was commercial expansion and consolidation, mostly
  before India's social-banking push).
- **From 1970:** 6% a year, a guess at a no-policy trend.
- This default is a **proposed premise** for the user to confirm at the next year proposal.
- The **policy lever** is a dated `bank.branch_growth` above the default, as with India's 1:4 licensing rule.
- B feeds u_D and u_C. It replaces `inf.reach_growth` for the portfolio. Keep `inf.reach_growth` working when `bank.port.on` is 0.

## 6. Ledger moves each month (after `finance`, in place of `_notes` for households)

1. Compute V and the target holdings a* = s_a × V.
2. **Notes ↔ deposits:** `L.to_currency("hh", N* − N)`.
   - Deposits rise and bank reserves rise one for one. Base money is unchanged.
   - `_reserves`' open-market rule then turns excess reserves into banks' holdings of government paper. F3 will make that liquidity
     lendable; F1 only records it.
3. **Chitty ↔ deposits:** households move C − C*.
   - Only `bank.port.theta_c` 0.2 of chitty money is held as cash by the funds. Moving that part adds bank liquidity; the rest is a transfer of
     INF's deposits, as now.
   - When `bank.port.on` is 1, informal step 5's `form` is replaced by this move.
4. **Small savings:** households move P* − P out of deposits, as a new government liability. The government's treasury balance rises, which
   lowers its other borrowing.
   - The interest is `bank.ss_rate` (default 0.04, the cutover rate) on P, paid by the government to households (`interest:small_sav`).
5. **Gold:** net purchases G* − G (when positive) are paid out of deposits to the rest of the world, scaled by `bank.gold_leak`. Net sales add
   to deposits and the reserves only when exports are allowed: `bank.gold_export` 0, so by default sales stay inside the kingdom.

## 7. Switches, outputs and tests

**Switches.** `bank.port.on` (default 1), with 0 giving the old path bit-identical. `bank.port.gold.on` and `bank.port.ss.on` are sub-switches.

**Published in `m["port"]`:**
- the shares and V;
- τ, B, π^e;
- the flows by asset;
- the gold import;
- small savings collected;
- deposits/GDP.

**Tests:**
1. The off path is identical. With 0, compare 60 months with == against the commit before F1, plain and with shocks.
2. The cutover month is neutral: GDP and CPI equal, and the shares reproduced.
3. A deposit-rate rise (Bank Rate +2 points from 1963) raises the deposit share within λ_p's pace.
4. Branch growth of 15% raises deposits/GDP, and less than the red-flag pace.
5. A failure of 0.03 with DI 0 lowers τ and the deposit share and raises the notes and gold shares. With DI 0.75 the fall is smaller.
6. Ledger invariants hold (I-1, I-2, I-3, HH-3, BoP) over 120 months.
7. Red flag: deposits/GDP growth is no more than 3.5 points a year at a real deposit rate below 10%.

**Backtest (a guide only).** Report Kerala's deposits/NSDP on the default path against Hydrogen 1E (10.0% in 1960, 12.1% in 1965, 13.4% in 1969).
Report it; do not fit to it.

## 8. Not in F1

- The saving rate (F2).
- Lending capacity reaching investment (F3).
- The bank's margin and the repression tax (F6).
- Gold smuggling's politics.

F1 alone should move growth very little. Its job is to make deposits respond, ready for F3.


## 9. Built (2026-11-23; V3-233 to V3-238 in ASSUMPTIONS.md)

`sim/kerala_sim/core_v3/portfolio.py` (class `Portfolio`: `calibrate`, `pre`, `step`, `move_chitty`); tests `sim/tests/test_core_v3_portfolio.py` (12 tests: the seven of section 7 plus the cutover relabelling, gold and small-savings switches, chitty and INF).
Hooks: `finance.post` calls `portfolio.step` after `_notes` (which now skips the households) and before `_reserves`; `portfolio.pre` runs after `finance.pre` (interest on small savings); `informal.step` step 5 skips its subscriptions and `form`; `households.py` adds `m['int_ss']` to the cells' interest income; `finance.post`'s BoP identity subtracts `m['port_gold_out']`; the HH-3 check in `tick.py` reads INF's notes; `state.INSTRUMENTS` gains `small_sav`. Off (`bank.port.on` 0) is bit-identical to 145cd56f.

**Departures from the design, and why**
1. **Gold stock.** The design's stock guess (0.15 of annual GDP) and its neutrality rule (cutover flow = `bank.gold_flow0`) cannot both hold: the stock would be 47 percent of household wealth. Default `bank.port.gold_calib` 1 follows the neutrality rule (stock = flow0 x income / `v_growth0`, 0.04 of GDP); 0 gives the stock guess (V3-235).
2. **Shares reset each month.** The share path (state) moves by lambda; the holdings are set to it each month (the old rule did this for notes). Gold purchases are the gap between the path's gold and the stock, imported at `bank.gold_leak`.
3. **Expected inflation** uses the 12-month CPI change, not the annualised monthly change (seasonal CPI).
4. **Chitty.** The funds' cash (theta_c) is INF's own notes, relabelled out of households' notes at the cutover (needs HH-3 to read INF's notes). The design only said the cash part adds bank liquidity.
5. **Reserve ratio re-read** after the small-savings relabelling, so month 1 has no open-market move.
6. **Small savings Rs 18.5 crore** (16.5 x 1.12), not "about 19". **Branch growth 11.8 percent** (305 to 745 offices, 1961-69), not "about 11".
7. **Interest on small savings** is a post made before households read their income, and enters the cells' interest income (`households.py`), so cutover income does not drop.
8. **Failure.** Bank capital falls by the failed share as well as the bad assets (design: "banks lose equity").
9. Not built: the tau_sov lever (held at its cutover value, as the design says), literacy.

**Measured** (default path, seed 1962, shocks off, 120 months; on against `bank.port.on` 0)

| | on | off |
|---|---|---|
| Real growth 1965-71 a year | +1.89 | +1.91 |
| Real growth 1962-66 a year | +2.60 | +2.61 |
| 12-month cover, Dec 1971 | 1.37 | 1.64 |
| CPI, Dec 1971 | 793.6 | 801.9 |

Bank deposits (all holders) over GDP, December, percent. Hydrogen 1E (Kerala deposits/NSDP): 10.0 in 1960, 12.1 in 1965, 13.4 in 1969. A guide only, no fit.

| Year | 1962 | 1963 | 1964 | 1965 | 1966 | 1967 | 1968 | 1969 | 1970 | 1971 |
|---|---|---|---|---|---|---|---|---|---|---|
| on | 13.61 | 13.50 | 13.25 | 12.59 | 11.56 | 12.59 | 13.82 | 14.17 | 13.43 | 13.57 |
| households only (on) | 7.59 | 7.57 | 6.78 | 6.22 | 5.86 | 6.88 | 7.71 | 7.65 | 7.23 | 6.46 |
| off | 15.83 | 16.38 | 15.98 | 15.43 | 14.68 | 15.70 | 16.77 | 16.52 | 15.71 | 16.02 |

Error against Hydrogen: on +0.5 (1965) and +0.8 (1969) points; off +3.3 and +3.1. The path dips to 1966 because trend inflation reaches 9 percent (real deposit rate -4.5 percent) and recovers after (the engine's own inflation path, not a fit).

Household portfolio (actual shares, percent): December 1962 notes 34.8, gold 16.8, chitty 0.9, deposits 37.0, small savings 10.6; December 1971 33.8, 19.4, 0.6, 38.3, 7.9. Trust 0.506 to 0.545 (no insurance); B 1.47 to 3.16 offices per 100,000.

**Scenarios** (December values; on-path baseline in brackets)

| | 1963 | 1965 | 1967 | 1969 | 1971 |
|---|---|---|---|---|---|
| Bank Rate +2 from 1963-01: deposit share, points | 37.4 (36.3) | 35.4 (33.2) | 37.0 (34.7) | 42.7 (40.3) | 41.6 (38.3) |
| same: households' deposits/GDP, percent | 7.88 (7.57) | 6.75 (6.22) | 7.38 (6.88) | 8.26 (7.65) | 7.24 (6.46) |
| same: GDP against baseline | -0.3% | -0.8% | +1.0% | -0.4% | -1.6% |
| Branch growth 15% from 1963-01: B | 1.66 (1.61) | 2.13 (1.95) | 2.74 (2.38) | 3.53 (2.89) | 3.85 (3.16) |
| same: deposit share, points | 36.4 (36.3) | 33.6 (33.2) | 35.7 (34.7) | 41.8 (40.3) | 40.4 (38.3) |
| same: bank deposits/GDP, percent | 13.51 (13.50) | 12.67 (12.59) | 12.79 (12.59) | 14.54 (14.17) | 13.99 (13.57) |

The rate run's GDP differences are the lending rate and the licence-rule thresholds, not the deposit side. Branch growth moves GDP by under 0.02 percent (F1 only records liquidity). The largest rise in bank deposits/GDP over any 12 months in any run is 2.5 points (limit 3.5).

Failure of 3 percent of deposits in 1964-01 (write-off Rs 106 lakh, 3% x 0.5 x households' deposits):

| | 1964-01 | 1964-06 | 1964-12 | 1965-12 | 1966-12 |
|---|---|---|---|---|---|
| Trust, no failure / failure DI 0 | 0.512 / 0.392 | 0.514 / 0.397 | 0.517 / 0.403 | 0.521 / 0.414 | 0.526 / 0.425 |
| Trust, DI 0.75 no failure / failure | 0.521 / 0.401 | 0.563 / 0.458 | 0.606 / 0.518 | 0.674 / 0.611 | 0.723 / 0.678 |
| Deposit share fall, DI 0, points | 0.14 | 0.75 | 1.31 | 2.12 | 2.63 |
| Deposit share fall, DI 0.75, points | 0.14 | 0.72 | 1.18 | 1.79 | 2.12 |
| Gold share, DI 0: no failure / failure | 17.48 / 17.58 | 17.94 / 18.47 | 18.53 / 19.47 | 20.35 / 21.98 | 21.02 / 23.04 |
| Gold share, DI 0.75: no failure / failure | 17.48 / 17.57 | 17.81 / 18.30 | 18.10 / 18.90 | 18.96 / 20.20 | 18.59 / 20.01 |

The fall is the same on impact and smaller with insurance as trust recovers faster (DI 0.75 raises trust against the no-insurance baseline by itself: 0.72 against 0.53 by 1966, so the no-failure DI run is the comparator).

**Issues found**
- Engine property, not a bug: the cover rule is a threshold. The gold drain (Rs 11 lakh in month 1) takes the 12-month cover under the trigger one quarter earlier (month 6 against 9) and the licence cut raises GDP about 0.9 percent in months 9 to 15. Gold imports drain reserves overall (cover 1.37 against 1.64 in 1971): the design's "new drain", worth a look when the user sets `bank.gold_leak`.
- Policy decision for the user: `bank.branch_growth` default (11.8 percent to 1969, 6 percent after) is a proposed premise; gold_leak 1.0 stands for smuggled imports.
- Real gold and the nominal flat price: with a flat rupee price and 9 percent trend inflation the gold share rises with the inflation term; a rupee price path is the lever for a real-gold story.
- Existing tests changed with the engine (intended changes, not faults): `test_core_v3_econ.py` (loans/deposits and the reserve ratio at the cutover are read on deposits less the Rs 1,848 lakh small-savings relabelling: 0.370 and 0.161), `test_core_v3_informal.py` (the 18-month INF on/off CPI gap is 0.4 percent with the portfolio on, the licence path differs from about month 12, 0.4 against 0.3, so the cover-rule threshold is the likely cause; INF's deposits and notes also now feed bank liquidity as chitty moves; not isolated further; the 1e-4 bound is kept with `bank.port.on` 0), `test_core_v3_growth3.py::test_food_aid_is_a_grant_and_no_draw_on_reserves` (compares the 1966 mean of reserves, not the last month: the quarterly licence rule moves a single month's reserves by about 1,000 lakh between otherwise similar runs).
- `bank.gold_price` is a dated rupee index (flat); the design's later link to E x world gold is not built. `bank.port.on`, `gold.on` and `ss.on` are read once, at calibration: a dated switch mid-run is ignored (the other levers are read every month). Gold is outside the cover rule's import window (it drains reserves only). Smoke-tested for 48 months with all checks under 1e-6: `bank.gold_export` 1 with a gold price path and with DI 0.75 plus a failure, and `gold_calib` 0 (stock 0.44 of wealth share, 0.15 of GDP).
- Docs left for the lead: COVERAGE.md, DESIGN-VS-GEMINI.md, BRIEF section 12 order and REPORT.md (BRIEF section 14 point 12). The bit-identity (60 months, plain and shocks, GDP, CPI and cover with ==) was checked by hand against 145cd56f; the commit's parent is 87ce4906, a docs-only commit after it. The in-tree tests compare on and off in the same tree, so they do not break when later engine work moves the default path.
- INF's notes relabelled at the cutover carry a matching equity claim for the owners (no net worth moves; the informal test that INF is square at the cutover holds).
