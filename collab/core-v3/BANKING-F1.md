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
