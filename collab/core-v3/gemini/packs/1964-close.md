# Engine data pack: the close of 1964

*Run `v3-1964-01_1964-12-steer-s1964`. Figures are the engines'; the year is canon once the user approves it.*

## 1. The year against the years before

| Figure | 1964 |
|---|---:|
| Output, month (Rs lakh) (year total) | 83,810 |
| Consumer prices (1939=100) (December) | 454.5 |
| Unemployment % (year mean) | 7.37 |
| Poverty % (year mean) | 52.0 |
| Population (M) (December) | 24.4 |
| Reserves (Rs lakh) (December) | 8,196 |
| Reserve cover (months) (December) | 4.58 |
| Exports (Rs lakh) (year total) | 21,363 |
| Imports (Rs lakh) (year total) | 24,680 |
| Revenue (Rs lakh) (year total) | 9,715 |
| Deficit (Rs lakh) (year total) | 3,105 |
| Bank loans (Rs lakh) (December) | 11,972 |
| Food Corporation cash (Rs lakh) (December) | 116.8 |
| Food Corporation debt (Rs lakh) (December) | 0.00 |
| Government approval % (December) | 39.0 |
| Intention KSC % (December) | 40.9 |
| Intention CPK % (December) | 32.4 |
| Adult literacy (December) | 0.67 |

## 2. The year's annual table (tools/year_annual.py)

```
Source: `v3-1964-01_1964-12-steer-s1964` against `v3-1963-01_1963-12-steer-s1963`

| Engine | 1963 | 1964 | Note |
|---|---:|---:|---|
| Population, December (M) | 23.77 | **24.36** | mean for the year 24.09 M |
| Birth rate / death rate, per 1,000 | 33.1 / 11.9 | **32.7 / 8.4** | births 787,106, deaths 202,526 |
| Adult literacy | 64.9% | **67.0%** | Women 5+ 47.5%, Men 5+ 66.2% |
| Urban share | 15.8% | **16.0%** | |
| GDP, current prices (Rs crore) | 760.7 | **838.1** | consumer index December 454.5 (1939 = 100) |
| Real growth (total, chained) | —% | **6.35%** |  |
| Real income per head | — | **+3.9%** | population growth 2.32% |
| Income per head, current prices (Rs) | 323 | **348** | GDP over mean population |
| Poverty headcount | 41.0% | **42.3%** | |
| Workers (thousand) | — | **—** | no v3 owner under the Rust engine |
| Tax / GDP | 8.69% | **10.45%** | |
| Overall budget balance / GDP | -3.43% | **-3.71%** | debt 28.9% of GDP |
| Exports / imports, % of GDP | 22.2 / 28.6 | **25.5 / 28.7** | current account -2.27% |
| Plantations, % of GDP | — | **—** | no v3 owner under the Rust engine; output in tonnes below |
| Rice harvest (t) | 749,425 | **779,178** | rice (Rust paddy x milling ratio, A6) 779,178 |
| Rubber / tea / coffee output (t, December) | 2,723 / 2,362 / 484 | **3,124 / 2,400 / 509** | |
| Teachers / hospital beds / road miles | 142,557 / 21,709 / — | **147,413 / 22,717 / —** | pipeline:  |
| Development projects open / jobs | — / — | **— / —** | no v3 owner under the Rust engine |

National accounts (Rs lakh; 1964: Rust month outputs (months.json rs); 1963: Rust month outputs (months.json rs))

| Account | 1963 | 1964 | Note |
|---|---:|---:|---|
| Exports | 16,888 | **21,363** | 25.5% of GDP |
| Imports | 21,721 | **24,022** | 28.7% of GDP |
| Trade balance | -4,833 | **-2,659** |  |
| Remittances | 1,650 | **1,682** |  |
| Current account | -3,790 | **-1,902** | owner: accounts; econ's planned figure -2.27% of GDP; realised -2.3% of GDP |
| Capital account | — | **3,930** | v3 years: derived, the change in reserves less the current account (carries the cutover's reserve restatement) |
| Change in reserves | — | **2,028** | from the second month the accounts cover |
| Government revenue | 7,654 | **9,715** | 11.6% of GDP |
| Government spending | 10,267 | **12,821** | 15.3% of GDP |
| Government net lending | -2,613 | **-3,105** | owner: accounts; econ's planned overall balance -3.71% of GDP; realised -3.7% of GDP |
| Household balance (receipts less payments posted) | — | **—** | no v3 owner under the Rust engine |
| RBK reserves, December | 6,168 | **8,196** | owner: ledger; econ's own (synced each January from 1958): 8,196 |
| Public debt, domestic | 17,970 | **19,907** |  |
| Public debt, external | 3,218 | **4,318** | total 28.9% of GDP; econ: 28.9% of GDP |
| Bank deposits / loans | 22,318 | **27,625** | loans 13,343 |
| Poverty, cells (12-month mean, %) | 41.0 | **42.3** | December 40.8; series break from 1955 (the year page uses the mean); econ: 42.3 |
| Gini, cells (December) | 0.190 | **0.184** | econ: 0.184 |
| Unemployment, labour engine (year mean, %) | 7.8 | **7.4** | econ: 7.4 |

```

## 3. The run review

# 1964 run review (skill run-review; v3 with the Rust engine, mode 2)

Run `v3-1964-01_1964-12-steer-s1964` (seed 1964, path approved; the steer approved 2026-12-07 on Gemini's G1-G10). Rerun r2 on
2026-12-07 from January, with the RBK holds (R1), and r3 with the family-planning hold (C1). The earlier runs are archived as
`runs/_archive_v3-1964-01_1964-12-steer-s1964-r1-rbkcut` and `-r2-fpstep`. Figures are r3's. Checks: 0 errors and 1 warning (the registry has no death dates). All 114 steer
items applied. Figures are Rust's unless stated. Halts: May (strain), June (budget) and the planned November stop (the Food Zone), answered
from Gemini's 1964-halt-05, -06 and -11. Triage: **builds** (the 1965 file), **canon** (the user), **accept** (with page wording).

| # | Finding | Class | Triage |
|---|---|---|---|
| R1 | **Automatic Bank Rate cut.** The lever table carried India's RBI dates (5.0% from September 1964, 6.0% from February 1965, and the 9%/10% advance-rate ceilings). They overrode the Kingdom's decided 5.5% in September. User: "RBK lever change and significant decisions shouldn't be automatic but should go by the user". The steer holds 5.5% with no ceiling, and the year was rerun from January. Every halt outcome held, and output is unchanged to the rupee | engine fault (policy lever on a real-record date) | fixed in the steer; builds **B3** (every dated Kingdom decision goes to the user) |
| R2 | **Halt answers took.** In December the levers stand as decided: the conciliatory package from June (`strain.acts`); the reshuffle (V. T. Joseph Joseph, Local Administration, sworn in in July); the steady budget (the Finance Act, Act 14, carries no new rates); women's paid work and the Food Security Corporation's grant and buffer from July; wheat on the ration from December (10% subsidy, 60% cover); the cashew wage rise cancelled; the FTZ holiday at 60 months from 1966 | check | accept |
| R3 | **The birth rate fell from 33.1 to 29.9 in a step in January** (births 65,200 a month in December 1963, 59,700 in January 1964). Cause: the family-planning outlay index's real-record date (`health.fp_index` 2.0 to 3.5 from 1964-01). That date is the Kingdom's own decision, set automatically, the same fault as R1. A 3-point fall in one year is too fast for 1964 (real Kerala was about 34-35, estimate) | engine fault (R1's kind) | **C1: held and rerun (r3)**; birth rate 32.7 |
| R4 | **The death rate fell from 11.9 to 8.4** (deaths 23,200 a month to 16,700 in January). This is the user's A13 (a): the mortality recalibration by sex applies in full from 1964-01 (V3-441), with life expectancy about 61. It is a level reset, not a real fall. 8.4 is below real Kerala's figure for the mid-1960s (about 11, estimate) | calibration (decided) | **canon C2** (page wording) |
| R5 | **Two poverty series.** The A11 annual measure (NSS-anchored, the one Gemini and the packs use) gives **52.0%** (year mean 51.9%). The continuing cell series gives 42.2% (1963: 41.0%). The A11 measure has no 1963 value in the run | reporting | accept. Page: 52.0% on the revised series from 1964; on the old series 42.2% against 41.0%. A label fault in the pack was fixed in June |
| R6 | **Urban share swings with the seasons:** 15.9% in January, 15.2% in June, 16.0% in December, with the same pattern in 1963 (15.1% in June, 15.8% in December). The urban core moves people with the monsoon season. Gemini's questions about it in June and November | accept | Page: December figures only (16.0%, 15.8% in 1963) |
| R7 | **Educated unemployment** barely moves (13.9% in June, 13.7% in December). General unemployment fell from 5.9% to 5.1%. The engine's educated pool grows with the school output while jobs for matriculates grow slowly | accept (open) | builds A10 (education rest) carries it |
| R8 | **Bank credit +46%** (loans Rs 9,149 to 13,343 lakh) against the ceiling's intent. The 1963 overshoot again | engine fault | builds A5 stands. Page: "bank lending grew by nearly half as the Plan's projects, the cluster firms and the Development Bank drew credit" |
| R9 | **Acts.** 36 Acts, in order of assent and numbered at assent (the 1964 builds' A28 works). The kernel's routine fill is heavy: five Public Health amendments and four Essential Commodities (Control) Acts. The agent's flags (sales tax, excise, agricultural income tax, plantation tax, the Kudikidappukar private member's bill) were all dropped, and none was enacted | accept | Page: name the Acts with content; the routine ones as a count |
| R10 | **People.** The Speaker, P. T. Madhavi (Neyyattinkara), died in January; K. A. Kunhan (KSC, Adoor) was elected Speaker; G. Jacob Chacko (KSC) won the Neyyattinkara by-election in July. The Kongad member died in October; the by-election falls in 1965 | accept | Page; 1965 holds the Kongad by-election |
| R11 | **The year.** Real growth **6.35%** (3.8% in January-June on 1963, about 9% in July-December), real income per head +3.9% (population +2.3%, 24.36 M in December), GDP Rs 838.1 crore. CPI +3.3% (December). Unemployment 7.4% (mean), 6.7% in December. Taxes 10.5% of GDP, budget balance -3.7%, public debt 28.9% of GDP; no monetisation. Exports +26%, imports +11%, current account -2.3% of GDP; reserves Rs 61.7 to 82.0 crore, cover 4.6 months. The Provident Fund holds Rs 3,612 lakh | accept | page |
| R12 | **Food.** The Food Zone closure (November) cut the ration 20%; the buffer held the open market (+1.4%); food agitation rose to 0.43, then fell to 0.36 with wheat in December. The Food Security Corporation has no debt (cash Rs 147 to 117 lakh). Rice 0.78 Mt (0.75 Mt in 1963) | accept | page |
| R13 | **Politics.** Approval 35.1% to 39.0% (low of 34.4% in June). The strain risk peaked at 0.60 in May (halt), 0.55 in December, with the Church at 0.60, rising into Act 23 (January 1965) | accept | page. Builds B2 (the reshuffle's calming effect) |
| R14 | **Society.** Adult literacy 64.9% to 67.0% (the A26 fix makes it read the campaign); school opening in June added 41,000 high-school pupils (free schooling to 14) | accept | page |

## Canon choices
- **C1. The birth rate's step (R3).**
  **Done, under the user's ruling of 2026-12-07** that significant decisions are never automatic: the outlay is held at the 1962
  level (2.0; steer `fp-hold-1964-01`) and 1964 rerun (r3). The birth rate is 32.7 (33.1 in 1963); every halt outcome, Act and figure
  held, with GDP unchanged. Any rise in the outlay goes to the 1965 proposal as a decision.
- **C2. The death rate (R4):** the page gives 8.4 per 1,000 and says the series is recalibrated from 1964 (life expectancy about 61), as
  the user decided in A13 (a). **Recommended:** keep, with that note. Real Kerala's figure was nearer 11, so 1965 builds could ease it
  back (a lever, `health.recal_m`/`recal_f`).

## Builds added to `collab/BUILDS-BEFORE-1965.md`
A11 (the income tax reform, Option B, on the engine's own wages and jobs), B2 (the reshuffle's calming effect), B3 (no automatic Kingdom
decisions). A5 (credit) and A10 (education) stand.


## 4. The chronology

## Chronology
- 1 Jan (◆): the Employees' Provident Fund rises to 15% of organised wages. The cluster firms are founded: [[KELTRON]] (state) at
  Kalamassery, Canara Pharmaceuticals and Malabar-Canara Chemicals at Mangalore, and Trichur Surgical and Latex Works at Thrissur.
- Jan (R/◇): after the Hazratbal unrest, communal riots break out in East Pakistan and Calcutta. The KSC and the Muslim League issue a
  joint peace statement in Trivandrum.
- Jan (S): the electoral rolls are revised (11,321,911 electors). The Speaker, P. T. Madhavi (Neyyattinkara), dies, and the House elects
  K. A. Kunhan (KSC, Adoor) Speaker.
- 19 Feb - 24 Mar (◆): assent to twelve Acts, among them the General Sales Tax (Amendment) Act (Act 2), the Agricultural Income Tax
  (Amendment) Act (Act 6), the Appropriation Act (Act 7) and the Essential Commodities (Control) Act (Act 9).
- 23 Mar - 16 Jun (R/◇): UNCTAD I in Geneva. On 15 June the Kingdom joins the founding Group of 77.
- 11 Apr (R/◇): India's CPI splits as 32 National Council members walk out. Kerala's CPK reaffirms its unity.
- May (◆): the Church, the NSS and the landholders press the coalition's backbench over the Land Reforms (Amendment) Act and the
  Education (Amendment) Act. The Government brings its conciliatory package forward to June.
- 27 May (R): Jawaharlal Nehru dies. Pattom A. Thanu Pillai attends the funeral in New Delhi. On 9 June Lal Bahadur Shastri is sworn in,
  and rice and Mahé talks follow.
- Jun (◆): the schools open with free schooling to 14; high-school enrolment rises by 41,000.
- Jul (◆): the budget session opens for ME 1140 with a steady budget and no new taxes. Women's paid work and the Food Security
  Corporation's grant and 2.5-month rice buffer take effect. G. Jacob Chacko (KSC) wins the Neyyattinkara by-election (65.4%), and
  V. T. Joseph Joseph (KSC, Pala) is sworn in as Minister for Local Administration.
- Jul-Sep (R/◇): race riots in Singapore and Indonesian landings in peninsular Malaysia. The Kingdom stays neutral and watches over the
  Malayalis there.
- 11-31 Aug (◆): assent to the Appropriation (No. 2) Act (Act 13), the Finance Act (Act 14), the [[Kerala Municipal Corporations Act
  1964]] (Act 15; corporations for Kozhikode and Cochin, merging Ernakulam and Fort Cochin) and seven other Acts.
- 2-7 Sep (◆): assent to the Stamp (Amendment) Act (Act 24) and three other Acts.
- Sep (R/◇): the RBI raises India's statutory liquidity ratio to 25% (16 September) and its Bank Rate to 5.0% (26 September). The
  [[Reserve Bank of Kerala]] holds at 5.5% and 25%, the levels it set in August 1963.
- 5-10 Oct (R/◇): the Second Non-Aligned Summit in Cairo, with side meetings with India and Ceylon. 10-24 Oct (R): the Tokyo Olympics.
- 14-16 Oct (R/◇): Khrushchev is ousted in Moscow, and China tests its first nuclear bomb at Lop Nur. The Kingdom, a Test-Ban signatory,
  protests, and the pro-China CPK is put on the defensive.
- Oct (S): the member for Kongad dies.
- 30 Oct (R/◇): the Sirima-Shastri Pact on Indian-origin Tamils in Ceylon leaves out Kerala's nationals. Trivandrum sends an envoy to
  Colombo.
- 31 Oct - 7 Nov (R): the CPI(M) is founded at Calcutta.
- Nov (R/◇): India ends the Southern Food Zone and restricts the movement of rice, and Kerala's ration is cut by a fifth. The rice buffer
  holds the open market. The Government publishes the 1959 Devikulam inquiry report with Tamil administrative safeguards in Devikulam
  and Peermade.
- 27 Nov - 11 Dec (◆): assent to eleven Acts, among them the Appropriation (No. 3) Act (Act 34) and the [[Cochin Free-Trade Zone
  Authority Act 1964]] (Act 36; the zone opens in January 1966 with a five-year tax holiday).
- 2-5 Dec (R/◇): Pope Paul VI visits Bombay for the 38th International Eucharistic Congress, with large Kerala Catholic delegations.
- 3 Dec (R): Sirimavo Bandaranaike's government falls by one vote in Ceylon; the talks wait for Ceylon's 1965 election.
- Dec (◆): subsidised wheat on the ration card restores the ration.
- 22-23 Dec (R/◇): the Rameswaram-Dhanushkodi cyclone ends the Indo-Ceylon ferry. Trivandrum sends relief offers to Colombo and Madras.

## 5. The engine's flags this year

| Month | Flag | Reason | Salience |
|---|---|---|---:|
| 1964-06 | tax.sales.rate: raise by 0.01 | the agent's executive measure came due after its lead months; domain tax, issue tax | - |
| 1964-06 | tax.excise.schedule: raise by 0.1 | the agent's executive measure came due after its lead months; domain tax, issue tax | - |
| 1964-07 | tax.agri_income.schedule: raise by 0.1 | the agent's executive measure came due after its lead months; domain tax, issue tax | - |
| 1964-07 | tax.plantation.rs_per_acre: raise by 1.0 | the agent's executive measure came due after its lead months; domain tax, issue tax | - |
| 1964-08 | Kerala Kudikidappukar (Protection from Eviction) Bill, 1962 | the Government's line on the private member's bill (V. N. Kali Kannan, None) is aye and the adoption draw came up; it stays introduced until adopted | - |

## 6. The economy and society in detail

### 1964: 1964-01 to 1964-12 (12 months; the Rust engine's books, Rs lakh)

**The Treasury (calendar months above; the previous year for comparison)**

| Revenue head | This period | Previous year | Share of GDP |
|---|---:|---:|---:|
| Customs tariff | 4,153 | 2,590 | 4.96% |
| Sales tax | 1,277 | 1,014 | 1.52% |
| Income tax (households) | 1,120 | 919.9 | 1.34% |
| Corporation tax | 851.5 | 783.4 | 1.02% |
| Excise | 550.6 | 527.1 | 0.66% |
| Public enterprises' dividends | 702.2 | 861.1 | 0.84% |
| Other heads | 804.8 | 774.1 | 0.96% |
| **Total revenue** | 9,715 | 7,654 | 11.6% |

| Spending head | This period | Previous year | Share of GDP |
|---|---:|---:|---:|
| Salaries | 3,127 | 2,996 | 3.73% |
| Goods and services | 3,038 | 2,148 | 3.63% |
| Public works | 1,578 | 1,312 | 1.88% |
| Transfers (pensions, welfare) | 1,364 | 1,258 | 1.63% |
| Grants | 2,125 | 1,484 | 2.54% |
| Interest | 1,244 | 931.9 | 1.48% |
| Plan purchases | 7,810 | 5,616 | 9.32% |
| Plan project grants | 2,125 | 1,484 | 2.54% |
| **Total spending** | 12,821 | 10,267 | |
| **Balance** | -3,105 | -2,613 | -3.71% |

Public debt at the end 24,225 (external 4,318; Provident Fund 3,612); monetised in the period 0.00; external aid loans drawn 1,309, debt service 475.7.

**The draft budget at the 1964-06 halt** (12 months from 1964-06): revenue 10,390 (tariff 4,469, corp_tax 909.4, sales_tax 1,328, hh_tax 1,186, excise 559.1, resid 836.7, soe_dividends 812.1, other 289.3); spending 14,268 (public_wage_bill 3,183, gov_goods 3,709, gov_works 1,774, gov_transfers 1,408, gov_interest 1,325, other 2,869); deficit 3,878; Plan purchases 8,242; aid loans 1,224; the ration off budget 5,025; cover at the end 4.76 months.

**Output** at current prices 83,810 (+10.2% on the previous year); real growth over 12 months 6.35%; rice 779,178 t; remittances 1,682; current account -1,902; inequality between cells (Gini) 0.18.

| Sector | Output | Share | Change on the previous year |
|---|---:|---:|---:|
| Rice and food crops | 19,531 | 23.3% | +8.6% |
| Plantations | 6,518 | 7.8% | +13.3% |
| Coconut and coir | 9,796 | 11.7% | +10.2% |
| Cashew | 1,851 | 2.2% | +13.3% |
| Fisheries | 2,527 | 3.0% | +4.6% |
| Forestry and mining | 3,419 | 4.1% | +9.0% |
| Other traditional industry | 1,516 | 1.8% | +9.5% |
| Modern manufacturing | 6,216 | 7.4% | +6.0% |
| Construction and utilities | 8,522 | 10.2% | +8.3% |
| Trade, transport, tourism | 15,949 | 19.0% | +13.0% |
| Finance and real estate | 3,146 | 3.8% | +7.8% |
| Public administration, education, health | 4,818 | 5.7% | +16.9% |
| IT and business services | 0.00 | 0.0% | - |

Output by division (gross output at the month's prices, by plant location; jobs are plant jobs, not public posts):

| Division | Gross output (sum) | Share | Plant jobs (last month) |
|---|---:|---:|---:|
| Travancore | 50,234 | 48.6% | 3,252,443 |
| Cochin | 12,183 | 11.8% | 791,598 |
| South Malabar | 20,790 | 20.1% | 1,345,819 |
| North Malabar | 10,531 | 10.2% | 681,977 |
| South Canara | 9,687 | 9.4% | 627,337 |
| (Malabar, both parts) | 31,321 | 30.3% | 2,027,796 |

**Money, prices, trade, investment (end of period unless a sum)**

| Figure | Value |
|---|---:|
| Consumer prices, 12-month change | 3.26% |
| Wage index | 1.07 |
| Bank Rate (the RBK's decided rate; Rust's internal base is one point higher) | 5.50% |
| Deposit rate | 4.50% |
| Household saving rate, December | 3.94% |
| Investment (sum) | 11,400 |
| Exports (sum) | 21,363 |
| Imports (sum) | 24,022 |
| Foreign investment disbursed (sum) | 43.2 |
| Reserves | 8,196 |
| Reserve cover (months) | 4.58 |
| Kerala rupees per Indian rupee | 1.19 |
| Unemployment %: total / educated / general | 6.66 / 13.7 / 5.09 |
| Poverty headcount %, annual measure (A11) at the last month | 52.1 |
| Plan projects active / stalled / mothballed | 1,338 / 0.00 / 0.00 |
| Plan additions (sum): MW / road km / school seats / hospital beds / irrigated ha | 0.00 / 0.00 / 12,352 / 0.00 / 0.00 |

**Society (end of period)**

| Indicator | Value |
|---|---:|
| Births / deaths (sum) | 787,106 / 202,526 |
| Birth rate / death rate per 1,000 | 32.7 / 8.41 |
| Infant mortality per 1,000 births / maternal per 100,000 | 83.3 / 342.0 |
| Fertility (TFR) | 4.41 |
| Life expectancy men / women | 61.0 / 62.4 |
| Hospital beds | 22,717 |
| Adult literacy | 67.0% |
| Literacy 5+: all / women / men | 56.9% / 47.5% / 66.2% |
| Gross enrolment, girls / boys: lower primary, upper primary, high school | lp 105.8% / 105.8%; up 57.2% / 66.9%; hs 28.7% / 36.2% |
| Pupils / teachers (lp, up, hs) | 2,779,260 / 87,778; 1,050,090 / 35,623; 517,154 / 24,012 |
| Urban share | 16.0% |
| Population by division (M) | Travancore 11.2, Cochin 2.86, Malabar 8.13, Canara 2.13 |
| Plantations, month (t): rubber 3,124, tea 2,400, coffee 508.5 | |

## 6A. Answers to Gemini's last questions, and Claude's options

**Answers to Gemini's November questions**
1. **The Bank Rate drop (6.5% to 6.0% in September):** an engine fault. The lever table carried India's RBI dates (5.0% from 26 September
   1964, 6.0% from February 1965, and the 9%/10% advance-rate ceilings), and they overrode the Kingdom's decided 5.5%. The user ruled that
   RBK moves and other significant decisions are never automatic. The steer now holds the RBK at **5.5%** (no ceiling) until the user moves
   it, and the year was rerun from January. All earlier halt answers held and the figures are unchanged to the rupee: the half-point for
   three months did not move output. The pack also mislabelled the rate: it showed Rust's internal base (one point higher). It now shows the
   decided rate, so the Bank Rate is 5.5% and the deposit rate 4.5%. A 1965 build will list every dated Kingdom decision in the lever table
   for the user instead of applying it: the 1966 ration price and ration cut, the family-planning outlay, the Thanneermukkom bund and the reservoirs.
2. **December under wheat rationing:** wheat came on the card in December (10% subsidy, 60% cover). The ration is back to full (the 20% cut
   filled), and food agitation fell from **0.43 to 0.36**. The Food Corporation's cash recovered from Rs 56 to **117 lakh** with no debt, so
   no Treasury takeover is needed.
3. **Year close:**
   - **(i) Growth.** Real GDP growth was **6.35%** for 1964: 3.8% in January-June and about 9% in July-December. The division and cluster
     detail is in section 6.
   - **(ii) Urban share and educated unemployment.** The urban share is still to be traced in the run review. Educated unemployment is
     moving, but slowly: 13.9% in June, 13.8% in November, 13.7% in December. General unemployment fell from 5.9% to 5.1%.
   - **(iii) Completions.** The detail is in section 6; the run review will separate power, roads and hospitals.
4. **Strain:** the risk is **0.55 in December**. The Church is at 0.60, the NSS at 0.55 and landholders at 0.40, so the risk is still below
   the 0.6 halt line, but rising into Act 23's January start. Both builds are queued in `BUILDS-BEFORE-1965.md`: the reshuffle's calming
   effect (B2) and the income tax reform (A11, Option B as the user chose).

**The year's other decisions taken at the November stop:** the agent's tax flags were all dropped (sales tax, excise, agricultural income
tax, plantation tax), and so was the duplicate Kudikidappukar private member's bill. The Cochin FTZ Authority Act passed (Act 36 of 1964,
assent 11 December). The Devikulam inquiry report is published with Tamil administrative safeguards (G10, from November).

**A second automatic decision found in the review:** the family-planning budget stepped up in January 1964 on its real-record date and cut
the birth rate from 33.1 to 29.9 in one year. It is held at the 1962 level and the year was rerun (r3): the birth rate is **32.7**, and
nothing else moved. Any rise in the family-planning outlay is a decision for the 1965 opening. Also for 1965: the ration price rise and
ration cut written in for January 1966, the Thanneermukkom bund (June 1965) and the reservoirs. None of these happen unless chosen.

**Open for the 1965 opening:** the income tax reform (Option B) at the July 1965 session; the Kongad by-election; Act 23's hutment
purchases from January; the Senate's renewal in March; the local polls in November 1965 and the general election in February 1966.


## How to answer (so Claude can run it)
Answer in these sections, short and concrete. Mark each event (R) real, (◇) real but altered, (◆) alternate. Say "unsure" rather than
state a real-world fact you cannot source.

1. **Storyline**: the close of 1964 and the opening of 1965's narrative by domain (politics, economy, society, abroad), 5-15 lines.
2. **Events**: a table `| date | event | marker | cause in the data | effect wanted (direction, size) |`. Claude maps each to an
   engine shock or a news event; the engine decides the size of its consequences.
3. **Acts and decisions**: a table `| title | timing (session or month) | contents in plain words | the quantities it moves (rate, sum,
   date) | lever if known |`. Options (a)/(b) where the choice is the user's. Claude checks each against the law in force and the
   levers; anything the engines cannot express goes to the next builds file.
4. **The engine's flags and draws**: for each, adopt / drop / alter, with a reason.
5. **Questions for the engines**: what you want Claude to test or report at the next feed (a look-ahead, a figure).

The engines own every number: do not set an outcome (a vote, a growth rate, a price); set the policy and the cause, and the engines give
the result. Canon is the user's decision.
