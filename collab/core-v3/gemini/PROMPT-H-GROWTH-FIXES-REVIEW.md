# Prompt H: review of the G fixes and the finance changes (Neon, notebook "Kerala Alt History Simulation Research", Neon F chat)

Paste everything below the line into the Neon F chat (thinking High). Save the answer to `raw/neon-h.txt`. Do not act on it until the user says so.

---

You reviewed the growth build in Prompt G (findings G1-G8, P1-P2, updated bands). All of G1-G8 are now built in Core v3, plus some changes
found while testing. Kerala here is an independent kingdom from 1947: it should be able to grow like Malaysia under good policy, and the
user does not want real-Kerala facts used to justify structural limits (e.g. a low credit-deposit ratio caused by all-India banks).
Please review what was built and the results, and say what to change.

## What was built (each has an on-switch and a tested off path; levers are dated, set by a year run at its halts)
- **G5 (V3-275), a bug:** aid above the cutover is 70% grant and 30% IDA-type credit (0.75%, 10 years' grace, 40 years); the July tax step
  counts externally financed Plan spending as financing, not as a gap.
- **G2 (V3-277):** destination shares read a 12-month EMA of utilisation, `cap.g_u` 0.4; `bank.directed`^0.6 steers shares.
- **G7 (V3-278):** psi [1.2, 1.8, 2.2, 1.5, 1.8, 1.8, 1.8, 1.5], wear exponent 2.0, B4 downside scale [0.35, 0.70, 0.40], `g_elec` 0.025.
  Half maintenance: -3.3% of 1971 output.
- **G3 (V3-279):** limit = min(liquidity after CRR, SLR and a 3% cash buffer, 0.72 x deposits); no capital rule. Not done: solving the
  cutover to 82% full, because at the cutover banks lend only 37% of deposits and credit demand binds.
- **G4 (V3-279):** DFI loans are drawn every month with promoters' equity (crowd-in 1.35). A first version ratcheted investment up
  (the project investment entered the partial-adjustment state); fixed.
- **G6 (V3-280):** absolute agglomeration scale 150 lakh, the export-class betas you gave, pool x1.6, domestic co-investment 0.35 x FDI
  inflow while a zone is open. Not yet: bonded zone imports.
- **G1 (V3-276):** spare capacity spare = max(0, cap - q/ubar) exported at 0.15/0.30/0.35 a month (sectors 6/7/12) x (border/home price
  rel. cutover)^1.5 x (N/N0)^0.5 x port terms; import substitution phi = clip(r^-1, 0.45, 1.25) for intermediates, machinery, other
  consumer goods (sector 7) and cloth (sector 6), with the replaced spending going to home demand. Not built: infrastructure dividing ULC.
- **G8 (V3-284):** Provident Fund (off by default): 5% + 5% of covered payroll (35% of modern-sector wages plus state employees), interest
  4%, withdrawals 2% a year, crowd-out 0.35. We set the Plan pass-through to 0 by default, so the fund finances the Plan the user set and
  lowers the state's borrowing need; with 0.85 on top of the Plan, "5% Plan + PF" was a bigger Plan with more inflation.

## Added after your review (found while testing)
- **V3-281 credit deepening:** a debt-financed share of all private investment, ramping 0 -> 0.20 over 1962-71, is asked of the banks as
  term credit; what they cannot lend is investment lost. Banks with idle room cut the spread (0.04 x slack below 0.80, 24-month lag).
- **V3-282 SLR as a holding rule:** banks below SLR x deposits buy paper from the RBK; the RBK's reserve rule no longer buys bank paper
  below the SLR (before, it bought it freely, so credit expansion was monetised). Term loans now count in the tightness that prices credit.
- **V3-283 IMF quota:** the unattended devaluation rule drew 1.5 months of imports of stabilisation credit every year while cover was low
  (five drawings 1966-71; repurchases 2.25% of output in 1971). Outstanding credit is now capped at 4 months of imports (India's quota x 125%).
- **Threshold noise:** the weather seed does not matter, but discrete rules (devaluation trigger, stabilisation credit, gate freeze,
  licences) shift by months with small input changes; a 5% Plan's 1971 effect ranged 2.5-6.9% across start months January-June, and
  a 4.5% Plan beat a 5% one. All results below are 1968-71 means over three start months (April, June, August 1962).

## Findings
1. **Balance of payments.** The baseline balances only by borrowing: exports are traditional commodities (18-19% of output, flat),
   remittances fall from 1.9% to 1.4% of output, and the 1962 India settlement inflow (4.7%) ends. Without the IMF drawings, cover falls
   near 1 month, the reserve floor rations imports and CPI 1971/62 reaches about 2.35.
2. **G1 trade-off.** Baseline output is 0.6% lower with G1 on (lower CPI, cover 1.53 against 1.16, no second devaluation): the import
   saving eases consumer-import licences, more consumer imports compete with home output, and the export-boosting 1970 devaluation does not
   happen. Spare-capacity exports stay small (15-26 lakh a month). A 5% Plan's gain rises from 3.4% to 4.8%.
3. **Savings drive** (branch growth 18% a year, deposit insurance, small-savings rate 6%): each part alone +0.2-0.3% of output; together
   +3%, but mostly because the second devaluation moved from 1971 to 1969. Deposit insurance moves households out of gold (gold share 0.21
   -> 0.16, deposits 12.9% -> 14.5% of output). More deposits do not raise investment: investment follows demand, profit and the rate,
   and the banks are already slack. The financial system starts shallow (deposits 12-13% of output; chitty, gold, notes) from the
   approved 1961 state.
4. **Credit.** Loans rise from 34% to about 60% of deposits by 1966-68. SLR 0.35 raises the lending rate (7.9% against 7.4%) with slightly
   lower CPI and better cover; its output effect is near zero.

## Results (1968-71 mean real output against the baseline; mean, min..max over the three start months; 1968-71 means of deposits,
loans and small savings over output, gold share of household wealth, cover in months; CPI 1971 over 1962)

```
scenario                output 1968-71 vs base (mean, min..max) | 1968-71 means:  dep/Y loans/Y  ss/Y gold sh cover | CPI71/62
baseline                             0.00 ( 0.00.. 0.00)      |   14.2     7.2   2.0   0.196  1.97 |     1.64
plan_x1.5                            1.34 ( 1.13.. 1.47)      |   13.6     7.1   1.9   0.199  2.05 |     1.78
5%Plan                               4.84 ( 3.73.. 6.30)      |   11.9     7.1   1.8   0.206  1.93 |     1.99
5%Plan+aid2                          4.39 ( 4.32.. 4.44)      |   12.7     6.9   1.8   0.207  1.95 |     1.99
5%Plan+PF                            4.32 ( 3.98.. 4.84)      |   10.5     6.4   8.6   0.197  2.44 |     1.80
bad_plan                            -1.33 (-1.50..-1.22)      |   13.6     6.7   1.9   0.197  2.05 |     1.85
ftz_kandla                           0.08 ( 0.01.. 0.12)      |   14.1     7.2   2.0   0.197  2.10 |     1.66
ftz_full                             1.09 ( 1.06.. 1.11)      |   14.4     7.0   1.9   0.192  2.20 |     1.68
dfi_500                             -0.03 (-0.07.. 0.03)      |   14.1     8.1   2.0   0.196  1.91 |     1.79
slr_0.35                             0.00 (-0.00.. 0.00)      |   14.2     7.2   2.0   0.196  1.97 |     1.64
maint_0.5                           -3.11 (-3.18..-3.08)      |   13.6     7.1   2.0   0.200  1.79 |     1.75
savings_drive                        0.37 ( 0.35.. 0.39)      |   16.8     7.1   1.8   0.144  2.18 |     1.70
east_asia_full                       8.84 ( 8.27.. 9.44)      |   13.7     8.9   8.6   0.141  2.39 |     1.69
```
Notes: baseline 1963-71 growth is about 2.4-2.6% a year. slr_0.35 is set from 1962 but the canon's dated step to 0.25 in 1964-09 overrides it, so that row shows no effect (an artefact; SLR 0.35 from 1965 raised the lending rate 0.5 points with no output effect). The full package is 5% Plan, aid x2, PF, full-reform zone, DFI 500, rubber replanting 8,000 ha, HYV x2, extension, the savings drive and a 0.35 debt share.

## What I need from you
1. Review each build above: any design error, mis-calibration or wrong sign, with the fix as a formula and lever, ranked by its effect on
   whether policy decisions show in growth.
2. The package gives +8.8% of 1968-71 output over the baseline (8.3-9.4% across start months), roughly 3.5-4% a year against your band of 4.8-6.5% a year (1963-71). Which channels are still too weak? Is the binding limit
   now foreign exchange (traditional exports, no remittance boom before 1972)? What is the smallest defensible change?
3. Export-led investment: should exports raise investment directly (export credit tied to performance, learning by exporting, a higher
   export-sector productivity growth), as in Korea and Taiwan? Give the mechanism, parameters and evidence.
4. Savings and finance: in an independent Kerala, should deposits deepen with branches and insurance faster than in the approved 1961
   state's calibration? Should savings supply affect investment (and how), or is investment demand the right limit?
5. The IMF quota (4 months of imports) and the unattended devaluation rule: are they reasonable defaults for a small 1960s economy?
6. Threshold noise: how should discrete policy rules be smoothed (probabilistic triggers, partial steps, hysteresis) so that results
   respond smoothly to inputs?
7. Updated test bands for 1968-71 means, keeping unemployment loose.

Answer in sections numbered as above, with explicit formulas and lever names and defaults for the YAML file.
