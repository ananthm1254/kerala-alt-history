# Core v3 time trial: report on stages 1-4

Branch `exp/core-v3` (experiment, not canon, not merged). Builder: one Sonnet worker. Lead: Claude (Opus). Written by the lead
from the worker's final report (the harness stops subagents from writing report files), with the lead's checks in section 0.

## 0. Lead's checks and real timings
- Tests re-run by the lead after each stage: 19 passed, 1 xfail (`tests/test_core_v3_*.py`, -n auto). `git diff` from stage 0 to
  `f7d0f8bd` touches only `core_v3/`, its tests and `collab/core-v3/`: no legacy engine changed.
- **Real wall-clock** (from the agent run durations, more reliable than the worker's TIMELOG stamps, which run ahead of the
  system clock): lead scoping and brief about 20 min; stages 1-2 48 min; stages 3-4 about 9 min. **About 1 h 20 min in all** for
  about 2,100 lines. Worker tokens: about 610k.
- Not covered: the legislature kernel was **not** wrapped (the brief asked for it); budget and Plan are fixed rules.

## 1. Yearly table, 1962 / 63 / 64 / 65 / 66
Legacy = the existing World run autonomously from the approved 1961-12 state (tag `v3trial-legacy`). Real Kerala = the state, from
`BENCHMARKS-1955-1970.md` (fiscal years against calendar model years: shape checks only).

| Series | v3 | Legacy | Real Kerala (state) |
|---|---|---|---|
| GDP, Rs crore | 743 / 748 / 768 / 802 / 862 | 745 / 777 / 850 / 986 / 1081 | NSDP 432 (1960-61); per head 259 → 291 (1964-65) |
| Real growth % | about 1.6-1.9 a year | 0.6 / 1.3 / 1.8 / 2.8 / 2.1 | |
| CPI, annual mean | 420 / 414 / 425 / 444 / 477 | 446 / 471 / 517 / 563 / 562 | |
| CPI Dec on Dec % | −2.2 / −0.1 / +4.0 / +5.0 / +9.3 | +4 / +8 / +14 / +7 / −7 | CPI-AL +32 over 1960-61 to 1964-65; +13.6 (65-66); +7.3 (66-67) |
| Unemployment % | 4.3 / 4.4 / 4.4 / 4.2 / 4.2 | 5.3 / 7.1 / 8.2 / 9.5 / 10.5 | no series |
| Poverty % | 49.3 / 49.4 / 50.3 / 50.5 / 53.1 | 54.0 / 57.4 / 59.4 / 56.2 / 53.0 | rural 50.3 (61-62), 52.8, 60.7, 70.7 (65-66), 67.1 |
| Reserve cover, Dec, months | 3.19 / 3.37 / 3.40 / 3.21 / 3.77 | 3.31 / 2.44 / 3.63 / 2.51 / 2.35 | India 2.2 (64-65), 2.54 (65-66), comparator only |
| Revenue, Rs crore | 49.8 → 55.6 (+12%) | 53.7 → 86.9 (+62%) | 45.2 (60-61) → 82.1 (65-66) (+81%) |
| Bank credit, Dec, Rs crore | 32.6 → 33.8 | 36.1 → 49.4 | 104 (Dec 1969) |
| Approval % (mean) | 32.6 / 36.5 / 34.8 / 35.6 / 30.7 | 34.6 / 33.0 / 30.5 / 28.2 / 26.6 | |
| Govt net lending, lakh/month | −276 → −532 | −172 → −197 | |
| Notes in circulation, Dec, crore | 96.7 → 173.0 | 88.8 → 110.6 | |

Neither engine reproduces the real 1964-66 food-price squeeze and poverty rise (the kingdom need not, but the shock channel should exist).

## 2. Speed (cProfile, one process)
- Legacy: 93.1 s for 60 months, **about 18.6 s per simulated year**.
- v3 with politics: 7.7 s (about 1.5 s a year), nearly all of it in the wrapped, unchanged PoliticalWorld kernel.
- v3 economy alone: 0.067 s for 60 months (about 0.013 s a year).
- Not like for like: legacy runs the many engines the slice leaves out. A full v3 will be as slow as the heavy kernels it keeps.

## 3. Cutover (no jump?)
Compared with the same month of 1961 (GDP, poverty and reserve cover are seasonal): GDP within 2%, CPI within 5% (1961 CPI was
falling), unemployment +0.3-0.4 points, poverty within 1.5 points. Reserve cover: v3 3.46 / 3.05 / 2.97 in Jan-Mar 1962 against
legacy 3.37 / 2.93 / 2.78, so **no cutover jump**. The 4.08 at December 1961 is a seasonal high in both engines.

## 4. Findings
1. **Inflation by 1966 is mainly a v3 artefact of the fiscal rule.** v3 revenue rises only 12% in four years (legacy 62%, real
   81%) while spending follows prices, so the deficit widens and is about 75% monetised (notes +79%). Diagnostics: switching off
   budget indexation and pay growth gives 1966 CPI +6.1%; halving the Plan +4.9%. Fix: tax buoyancy (elasticity about 1.0-1.2 on
   the nominal base), a transfer lever and a budget step.
2. **Reserve cover**: no cutover error (above), but v3 is too calm: legacy touches the 2.5-month halt level in 1963, 1965 and 1966;
   v3 never does (no rice-import shock).
3. **Unemployment** too low and flat (4.2-4.4% against legacy 5-10.5%).
4. **Credit/deposit ratio** drifts 0.31 → 0.16 (an xfail test records it).
5. **Owner and business approval** sit at the 0.02 floor.
6. Bank Rate and SLR steps exist as levers but are not wired; no central rice allotment channel.

Fixed during the build (ASSUMPTIONS V3-9..35): a deflation spiral from an additive demand residual; December calibrated as a normal
month; a dead open-market-sale branch; the cover rule firing at cutover; pass-through cancelled by the demand term; a divide by zero
on empty cells in politics.

## 5. Extrapolation to full coverage
The slice is about 2,100 lines against about 22,100 lines in 77 legacy engine files. If v3 stays about 10:1 more compact on what it
replaces (8-11k lines), the worker's estimate is **6-10 h wall-clock (15 h pessimistic)** including calibration, review and
orchestration. The lead's view: the code is the cheap part. The slice took 1 h 20 min, but its numbers are not yet as good as
legacy's on revenue, unemployment and shocks. **Calibrating to parity with the approved 1952-61 history is the real cost**, likely
several times the build time, and was not measured here. The legislature, land and caste kernels should be wrapped, not rewritten.

## 6. Lead's verdict so far
- Gemini's riskiest claim, one monthly stock-flow-consistent loop with no jump at cutover, **holds**: the ledger invariants close
  to 1e-14, and the cutover matches legacy month by month.
- Speed: legacy's 18.6 s per year is not a bottleneck for a year-at-a-time cycle; v3's speed gain matters for ensembles (30-100
  seeds), not for the main run.
- Recommended path: keep legacy as canon; grow v3 on this branch as a shadow economy, fix findings 1-5, then compare over 1962-66
  again before any decision.

## 7. Stage 5 (enhancements, brief section 7)
Not started at the time of writing; see TIMELOG.

## 8. Full rebuild, domain 1 (commits 2fb256c1..6cf3da1a; lead re-ran tests: 24 passed, 1 xfail; nothing outside v3 changed)
Real time: about 5.5 min of worker time. Built: tax buoyancy (1.1) plus a July rate step toward a 2.5%-of-GDP deficit target
(V3-36); rice supply trend and a dated central-allotment cap on the ration (V3-37, a **guessed schedule** that imports the real
1964-66 shock: lever, not canon); unemployment from trailing real growth (V3-38). COVERAGE.md: 79 engine keys (36 replaced at slice
level, 13 wrapped, 30 held). GEMINI-QUESTIONS.md started.

| 1962-66 | v3 | legacy |
|---|---|---|
| Unemployment % | 4.8 / 6.0 / 6.8 / 6.9 / 9.3 | 5.3 / 7.1 / 8.2 / 9.5 / 10.5 (band met, <3 pts) |
| Revenue, Rs crore | 52.9 → 68.1 (+29%) | 53.7 → 86.9 (+62%) (not met) |
| Notes Dec, crore | 95 → 136 (+43%) | 89 → 111 (+25%) |
| CPI Dec | 417 / 412 / 417 / 426 / 446 | 445 / 482 / 548 / 587 / 545 |
| GDP, Rs crore | 743 → 780 | 745 → 1081 |
| Poverty % | 49.4 → 57.2 | 54.0 → 53.0 |
| Reserve cover Dec | 3.20 / 3.37 / 3.17 / 3.80 / 2.92 | 3.31 / 2.44 / 3.63 / 2.51 / 2.35 |

**Lead's reading:** monetisation is tamed, unemployment now has the right shape, but the gap has moved: v3 has **no real-growth
driver** (no capital accumulation or productivity trend), so nominal GDP and revenue lag, and there is no wage-price loop for a
1964-66 price spiral. Next fix before other domains: wrap the prod kernel for capacity growth (domain 5 kernel wraps, brought
forward) and add a wage-indexation lever.

## 9. Growth step (commit ce4981bf; lead re-ran tests: 29 passed, 1 xfail; no legacy file changed)
Built: `prod_core.py` wraps the legacy prod kernel (stepped each December from the v3 state; sector value-added growth sets next
year's monthly capacity, V3-39); a July wage-indexation lever (V3-40); absorb_growth 10 → 2.

| 1962-66 | v3 | legacy |
|---|---|---|
| Real growth % | −1.6 / 2.8 / 3.0 / 1.8 / 0.1 (mean 1.2) | 0.6 / 1.3 / 1.8 / 2.8 / 2.1 (mean 1.7) |
| Nominal GDP | +6.6% | +45% |
| Revenue | +41% | +62% |
| CPI Dec | 416 → 455 | 445 → 545 (peak 587) |
| Unemployment % | 4.9 → 8.0 | 5.3 → 10.5 |

**Lead's reading:** real growth now exists, at about the legacy mean. The remaining macro gap is **prices**: v3 prices follow
demand-supply and border prices, not unit cost, so wage indexation does not feed through and there is no 1962-66 inflation. This
is a design question (a cost-push mark-up rule for non-tradables) and goes to Gemini (Neon) in the morning, not overnight.
Speed: 0.3 s per 60 months for the economy (kernel steps), 8 s with politics.

## 10. Domain 2: legislature and Acts (commit 684693d5; lead re-ran tests: 35 passed, 1 xfail; no legacy file changed)
Built: `legislature_core.py` wraps the legacy Legislature kernel (monthly, keyed RNG, off by default) and the D28 Acts contract as a
library (V3-41). Bills enter by `introduce()` or a steering file; passed Acts apply from the next month; `set_param` hits v3 levers
by legacy name; `institution`/`programme` costs go into Plan spending; `switch`/`build` and unknown levers are logged "held".
Tests: a sales-tax Act is assessed from the month after passage (C7 via an Act); a failed bill changes nothing; steering
`set_param`; held effects; programme cost; determinism.

Open: (1) the government agent does not yet propose bills; (2) the House does not re-sync with politics_core after an election
(the two drift apart): **must be fixed before any election year**; (3) ordinances, the Senate and pinned-bill seat effects not wired;
(4) `switch`/`build` effects wait for later domains.

## 11. Overnight step 3 (commits 9323abf7, cc4a5b37, 75e438c2; lead re-ran tests: 46 passed, 1 xfail; no legacy file changed)
- **House sync and government agent** (V3-42): the House is rebuilt from politics_core's members after any change (one source of
  seats); the legacy government agent is wrapped behind a facade of the World (channels v3 lacks read as false). In a 30-month
  test it proposed a sales-tax Act (passed) and executive tax and wage-floor steps. Opt-in.
- **Cohort demography** (V3-43): the legacy kernel steps the full grid monthly; population 1962-66 within 0.08% of legacy each year.
  Held: offset re-solve, migration, event deaths, health and education links. Side effect: unemployment 4.8 → 7.4 (legacy 5.3 →
  10.5); v3's fixed participation rate misses legacy's age-structure growth of the labour force.
- **Land and society** (V3-44, opt-in): land kernel wrapped (tenant households within 4% of legacy; the land price index is
  volatile because a deposit-change proxy stands in for saving growth); society year step wrapped (literacy within 2.3 points).
  `society_v2`, `community` and `identity` are held: they read many World channels with no pure step and need a facade.

Coverage now: 79 engine keys, 33 replaced (slice level), 13 wrapped, 33 held.

## 12. Where the overnight work stops (lead, 2026-11-22 morning)
Done overnight: domain 1 fixes, the growth step, domain 2, House sync and the government agent, and the demography, land and society
wraps. Total worker time about 31 minutes overnight (5.5 + 3.4 + 6.5 + 16 min) on top of the 1 h 20 min trial; tests 46 passed.

Main open gaps, in order: (1) **prices** (no cost-push; nominal GDP +7% against legacy +45%), a design question for Gemini (Neon);
(2) labour-force participation by age (unemployment shape); (3) community/identity facade; (4) the land price proxy; (5) the
domains needing new data or design: agriculture detail, India as a neighbour, the real exchange rate, the blueprint gate, interest
groups, informal credit, then the minor domains and the parity run. Questions for Gemini are in GEMINI-QUESTIONS.md.

## 13. Step 4: price formation and Hydrogen recalibration (2026-11-22)

Inputs: `gemini/NEON-PRICE-FORMATION.md` and `gemini/HYDROGEN-KERALA-1960-67.md`. Commits d546e015, 698d4234, ee399f3c; the worker took about 9.4 min and 409k tokens.
Lead check: 51 tests passed and 1 xfail (re-run by the lead). No file outside the v3 paths changed. Ledger residual is at most 2e-14. Speed is about 0.9 s per year with politics, land and society on.

**Built:**
- Neon's price formation (V3-45):
  - rice is a flex price, with a dated Food Zone wedge;
  - the demand-led sectors take a cost-push mark-up (80/20 blend with demand-supply);
  - wages follow inflation through an EMA (beta 0.70);
  - the CPI is geometric.
- Recalibration with levers only (V3-46 and V3-47):
  - Hydrogen's rice output, central allotment, ration price and ration cut;
  - unemployment set to 8.8% at the cutover, with participation by age from the 1961 Census;
  - sales tax 2 → 3% from April 1963;
  - the land price base.
- The finding behind the stickiness: v3 had **no wage-to-price channel at all**. The food weight was not the cause.

| 1962-66 | v3 | legacy | real (Hydrogen) |
|---|---|---|---|
| Real growth % | -2.2, 4.2, 2.1, -2.3, -0.9 | 0.6, 1.3, 1.8, 2.8, 2.1 | 2.2, 3.7, 3.3, 3.0, 1.5 |
| CPI Dec (1939=100) | 424 → 481 | 446 → 545 | 494 → 673 (1961-62 to 1966-67) |
| Unemployment % | 8.1 → 10.5 | 5.3 → 10.5 | 8.8 (1960-61), 9.0 (1965-66) |
| Rice price (1961=1) | 1.22 by 1966 | none | 2.34 by 1966 |
| Land price index | 114 by 1966 | 151 | about 200 |
| Revenue Rs cr | 51.9 → 65.2 | 53.7 → 86.9 | not comparable |

**Better:** the unemployment level and shape, the wage-price loop, and the sales-tax step.

**Not reached, and not forced:**
- **The food shortage.** The real 1964-66 shortfall, ration quantities asked against those given, has no counterpart in v3's rice balance. So rice prices rise 22% against the real 134%, and the CPI rises 13% against the real 50-60%.
- **The land price.**

**Regression:** real growth is now about zero. Two causes:
1. a first-year artefact (-2.2% in 1962);
2. the growth step feeds v3's own negative growth back into the prod kernel, which amplifies the harvest shocks.

**Open design questions (the lead's view):**
1. Add an unmet-ration requirement to the rice balance: the ration need grows with the November 1964 universal ration, and the shortfall drives the open-market price. This is the missing shortage mechanism, and it is a small structural addition.
2. Break the loop from growth back to kernel inputs: feed the kernel from the legacy-style input path or a smoothed trend, not from v3's own monthly growth. Also fix the base of the first year.

## 14. Step 5: rice shortage and growth loop (2026-11-22)

Commits 4c7bbb9c (V3-48) and ddd2cd7b (V3-49). The worker took about 4.7 min. Lead check: 57 tests passed and 1 xfail, re-run by the lead; no file outside the v3 paths changed; the ledger residual is at most 6.6e-14; about 0.9 s per year.

**Built:**
- **Ration requirement and procurement** (dated `ration.oz_day` and `ration.coverage`). The unmet need is bought in the open market, so the ledger and total consumption are unchanged.
- **The growth input to the prod kernel** now comes from the December change in a 12-month EMA of v3 real output, clipped to -5..+8%. 1962 takes the legacy 1961 growth, which removes the first-year artefact.

| 1962-66 | v3 | legacy | real (Hydrogen) |
|---|---|---|---|
| Real growth % (kernel input) | 1.5, 0.3, 1.4, -2.8, -1.8 | 0.6, 1.3, 1.8, 2.8, 2.1 | 2.2, 3.7, 3.3, 3.0, 1.5 |
| CPI Dec | 424 → 435 | 446 → 545 | +50% by 1965-66 |
| Rice price (1961=1) | 0.94-1.02 | none | 2.34 by 1966 |
| Unemployment % | 8.1 → 10.8 | 5.3 → 10.5 | about 9 |
| Land price index | 99 by 1966 | 151 | about 200 |

**Still flat:** the rice price, and so the CPI. The worker traced it to the cutover calibration of rice, not to the levers:
1. In the 1961 rice balance, output equals demand. No supply comes from outside, so the end of private inflows in October 1964 has nothing to cut. Real Kerala in 1961 drew 2.45 lakh t from the centre on top of 10 lakh t of its own crop, plus private inflows from the Southern Zone.
2. The ration price equals the open price (21.33 against 21.35). Real 1961 prices were Rs 54 on the ration against Rs 63.5 in the open market, about 15% apart. With no gap, a bigger ration just adds cheap supply.
3. Rice spending is a share of the budget, so the unmet ration need moves money between goods instead of adding demand.

**Growth:** v3 real growth is still below both legacy and the real figures, falling to about -2% in the 1965-66 drought. Non-rice sectors grow weakly.

**Design question for the user:** recalibrate the cutover rice balance? Demand would equal the crop plus private inflow from India (in the BoP), and the open price would sit about 15% above the ration price. Then the October 1964 zone closure and the shortfall can raise prices. The lead recommends it. It changes only the v3 cutover calibration, not legacy or canon.

## 15. Step 6 item 1: India as a rice supplier (2026-11-22)

Commit 61a9f1f0 (V3-50), from a fresh worker. The worker ran out of context after this item.

**Built** (`india.py`):
- India's harvest anomaly, relations and stress drive its rice quota (with a drought ban), border friction and a tariff on Kerala's exports.
- An arbitrage leg brings rice in from India at the landed price.
- A rest-of-world leg arrives with a two-month lag.
- PL 480 wheat fills the unmet ration.
- The 1964 zone closure maps to `india.q_bar` and `india.f_bar`; statutory rationing from 24 Oct 1965.

**Lead check:** 61 passed and 1 xfail. One test failed: the zone-wedge price test. Item 1 removed the wedge, so the test is stale; the next worker retargets it.

**Result:** the rice price is still flat (0.97-1.12 against Hydrogen's 2.34 by 1966). The cause is nominal staple demand that is close to unit-elastic: it absorbs any physical shortage. Central rice and wheat also fill the ration requirement.

**Lead decisions:**
1. Give rice a Stone-Geary subsistence quantity (price elasticity about 0.2-0.4) and let the black-market premium come from the flex price.
2. Keep `india.settle_share` at 1.0.
3. Keep the anchor release as a lever.

**Unverified estimates to confirm:**
- `india.leg_lakh_t` = 5;
- India's harvest path for 1965-66 and its relative rice prices.

Next worker (step 6b): the test fix, inelastic staples, the banking levers, informal credit. After that: the project gate, the RER and Dutch disease, interest-group clout, and the parity run.

## 16. Step 6b: staple demand, banking levers, informal credit (2026-11-22)
Commits 2068c17e to cea623fc. Claude's check: `tests -k core_v3` gives 71 passed and 1 xfailed. Only core_v3 code, the levers, tests and the collab notes changed.

**Items**
- **Item 0:** the food-zone test is retargeted to `india.q_bar`.
- **Item 1 (V3-51):** Stone-Geary rice subsistence. `hh.sub_share` is 0.5, which gives a rice own-price elasticity of 0.28 (it was 0.59). The cutover is unchanged.
- **Item 2 (V3-52):**
  - The Bank Rate is dated (4.0, 4.5, 5.0, 6.0%), with the lending-rate ceilings (9% from 1964-09, 10% from 1965-02), CRR 3% from 1962-09 and SLR 25% from 1964-09.
  - The spreads are re-solved against the 4% Bank Rate, so the cutover rates are unchanged.
- **Item 3 (V3-53):**
  - A new INF sector on the signed balance sheet: chitties, informal loans and moneylender net worth.
  - The informal share is 0.80 at the cutover (AIRDIS) and drifts to 0.77. The informal rate is 22-28%.
  - Its feedback on the macro run is negligible.

**Rice price and CPI** (rice: 1961 = 1)

| | 1962 | 1963 | 1964 | 1965 | 1966 |
|---|---|---|---|---|---|
| Hydrogen rice | 1.03 | 1.08 | 1.33 | 1.86 | 2.34 |
| v3 rice | 1.02 | 1.05 | 1.12 | 1.16 | 1.16 |
| v3 CPI | 427.0 | 437.8 | 456.2 | 474.7 | 477.5 |

The v3 CPI rises 12.6% from the cutover to 1966, against about 50% in CPI-AL.

**Findings**
1. **The gap is supply-side.** Central rice and wheat (about +900 kt a year) exceed the lost private inflow (about 500 kt), so there is no physical shortage. At `india.leg_lakh_t` 7 the 1966 rice price is 1.42. Next, review the 1964-65 central allotment path, `india.p_rel` and the home crop against Hydrogen, not demand.
2. **The cover rule's `bank_rate_add` stacks on the dated Bank Rate.** This partly double-counts the 1962-66 tightening, and it is the only reason the ceilings bind. Proposal: retire the cover-rule rate steps while the Bank Rate is dated.
3. **The informal debt level is thin** (Rs 5.4 crore), because the model's formal household debt is small. Only the 80% share is anchored.
4. **Real growth is still weak** (1965 is −7% in real terms). This comes from the V3-49 kernel input, still open.

## 17. Step 6c: project gate, real exchange rate, group clout, cover switch, parity (2026-11-22)
Commits up to 32968f9a (V3-55 to V3-59). Claude's check: `tests -k core_v3` gives 82 passed and 1 xfailed. Only core_v3 code, the levers, tests and the collab notes changed.

**Built**
- **Project gate** (`project_gate.py`, `gate.*`).
  - Rolling generic programmes per Plan sector, with FX, skill and finance rationing, overhead burn and the zombie freeze. Capital counts in the kernel at completion.
  - It is neutral when it does not bind. It first binds in late 1965, and the Plan freezes to overhead by 1967-01 when free reserves reach 0.
- **Real exchange rate** (`rer.py`, `rer.*`).
  - q, the tradable margin, the export response (q/q0)^0.85, the wage spillover, a remittance NT share (dormant) and labour composition. The crawl and sterilisation are off.
  - It raises the 1966 CPI from 519 to 531.
  - The devaluation test band is now 0.06-0.20 with the channels on, and the old 0.06-0.14 with them off.
- **Group clout** (`groups_core.py`): off by default. It only biases the government agent's choice, and the vote is untouched.
- **Cover-rule switch** (`rbk.cover_rate_steps`): default 1.

**Parity, 1962-66** (full table in V3-59)

| | 1963 | 1964 | 1965 | 1966 |
|---|---|---|---|---|
| Real growth, v3 | +5.5% | +3.5% | −4.2% | −1.1% |
| Real growth, legacy | +1.3% | +1.7% | +2.8% | +2.1% |
| Real growth, Hydrogen | +3.7% | +3.3% | +3.0% | +1.5% |
| Rice price, v3 | 1.04 | 1.13 | 1.27 | 1.46 |
| Rice price, Hydrogen | 1.08 | 1.33 | 1.86 | 2.34 |

- The v3 CPI is 1.254 by 1966 (1961-12 = 1).
- Unemployment is 8.3-10.5%, close to Hydrogen.

**Claude's reading**
1. **The 1965 rice crop fall is real:** Hydrogen's rice output goes from 11.21 to 9.97 lakh t, −11%. But it costs v3 about 2.6 points of GDP, which implies rice is about a fifth of output, while Hydrogen's whole agriculture NSDP fell only 0.9%. Check rice's weight in the v3 production table against Kerala's NSDP share when the crop layer is built.
2. **`prod.trend_ex_rice`:** the growth kernel should not extrapolate a harvest shock into capacity. Recommend default 1, which gives +1.0 point in 1965 and +0.8 in 1966.
3. **Cover-rule steps:** they double-count the dated Bank Rate. Recommend default 0, which gives a 1966 CPI about 3% lower and no ceiling binds.
4. **Ration scale:** the model's 1961 ration (1.09 Mt a year, 0.87 Mt home-procured) is 3.5-4.7 times real Kerala's PDS (0.23 Mt; 0.31 Mt at kingdom scale). `rice.allotment` and `ration.wheat_allot` are effectively in real-Kerala tonnes. This is the same question as the legacy 1950s ration size, and the user decides it before any rice recalibration.
5. **Labour reallocation** has no output effect, because v3 output does not depend on employment. That is for the crop and commodity layer.
6. **Estimates needing data:** the gate's skill stocks, the 12-month FX horizon and the programme build times.

## 18. Crop layer and the round-3 engines (2026-11-22)
**Crop layer** (commits 80be0721, 0572acfc, b9f42ff8; V3-62 to V3-67; CROP-LAYER.md section 8): rice by agricultural year with the paddy
share, the wrapped legacy plantations vintages and coconut vintages. `crop.on` = 1 by default (user, V3-67).

**Round-3 engines** (commits b9957c05, 4cfe1767, f70e99b4, c66e6100, 8d458c47, 1bf7ee8a; V3-68 to V3-72; ROUND3-ENGINES.md). All four are off
by default; with them off, 60 default months equal cf43f2fd (the commit before round 3) with `==`. Suite: 107 passed, 1 xfailed.

| Core | Switch | What it does when on | Measured, 1962-66 |
|---|---|---|---|
| `labour_core` | `labour.on` | union units (the legacy eight plus construction, headload, agriculture), disputes, lockouts, DA, gheraos, militancy reputation; union wages replace the general index for their share | mandays lost 1.15 to 2.11 M a year; 1966 CPI 502.9 (488.4 off; real 506); real GDP -1.05% in 1966 |
| `statecap_core` | `statecap.on` | reporter: capacity, corruption, per-Act coverage, litigation freezes, PDS leakage, Plan absorption | changes nothing; A 0.55, K 0.30 to 0.34, PDS leakage 0.184 |
| `diffusion_core` | `diffusion.on` | adoption of seven methods on taluk slots, policy path against a 1961-policy reference | default levers move GDP about 0.1%; extension 1 and a 30% subsidy: rice x1.017, fisheries x1.077, GDP +0.8% |
| `culture_core` | `culture.on` | indicators only (cinema, press, libraries, books, troupes); unnamed events in ensembles | halls 340 to 306, libraries 3,520 to 4,141, about 7 films a year |

**Held for the user:** which cores to switch on; `statecap.gate` (applying Acts' gated values); nokkukooli, strike pay and capital flight
as money; diffusion capex and subsidy posts. **Logged, not fixed:** coir capital flight also cuts the palms the crop layer owns (does not
fire before 1967); culture halls have no growth trend.

## Health and education (step 6b, V3-79 to V3-84; HEALTH-EDUCATION.md)

| Core | Lever | What it does | Measured (1961-12 cut, 120 months, on) |
|---|---|---|---|
| `health_core` | `health.on` (1) | mortality by age and division from access, water, nutrition, women's literacy, income and epidemics; fertility from schooling, infant survival and family-planning outlay; capital via the Plan's completions; staff pay deviation posted | IMR 93 to 86, CBR 36.5 to 33.9, CDR 17 to 15.6 (real 58, 31.1, 9.0 in 1971) |
| `education_core` | `education.on` (1) | enrolment by stage and sex, teachers, aided rules, literacy cohort stock, colleges and graduate unemployment; literacy ratio read by five cores | 5+ literacy 53.8 to 59.4 (real 69.8), GER UP 56, HS 29 |

Off (both levers 0) is bit-identical; month 1 is neutral when on. **Held:** provider logit and fees, imported drugs and campaign costs as money, filaria and h_prod, skill emigration, aided money routing. **Gaps:** the baseline's mid-1960s Plan stall freezes capital after 1966; real drivers (family planning, NSEP) are dated levers, not defaults.

- **Stall fix (V3-85 to V3-91, STALL-FIX.md):** reserve floor with tiered import rationing, the unattended devaluation and stabilisation-credit rule (Neon round 10 stages), recorded world prices, the Second Plan's six works carried across the cutover, a placeholder next plan, productivity, export and investment drivers. 1965-71 real growth +1.3% to +1.9% a year, per head -0.5% to 0.0%; reserves never below the floor. Still well short of Malaysia-like growth: see STALL-FIX.md.
- **Growth 2 (V3-92 to V3-98, GROWTH-2.md):** the Plan's gate follows the reserve above the floor (smooth FX factor), the peg is also realigned on real-exchange-rate overvaluation, external credit with terms (IMF stand-by tranche, Western project credit) and a dated FDI inflow as levers, Kaleckian private investment (ramp, finance and machinery caps), a Lewis wage regime. 1965-71 real growth +1.9% to +2.2% a year; the Plan no longer idles in 1967-69; inflation (rice block) and the real exchange rate are the binding constraints. Off path bit-identical to 5a981d46.
