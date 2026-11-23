# Core v3: the rerun of 1961 on the recommended path

**Experiment only. Nothing here is canon.** Branch `exp/core-v3`. Brief: `BRIEF.md` section 13. Assumptions: V3-73 to V3-76 in `ASSUMPTIONS.md`.
Run it from `sim/` with `python -m kerala_sim.core_v3.rerun_1961 20`. The output goes to `core_v3_out/rerun_1961.json`, which is gitignored.

## 1. What was built

| Part | What | Where | V3 |
|---|---|---|---|
| A | The cutover date is now a parameter. The cut label goes in `state.marks["cut_label"]`, and caches and loaders are keyed by cut. A dated overlay sets the ration price and sales tax from the cut World. `rice.crop_real` is rebased to the cut-year crop. The default 1961-12 path is bit-identical. | `cuts.py`, cut-aware loaders in every core, `export.py` | V3-73 |
| B | General elections in v3, run by a steer's `elections` entry. They use the legacy engine's own delimitation, local bodies, formation levers and `run_election`, on the keyed stream `rng("election")`. The legacy ministry rules and the steer's cabinet entries are applied. | `elections_v3.py`, `politics_core.py`, `legislature_core.py` | V3-74 |
| C | The steer adapter, with path `recommended`. New lever `ration.cost_recovery`. Steer opinion events feed the sentiment step, and `forbid` reaches the government agent. The accepted July budget is mapped onto v3 levers. | `steer_v3.py`, `fiscal.py`, `government_core.py` | V3-75 |
| D | The rerun itself: round-3 cores on and off, three decomposition variants, an ensemble of 20 seeds, and a legacy comparison. | `rerun_1961.py` | V3-76 |

**Bit-identity, default cut.** I compared 60 months against HEAD c20dfe11 in three configurations: the default; politics, legislature, government, land and society on; and shocks on with seed 7. GDP, CPI and cover are `==` in every month in all three.

**Tests.** The v3 set gives 113 passed and 1 xfailed. That includes `test_core_v3_cut.py` (3 tests) and `test_core_v3_rerun.py` (3 tests).

## 2. Steer mapping (sim/steer/1961.yaml, path recommended)

| Item | Status | How |
|---|---|---|
| `tax-households-live-1961-07` | dropped | At halt 2, item 7, the user took (b). The recommended (a) keeps the households link in shadow. |
| 3 ration directives (mode 1, Rs 0, reprice monthly) | mapped | `ration.cost_recovery` = 1 from 1961-01. Each month the issue price is set to last month's own unit cost. |
| forbid directive | applied | Goes to the government agent's `_steer_forbid` (legacy B2). |
| 3 pinned bills (reserved seats, Food Security Corporation, Land Reforms) | applied | `leg.introduce` with each bill's own dates. |
| land grievance event | applied | Feeds `inp["events"]` of the sentiment step for its months. |
| 4 cabinet entries | applied | Replace rule in the entry's month. A minister must sit for a governing party. |
| election (February 1961, first past the post) | applied | `ElectionDriver` |
| 3 parliament sessions, stop_at | applied | v3 never halts, so it runs on with the accepted answers. |
| parliament role | not supported | Has no v3 effect. |
| July budget: sales tax 0.04 to 0.05, Plan cap 1,544.5 to 1,748.6 lakh | mapped | `tax.sales.rate` and `plan.scale` from 1961-07. v3's own July step is off for this budget. |
| plantation tax 1 to 2 Rs an acre; agricultural income tax schedule; trimmed heads | not supported | There is no v3 lever. The plantation tax is about Rs 6.6 lakh a year. The agricultural income tax commences 1962-04. |
| rice import floor; the campaign's news events | not supported | v3 uses its own stock rule and has no news. |

**The approved path (7 (b)) gives identical v3 results**, because `tax.links.households.live_from` is not a v3 lever.

## 3. Results, 1961 (seed 1961, shocks off)

| Figure | v3 round-3 on | v3 round-3 off | Legacy 1961 (approved) | Legacy 1960 |
|---|---|---|---|---|
| GDP, sum of months (Rs crore) | 742.1 | 742.1 | 759 | 745 |
| Real output at cut prices (Rs crore) | 733 | 733 | n/a (real growth +1.45%) | 745 |
| CPI, December (1939 = 100) | 467.2 | 467.1 | 426.7 | 433.5 |
| Reserves cover, December (months) | 3.37 | 3.37 | 4.08 | 5.21 |
| Reserves, December (Rs lakh) | 4,719 | | 5,182 | 6,618 |
| Unemployment, December / mean | 8.77% / 8.09% | | 3.70% / 3.37% | |
| Poverty, December | 48.0% | | 40.9% | |
| Revenue excluding ration (Rs lakh) | 4,823 | | 5,269 | 5,160 |
| Spending excluding ration (Rs lakh) | 7,164 | | 8,052 | 6,756 |
| Ration sales / cost (Rs lakh) | 5,688 / 5,765 | | 6,254 / 6,184 | 4,638 / 5,433 |
| Ration price (Rs a maund) | 15.92 at the cut, 18.65 in January, 21.55 in December | | 21.35 from July | |
| Exports / imports (Rs lakh) | 12,795 / 16,341 | | 13,282 / 16,625 | 13,246 / 15,715 |
| Population, December (M) | 22.88 | | 22.89 | 22.42 |
| CBR / CDR per 1,000 | 37.5 / 17.1 | | 36.6 / 15.8 | |
| Approval, December | 27.3% | | 32.9% | |
| Vote intention KSC / CPK, December | 0.38 / 0.32 | | 0.40 / 0.32 | |
| Mandays lost (M) | 1.07 | | | |
| Adult literacy, December | 0.643 | | | |

- **Monthly path.** v3 GDP is 1-8% below 1960 in April to August and above it in September to December. Legacy is above 1960 in every month.
- **Round-3 on and off look the same in one year.** This is by design: each round-3 effect is measured from the cut's own baseline.
- **Ledger checks.** HH-3, I-4 and BoP are all below 1e-11 every month.

### Decomposition (December values, round-3 on, one lever changed each)

| Variant | GDP (Rs crore) | CPI | Cover | Rice price index | Approval |
|---|---|---|---|---|---|
| plain | 742.1 | 467.2 | 3.37 | 1.20 | 27.3% |
| `no_cost_recovery` (no repricing) | 746.5 | 461.4 | 3.22 | 1.22 | 29.3% |
| `neutral_crop` (no real 1961-62 crop fall) | 746.6 | 463.9 | 3.29 | 1.17 | 28.6% |
| `no_budget_map` (v3's own July rule) | 741.5 | 463.8 | 3.45 | | |

- Without cost recovery, the ration runs a deficit of Rs 1,117 lakh.
- Without the budget map, spending excluding ration is Rs 7,063 lakh.

## 4. The election

| | KSC | CPK | League | TTNC | Government |
|---|---|---|---|---|---|
| v3 plain (seed 1961) | 98 | 42 | 11 | 9 | KSC majority, Pattom PM |
| Approved legacy run | 79 | 63 | 9 | 9 | KSC-League coalition, 88 of 160, Pattom PM |
| v3 ensemble of 20 (shocks on): mean (min-max) | 97 (78-110) | 43 (34-64) | 11.1 | | KSC majority in 19 of 20; one hung House, KSC-League |

- **Vote shares (v3 plain):**
  - KSC 44.7%, against 43.3% in the approved run.
  - CPK 30.2%, against 34.7%.
  - Loyalists 6.7% and independents 6.9%.
  - League 4.8%, TTNC 3.7% and KSP 2.2%.
- **Turnout** was 0.768.
- **Delimitation.** The 1951-census map was applied: 13 seats renamed and 14 reserved for the Scheduled Castes.
- **J1 ouster.** E. M. S. Namboodiripad replaced A. K. Gopalan.
- **Cabinet.** Saraswathi Amma took Education and A. Kumaran took Health. Two entries were skipped:
  - S. Sankaran, who has no seat in v3;
  - Ibrahim Saheb, because the League is not in government.
- **Seats lost.** Only one minister lost his seat: R. M. Seethi Moulavi.
- **Bills.**
  - The reserved-seats amendment and the Food Security Corporation became Acts.
  - The Land Reforms Bill is still open, due by 1962-03.
  - The government agent proposed nothing.

## 5. The biggest divergences and why

1. **CPI is +9.5% against legacy, and +7.8% December to December** (legacy was -1.6%). The v3 rise is about 34 points (433.5 to 467.2). It breaks down as follows:
   - **The rice price cycle, about 11 points.** v3's cycle does not close at a December cut. The default cut's first year shows the same drift: CPI +2.6% and rice +10.7%. This is the main source of the gap with legacy.
   - **The real crop fall, about 3.3 points** (`neutral_crop`). The 1961-62 crop is 0.9405 of the year before (988 kt against 1,051 kt).
   - **The July sales tax step, about 3.4 points** (`no_budget_map`). The rate goes from 0.04 to 0.05.
   - **Cost recovery, about 5.8 points** (`no_cost_recovery`). This explains part of the rise from 1960 but not the gap with legacy, because legacy also repriced the ration (Rs 21.35 from July, against v3's 21.55 in December).
   - **Unexplained, about 10 points.** This is not attributed. The variants were run one at a time, so interactions are not separated.
2. **Cover is 3.4 months against 4.1.**
   - Revenue is lower, partly because the plantation tax and heads are not mapped.
   - The rice import bill is higher.
3. **Unemployment is 8.8% against 3.7%.**
   - v3 is calibrated to the NSS 8.8% (V3-47).
   - Hypothesis, not checked: the legacy figure measures a different concept, so this is a calibration gap, not a 1961 effect.
4. **The KSC wins a majority, not the coalition the approved run formed.**
   - The CPK share is 4.5 points lower in v3.
   - Hypothesis, not tested: v3 sentiment carries no campaign news.
   - The ensemble says a majority is the likely result under v3 (19 of 20). The approved hung House sits in v3's lower tail (KSC 78-79).
5. **GDP is 2% lower than legacy, and real output falls 1.6%** (745 to 733 at cut prices). Legacy real growth was +1.45%.
   - With population up about 2%, real output per head falls about 3.6%.
   - The crop fall and the dearer rice account for part of this.
   - **Diagnosis (2026-11-22, `core_v3_out/grow61.py`):**
     - **The cut level, about -1.9 points.** v3's first month (December 1960 rebuilt from the approved World) is 837.9 crore a year against legacy's December 1960 at 853.9. v3 starts 1.9% below the run it continues, so most of the "fall" is in place before January. The cutover is not level-neutral on output: a fault.
     - **The seasonal shape is the same.** The monthly shape sums to 10.496 in v3 1961 against 10.469 in legacy 1960, about +0.3%. Seasonality explains none of the gap.
     - **Underlying growth is about +0.3%, against legacy's +1.45%.** Capacity is not the limit. `prod_core` gives the supply-led sectors 1960's kernel growth (+5.7% weighted) through 1961. Output falls short on the demand side, and April to August runs deepest (July is 0.806 of the cut month, against 0.876 in legacy):
       - the rice crop fall (0.9405 of 1960) and the rice price cycle drift at a December cut, which raise the rice price;
       - dearer rice crowding out other spending: against the cut month, other traditional falls 10.6%, modern manufacturing 10.8%, trade 5% and finance 11%;
       - the July sales tax step and the ration cost recovery, which take more from household spending.
     - **No output was changed.** Builds: (a) make the cutover level-neutral on output; (b) close the rice cycle at December cuts (already listed in section 7). Rerun once both are in.

## 6. Output check against year-annual

- **v3 produces:**
  - population, CBR and CDR, and adult literacy;
  - nominal GDP, real output at cut prices, and income per head;
  - poverty, workers and unemployment;
  - revenue, spending and the deficit;
  - exports, imports, reserves and cover;
  - debt, deposits and loans;
  - rubber, tea and coffee tonnes (December 2,271 / 2,261 / 414);
  - seats, shares and the government.
- **v3 lacks:**
  - urban share;
  - chained real growth with a 1960 base;
  - the econ engine's tax/GDP;
  - rice harvest tonnes (it has only an index);
  - teachers, hospital beds and roads;
  - development projects and jobs (only the gate);
  - sport;
  - Gini;
  - remittances as a separate line;
  - the current account, which is computable but not exported.
- **Backtest against real figures** (research/real/1961.md):

| Figure | Real | v3 | Error |
|---|---|---|---|
| Population | 16.90 M real Kerala × 1.354 (kingdom ratio) = 22.89 M | 22.88 M | about 0% |
| Real growth per head | India NNP per head +0.4% (1961-62) | about -3.6% | about -4 points. India is a guide, not a target. |
| Literacy | 55.1% (5+ basis) | 0.643 adult | not comparable (different basis) |
| Rice crop | 988.2 kt (0.9405 of 1960-61) | an index only | this is an input (`rice.crop_real`), not an output |

- There is no real CPI or budget to backtest against.

## 7. What a real year on v3 still needs

- Campaign and news events in v3 politics.
- Advancing `pw.year` each January. This is not fixed, because it would move the default path.
- A reader for the 1960 export duty flow.
- Closure of the rice price cycle at December cuts.
- A cutover that is level-neutral on output: v3 starts 1.9% below legacy December 1960 (section 5, item 5).
- Levers for the plantation tax and the agricultural income tax, and some form of budget heads.
- The rice import floor.
- Year-annual outputs: urban share, chained real growth, Gini and the services outputs.
- The halt protocol.
- By-elections, the appointment rule for vacant portfolios, and January rolls.

## 8. Open questions for the lead

1. Should the round-3 cores be on by default? In one year they change nothing visible.
2. **Unemployment calibration.** Keep the NSS 8.8% (V3-47), or rebase to the legacy concept so the two can be compared?
3. **The budget.** Should drafted budgets go into steer files, so adapters can read them instead of a hard-coded `BUDGETS`?
4. **Cost-recovery semantics.** v3 reprices to last month's unit cost with no margin. Legacy reprices to its economic-cost line with a handling margin. Which is intended?
5. **Election divergence.** v3 favours a KSC majority, and the approved House is in its tail. Is this a reason to add news events before any v3 election is trusted?

## 9. Rerun with every core on (2026-11-23, after the audit items and the round-12 cores)
Same command and seed (1961, shocks off), at commit e1aa225c: the audit build-now items (V3-245 to V3-251), the FDI core and the seven
round-12 cores (V3-252 to V3-263) and news, all on by default. Suite: 353 passed, 1 xpassed.

| Figure | v3 now | v3 2026-11-22 (section 3) | Legacy 1961 (approved) | Legacy 1960 |
|---|---|---|---|---|
| GDP, sum of months (Rs crore) | 745.8 | 742.1 | 758.8 | 745.0 |
| Real output at cut prices (Rs crore) | 736.6 | 733 | | 745 |
| CPI, December | 461.2 | 467.2 | 426.7 | 433.5 |
| Cover, December (months) | 3.17 | 3.37 | 4.08 | 5.21 |
| Reserves, December (Rs lakh) | 4,628 | 4,719 | 5,182 | 6,618 |
| Unemployment, December / mean | 9.2% / 8.3% | 8.8% / 8.1% | 3.7% | |
| Poverty, December | 46.2% | 48.0% | 40.9% | |
| Revenue / spending excluding ration (Rs lakh) | 4,906 / 7,284 | 4,823 / 7,164 | 5,269 / 8,052 | 5,160 / 6,756 |
| Ration sales / cost (Rs lakh); price in December | 5,594 / 5,645; Rs 20.49 | 5,688 / 5,765; Rs 21.55 | 6,254 / 6,184; Rs 21.35 | |
| Exports / imports (Rs lakh) | 13,245 / 16,771 | 12,795 / 16,341 | 13,282 / 16,625 | 13,246 / 15,715 |
| Population, December (M) | 22.88 | 22.88 | 22.89 | 22.42 |
| Mandays lost (M) | 1.05 | 1.07 | | |
| Approval, December | 29.5% | 27.3% | 32.9% | |
| Election, plain: KSC / CPK / League / TTNC | 95 / 45 / 11 / 9 | 98 / 42 / 11 / 9 | 79 / 63 / 9 / 9 | |
| Ensemble of 20: KSC mean (range); majorities | 94 (74-104); 18 of 20 | 97 (78-110); 19 of 20 | | |

- **Round-3 on against off** is still the same in one year (GDP 745.8 against 745.9, CPI 461.2 against 461.5), as designed.
- **Decomposition** (December CPI / cover): no cost recovery 455.4 / 3.05; neutral crop 459.6 / 3.08; v3's own July rule 457.8 / 3.27.
- **What moved since section 3:** exports are up Rs 450 lakh (export credit and promotion, the sliding duty), CPI is 6 points lower, poverty is
  1.8 points lower; cover is 0.2 months lower (payroll, justice and environment spending deviations, more imports).
- **The gaps that remain.** Correction to section 5.5 (checked 2026-11-23): the cut is level-neutral. v3's cut month is the legacy
  December 1960 exactly (6,982.9 lakh; the 853.9 crore a year quoted in 5.5 was not this series). The gap is the in-year path. v3 against
  legacy 1961, month by month: Jan 0.977, Feb 0.999, Mar 0.992, Apr 0.972, May 0.968, Jun 0.955, Jul 0.921, Aug 0.942, Sep 0.993, Oct 1.030,
  Nov 1.015, Dec 1.027. So legacy's January step (+2.8% on December) is missing, and v3 has a lean-season trough from April to August, when
  dearer rice (cost recovery, the crop fall, the rice cycle at a December cut) squeezes other spending, with a rebound after the harvest.
  Also still open: the unemployment concept (8-9% NSS against legacy 3.7%) and a CPK share 4 points short. The approved House (KSC 79) now
  sits inside the ensemble range (74-104), in its lower tail.
- **Verdict (Claude):** the rerun runs end to end with every core on, the ledgers close and the outputs are within the year-annual's reach.
  It does not reproduce the approved year closely: v3 1961 is a poorer, dearer, lower-cover year than canon (GDP -1.7%, CPI +8%, cover
  -0.9 months), mostly through the lean-season rice squeeze. That is a modelled mechanism, not a fudge to fix, but the rice cycle at a
  December cut (V3-111, held) is an engine fault to fix before a real year runs on v3. Switching the year cycle to v3 is the user's decision.
