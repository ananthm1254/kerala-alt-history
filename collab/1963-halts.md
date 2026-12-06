# 1963 halts (Core v3 with the Rust engine, mode 2)

Run `sim/runs/v3-1963-01_1963-12-steer-s1963` (steer approved 2026-12-06). Look-aheads from the June snapshot with
`tools/plan_lookahead_10y.py` (`KSIM_LA_PKL` = the snapshot), shocks off, one possible future each, not canon.

## Halt 1: June 1963, the budget (ME 1139), the Second Plan's close and the Third Plan

### 1. Since January
| Month | Approval | KSC / CPK | CPI (1939=100) | Poverty | Unemployment | Cover (months) | FSC cash (Rs lakh) |
|---|---|---|---|---|---|---|---|
| Jan | 38.5% | 41.4 / 30.9 | 423.1 | 39.4% | 7.7% | 4.0 | 492 |
| Mar | 36.2% | 40.6 / 31.4 | 423.7 | 43.7% | 7.9% | 3.9 | 415 |
| Jun | 35.0% | 40.0 / 32.4 | 429.3 | 47.2% (lean season) | 8.1% | 3.6 | 316 |

- 15 Acts by March, no fall, split or by-election.
- **C1 did not fully take.** The agent's transplant bill ("General Sales Tax Act: multi-point tax at 3%") was already before the House from
  1962, so the `forbid` (which only trims the agent's menu) missed it: Act 2 of 1963 (23 February) cut the rate to 3% for March. The
  Government's Kerala General Sales Tax Act 1963 (Act 8, 11 March) restored the canon rate (effective 5%) from 1 April. Cost: about Rs 30
  lakh of March revenue. Builds 1964: `forbid` must reach bills already before the House.

### 2. The draft budget, July 1963 to June 1964 (Rust Treasury, Rs lakh)
Two drafts: the Second Plan's level carried on (no new Plan), and package (a) from 1 August 1963.

**Revenue**
| Head | Second Plan level | Package (a) | Change and why |
|---|---|---|---|
| Customs (tariff) | 1,920 | 3,728 | general tariff 20% |
| Sales tax | 965 | 1,198 | +1.5 points (general 4% to 5.5%) |
| Income and agricultural income tax | 888 | 1,038 | schedule x1.2 |
| Corporation tax | 833 | 798 | |
| Land revenue, stamps, vehicles, other duties | 790 | 770 | |
| Excise (abkari) | 534 | 541 | |
| State companies' dividends | 719 | 730 | |
| External grants and other | 182 | 231 | |
| **Total** | **6,832** | **9,034** | |

**Spending by type**
| Type | Second Plan level | Package (a) |
|---|---|---|
| Public wage bill (all cadres) | 3,057 | 3,067 |
| Goods and services | 2,060 | 2,497 |
| Works | 1,222 | 1,398 |
| Plan grants to projects and companies | 1,331 | 1,837 |
| Transfers to households | 1,288 | 1,304 |
| Interest | 917 | 1,174 |
| Other | 109 | 176 |
| **Total** | **9,985** | **11,452** |
| **Deficit** | **3,153 (4.1% of GDP)** | **2,419 (3.1%)** |

**Financing the deficit**
| Source | Second Plan level | Package (a) |
|---|---|---|
| Western project credit drawn | 680 | 1,656 |
| Aid consortium (balance-of-payments support, drawn by June 1964) | 0 | 477 |
| Provident Fund (workers' balances lent to the Treasury, by June 1964) | 0 | 5,284 |
| Reserve Bank monetisation | 575 | 19 |
| Market and bank borrowing | the rest | the rest |

- Plan purchases (inside goods, works and grants): Rs 4,611 lakh (6.0% of GDP) against Rs 7,112 lakh (9.1%).
- Food Security Corporation (off budget): sales Rs 3,658 / 3,701 lakh; trading result Rs -12 / -21 lakh; its cash still falls about
  Rs 35 lakh a month (stock and working capital), so it runs out about February 1964 (B3).
- Public debt in June 1964: Rs 21,575 / 25,312 lakh (package (a)'s includes Rs 5,284 lakh owed to Provident Fund members).
- Cover in June 1964: 3.8 / 5.0 months.

### 3. The Third Plan, July 1963 to June 1968 (five Plan years)
**Size and allocation** (Rs lakh over five years)
| Head | Share (a) | Package (a) | Second Plan level carried on (share) |
|---|---|---|---|
| Roads and transport | 18% | 7,662 | 4,358 (17%) |
| Hydro power | 14% | 5,959 | 3,845 (15%) |
| Irrigation | 14% | 5,959 | 3,845 (15%) |
| Schools | 13% | 5,534 | 3,076 (12%) |
| Thermal power | 12% | 5,108 | 1,282 (5%) |
| Hospitals | 9% | 3,831 | 2,051 (8%) |
| Public factories | 8% | 3,405 | 3,845 (15%) |
| Ports | 6% | 2,554 | 1,282 (5%) |
| Fertiliser and chemicals | 6% | 2,554 | 2,051 (8%) |
| **Total** | | **42,566 (9.3% of GDP)** | **25,636 (5.9%)** |

Of package (a)'s total, Rs 30,007 lakh is effective capital after leakages, Rs 1,055 lakh is imported equipment and Rs 12,578 lakh goes as
grants to companies and projects. Purchases run at 9.3% of GDP against the package's target of 8.0%: the engine's Plan purchases include
the grants and imported equipment (to check in the run review).

**What it builds** (completed and commissioned; projects take 2-4 years)
| Asset | (a) by June 1968 | (a) by June 1973 | Second Plan level by June 1973 |
|---|---|---|---|
| Power (MW) | 177 | 645 | 216 |
| Irrigated land (ha) | 40,233 | 141,598 | 83,986 |
| Roads (km) | 1,722 | 5,439 | 2,837 |
| Port capacity (thousand t a year) | 1,477 | 5,338 | 2,488 |
| School places | 47,131 | 124,168 | 63,379 |
| Hospital beds | 6,575 | 18,837 | 9,266 |

**Financing over five years, package (a):** taxes (revenue Rs 9,034 to 11,138 lakh a year by 1967/68), Provident Fund balances
(Rs 34,122 lakh by June 1968), Western project credit Rs 6,536 lakh, the consortium Rs 477 lakh, no monetisation; deficits total Rs
24,024 lakh (3.1% of GDP in the first year, 6.2% by 1967/68).

**Package (a) levers** (from 1 August 1963 unless stated): Plan 8% of GDP; sales tax +1.5 points; income tax x1.2; Provident Fund 12% of
wages, 15% from January 1964; Bank Rate 5.5%; banks' government-paper ratio 25%; monetisation cap 1.2% of GDP; a development bank
lending Rs 600 lakh a year to exporters only; 25% of bank credit directed to modern manufacturing; Western credit x1.8; the aid consortium
(up to 1.5% of GDP) and IMF membership; a crawling peg (PPP weight 0.8); general tariff 20%; technology licensing open; training x1.8;
a free-trade zone from 1966; the light-industry path (cashew, coir, canning, prawns, tyres; TELK transformers, metal fabrication) from 1964;
the Malaysian electronics and garments path from 1972.

### 4. Ten years ahead (to June 1973)
| | Second Plan level | Package (a) | Fast road (a + export road, payout cut, wage pact, women's entry, from 1964) |
|---|---|---|---|
| Real growth a year | 3.8% | 5.1% | 5.7% |
| Real income per head (1963/64 = 100) | 119 | 134 | 142 |
| Unemployment 1973 | 13.7% | 7.1% | 7.6% |
| Poverty (year's mean) 1972/73 | 38.9% | 42.0% | 54.0% (66% in 1965) |
| Treasury deficit 1972/73 | 2.4% of GDP | 6.4% | 9.0% |
| Public debt 1973 (of which Provident Fund) | 46% of GDP | 73% (58%) | 81% (57%) |
| Reserve cover 1973 | 4.4 months | 12.0 | 35.4 |
| Consumer prices 1973 (June 1963 = 100) | 119 | 114 | 116 |

- The fast road adds 0.6 points of growth but its payout cut takes three quarters of households' property income: poverty jumps to
  two-thirds in 1964-66 and revenue falls (company dividends and the tax base shrink). Reserves pile up under both packages (open fault,
  1964 builds A2). Poverty's measure is itself under review (1964 builds A11).
- A smaller (a) is not needed: cover is 3.6 months, above the 3-month floor.

### 5. The July session's order paper
- Before the House: Kerala Legislature (Removal of Disqualifications) Bill and Kerala Hindu Religious Endowments (Amendment) Bill
  (routine, in committee).
- From the proposal: the Senate (Amendment) Bill (C2) and the Land Reforms (Amendment) Bill (C3).
- From the Plan: the Finance Bill 1963 (the tax path), a Kerala Employees' Provident Fund Bill, a Kerala Industrial Development Bank Bill, and
  the Customs Tariff (Amendment) Bill. Each is pinned with its package levers, commencing 1 August 1963 (the Provident Fund's 15% from
  January 1964). If the House defeats one, its levers do not move.

### 6. Decisions
1. **The Third Plan.** (a) package (a) as designed, Rs 42,566 lakh over five years; (b) the fast road (package (a) plus the export road
   from 1964); (c) the Second Plan's level carried on.
   **Recommended: (a).** The fast road buys 0.6 points of growth with a poverty shock and a 9% deficit.
2. **The Food Security Corporation** (cash out about February 1964). (a) raise the issue price to cover handling, about +6% on rice from
   August; (b) a Treasury grant of Rs 400 lakh in this budget; (c) let it borrow from the banks.
   **Recommended: (a)**, phased: +3% in August and +3% in January.
3. **The Senate (Amendment) Bill:** Travancore 16, Cochin 4, Malabar 12, Canara 3 by the 1961 census; in force at the March 1965 half
   renewal; the Delimitation Commission certifies the figures. Paper for now (the seat split reaches the engine with builds item A16).
   **Recommended: as stated.**
4. **The Land Reforms (Amendment) Bill:** (a) protection from eviction for hutment dwellers (kudikidappukar) from the bill's assent;
   a right to buy the homestead (up to 10 cents in a panchayat, 5 in a municipality, 3 in a city) at a quarter of market value, half paid
   by the Government (as in real Kerala's 1969 amendment, from memory: to check before the Act paper), from 1 January 1965, administered by the Land Tribunals; (b) eviction protection only, purchase later.
   **Recommended: (a).** The purchase right is paper until the land core reads `land.hutment.*` (1964 builds).
5. **The March sales-tax slip** (section 1). (a) accept it: Act 2 of 1963 stands as an interim measure superseded by Act 8 on 1 April;
   (b) rerun the year from January with the transplant bill withdrawn (needs a steer route that does not exist yet: a build).
   **Recommended: (a).**

Recommended: 1 (a), 2 (a), 3 as stated, 4 (a), 5 (a).

### 7. Answers (user 2026-12-06)
"Take as you recommended, except FSC - borrow", with new items, and "Any builds needed can be done in 1964 or further years".
- 1 (a) package (a) from 1 August 1963, with the Finance, Customs Tariff (Amendment), Employees' Provident Fund and Industrial Development
  Bank Bills (July session, pinned with the package's levers); 2 (c) the Corporation borrows from the banks; 3 and 4 (a) as stated;
  5 (a) Act 2 of 1963 accepted.
- **New items** (specifics Claude's; levers where the engine has them, the rest canon text and 1964 builds A17-A22):
  1. Adult literacy programme from October 1963: 4% of illiterate adults a year (`education.campaign` 0.04), Rs 150 lakh over five years.
  2-3. Kerala Education (Amendment) Bill (from October 1963): free and compulsory schooling to 14, high-school fees abolished
     (`education.fee`; the schools compensated Rs 120 lakh a year), a School Curriculum Committee for one curriculum (from 1966-67), no
     unaided schools (conversion to aided or Government by June 1966; Rs 200 lakh).
  4. Mangalore: Kerala Drugs and Pharmaceuticals (state; tablets, injections and galenicals from imported bulk drugs) and Canara
     Chemicals (joint; caustic soda, acids, fertiliser intermediates). Thrissur: Kerala Medical Appliances (joint; latex gloves and
     catheters, glass and steel syringes, needles, surgical instruments, sterilisers, hospital furniture).
  5. Kalamassery (Kochi): Kerala Electronics Corporation (state; valve and transistor radios, resistors and capacitors, telephone and
     radio equipment for the Posts and Telegraphs and the forces), and licensed private assembly units; the base for the 1972 electronics
     road (its starter effect is a build, A19).
  6. The development bank promotes the joint companies; capital Rs 30 lakh a month 1964-68 (Rs 1,800 lakh) plus Rs 450 lakh of estates.
  8. University of Calicut Bill (from June 1965); college seat growth raised (arts 6% to 10% a year, medicine 5% to 8%, technology 4% to 8%);
     Rs 500 lakh of campus works 1964-68. The Plan's schools head covers school places only.

### 8. After the resume (to December, no further halt)
- Every June answer took. The House passed all eight bills in August and September: Finance Act (Act 18), Employees' Provident Fund Act
  (19), Customs Tariff (Amendment) Act (20), Industrial Development Bank Act (21), Senate (Amendment) Act (22), Land Reforms (Amendment) Act
  (23), Education (Amendment) Act (24) and University of Calicut Act (26). The package's tax, tariff, Provident Fund and bank levers act
  from September, one month after the August assent, not August; the June look-ahead assumed August.
- 43 Acts in the year. For the run review: two Acts titled "Kerala Finance Act 1963" (17, the engine's own, and 18); the CPK's
  Kudikidappukar (Protection from Eviction) Act (35) overlaps Act 23; the Buildings (Lease and Rent Control) (No. 2) title appears twice
  (Acts 1 and 32); there are two Weights and Measures Acts (37, 38).
- December: approval 34.8%, KSC 39.9 / CPK 32.8, CPI 440.2, poverty 40.7%, unemployment 8.3%, cover 3.9 months, Corporation cash Rs 168
  lakh.

### 9. Revision (user 2026-12-06): the cluster companies are private
"I would prefer those under as private industries set up by local businessmen with government support." Item 6 is revised: no state or
joint companies. Names and founders below are proposals for the batch.
- **Mangalore:** Canara Pharmaceuticals Ltd (tablets, injections and galenicals from imported bulk drugs) and Malabar-Canara Chemicals Ltd
  (caustic soda, acids, fertiliser intermediates), founded by Mangalore's Konkani, Bunt and Beary trading houses.
- **Thrissur:** Trichur Surgical and Latex Works Ltd (latex gloves and catheters, syringes and needles, surgical instruments,
  sterilisers, hospital furniture), founded by Thrissur's bankers, rubber dealers and traders.
- **Kochi (Kalamassery):** **KELTRON** (Kerala Electronics Ltd; name user 2026-12-06: "The electronics one can be KELTRON"; a fully state-owned company, user
  2026-12-06: "A fully state owned company"; the real Keltron was a state corporation founded in 1973, so here it comes ten years early: ◇),
  with private licensed firms assembling around it (valve and transistor radios, resistors and
  capacitors, telephone and radio equipment), founded by Kochi's merchant and shipping houses.
- **Government support:** loans from the Kerala Industrial Development Bank (on easier terms than its export test, which the firms meet
  later); built sheds, roads, water and power in the three industrial estates (Rs 450 lakh); import licences for machinery and bulk drugs;
  a five-year tax holiday for new units; first call on the Health Department's and the Posts and Telegraphs' purchases; technical training
  from the Plan's programme.
- **Engine:** unchanged, no rerun. The Rs 30 lakh a month (1964-68) goes to the modern-factories pool, which the engine treats as
  domestic private (ownership 1.0 private), KELTRON's state capital included until the 1964 build; it reads as the development bank's loans and the state's support. Builds 1964 A18 is revised
  to private firms, with the support carried as loans.
