# 1962 halts (Core v3 with the Rust engine)

Run `v3-1962-01_1962-12-steer-s1962` (seed 1962, shocks off). Engine halt files in the run's `halts/`. Figures are the Rust engine's unless
stated (user, 2026-12-05).

## Halt 1: June 1962, the budget, the Plan tranche and the July session (card put to the user 2026-12-05)

### 1. Since January
| | Jan | Jun |
|---|---|---|
| Approval | 33.9% | 37.4% |
| Vote intention KSC / CPK | 39.9 / 31.8 | 40.9 / 31.2 |
| Consumer prices (1939=100) | 413.8 | 413.9 |
| Poverty | 44.1% | 45.3% |
| Unemployment (Rust measure) | 9.0% | 8.8% |
| Reserve cover | 5.3 months | 5.3 months |

- The Land Reforms Act received assent on 12 March (Act 4) and has been in force since 1 April.
- The Food Security Corporation took over the ration on 1 April, selling at cost, with no subsidy and no debt.
- The Senate's March renewal: KSC 34, CPK 9 and others; no one holds two seats.
- The Vamanapuram by-election falls in July.
- No hazard, fall or split.

### 2. The agenda
**The budget for ME 1138 (July 1962 to June 1963)**, the Rust Treasury with levers as they stand:

| | ME 1137 (approved) | ME 1138 (draft) |
|---|---|---|
| Revenue | Rs 5,195 lakh | Rs 5,726 lakh |
| Spending | Rs 7,554 lakh | Rs 8,578 lakh |
| Deficit | Rs 2,359 lakh | Rs 2,852 lakh |

Public debt goes from Rs 15,833 lakh to Rs 18,456 lakh. The two years are on different bases: ME 1137 is the World engine's, ME 1138 the
Rust Treasury's.

**The Annual Plan tranche:** the fourth and last full one of the Second Plan (ends 31 July 1963), at the 1961 level (`plan.scale` 1.0).

**The July paper:** all routine, so it stays paper.
- the Appropriation (No. 2) and Finance Bills;
- the Hindu Religious Endowments (Second Amendment) Bill (in committee);
- the Fisheries, District Boards (Second) and Motor Vehicles Taxation amendments.

The CPK's Kudikidappukar (hutment dwellers) Bill is drawn for 6 August.

**The cover path** (look-ahead from this halt, one possible future):

| Option | Cover Dec 1962 | Jun 1963 | Dec 1963 | Prices Dec 1963 | Approval Dec 1963 | GDP 1963 (Rs lakh) |
|---|---|---|---|---|---|---|
| No devaluation | 4.23 | 3.77 | **2.94** | 413.3 | 36.9% | 75,273 |
| 15%, September 1962 | 4.28 | 3.96 | 3.43 | 419.3 (+1.5%) | 37.1% | 75,714 |
| 25%, September 1962 | 4.44 | 4.27 | 3.87 | 425.6 (+3.0%) | 38.7% | 76,167 |
| 25%, March 1963 | 4.23 | 3.97 | 3.17 | 425.1 | 34.3% | 75,118 |

The current account runs at about Rs -490 lakh a month as Plan machinery comes in. With no devaluation, cover falls below 3 months by the
end of 1963. **The engine understates the price effect** (1963 builds A5): a real devaluation of this size raised prices several times more
than the engine shows within a year, so the approval figures above are too kind to the larger steps.

### 3. Proposals (Claude's, from the data)
1. **Devaluation (B2).**
   - (a) **15% in September 1962** (`fx.border_mult` 1.15 from 1962-09): cover holds about 3.4 months through 1963, at the smaller price
     risk.
   - (b) 25% in September 1962: the strongest cover (3.9 months), but the larger price shock the engine cannot show.
   - (c) 25% in March 1963.
   - (d) None in 1962; revisit at the October halt.

   **Recommended: (a).** Cover would otherwise fall below 3 months, and the pass-through fault argues for the smaller step. Kerala still
   follows India in June 1966. The step is executive, a Government order to the RBK under the peg, so no bill is needed.
2. **Western and IMF credit (B3).**
   - (a) **Open talks with the United States and the World Bank for project credit for the Third Plan**; amounts are set with the Plan at the
     1963 June halt, and nothing is drawn in 1962.
   - (b) An IMF stand-by now (India took one on 9 July 1962).
   - (c) Neither.

   **Recommended: (a).** Devaluation (1) holds cover for 1962-63, and the credit belongs with the Third Plan's financing.
3. **The Plan tranche, 1962-63.**
   - (a) **Keep the 1961 level** (`plan.scale` 1.0).
   - (b) 0.9.
   - (c) 1.1.

   **Recommended: (a).** In the engine ±10% moves 1963 GDP by under 0.1%, which looks too weak (queued for the 1963 builds).
4. **Taxes in the Finance Bill.**
   - (a) **No new tax this year.** The agricultural income tax has just been restored, and the devaluation raises customs revenue (about
     Rs 270 lakh in ME 1138 at 15%).
   - (b) Sales tax up one point.

   **Recommended: (a).**
5. **The CPK's Kudikidappukar Bill (C2).**
   - (a) **The Government refers it to a select committee**, promising a hutment clause in the Land Reforms Act's first amendment.
   - (b) The Government opposes it.
   - (c) The Government adopts it.

   **Recommended: (a).** The hut-dwellers' purchase was left out of the 1961 bill on purpose, and a committee lets the coalition (the League
   included) shape it.
6. **The Third Five-Year Plan, from 1 August 1963 (E1).**
   - (a) **The Planning Board drafts it now.**
     - Terms of reference: size 1.0 to 1.5 times the Second Plan's real level; priorities power, industry and exports; financing including
       the Western credit of (2).
     - A draft outline at the October halt.
     - The Plan adopted at the 1963 June halt.
   - (b) All in 1963.
   - (c) A one-year plan holiday.

   **Recommended: (a).**

### 4. Bill contents
- **The Finance Bill 1962:** the rates in force, with no new tax (4 a).
- **The Appropriation (No. 2) Bill:** the ME 1138 budget above, plus the devaluation's effect on customs and import costs.

### 5. Not possible without a build (to the 1963 builds)
- The engine's halt file reads v3's budget, which does not run under Rust, so it shows 0. The card above is built from the Rust Treasury
  directly.
- The Plan scale's weak effect on output (3).

Recommended: 1 (a), 2 (a), 3 (a), 4 (a), 5 (a), 6 (a).

### Appendix (at the user's request, 2026-12-06): the budgets in detail
**ME 1137, approved (World engine; `world-1961.../world/world.json` state.government.budget).** Spending Rs 7,554 lakh:

| Head | Rs lakh |
|---|---|
| General administration and police | 2,109 |
| Schools and the university | 908 |
| Food department (handling loss) | 645 |
| Ration subsidy | 467 |
| Kerala Defence Force | 389 |
| Public works | 300 |
| Interest | 261 |
| Health and research institutions | 195 |
| Development Fund industry recapitalisation | 100 |
| Panchayat grants (a tenth of land revenue) | 97 |
| Development Fund projects' running costs | 76 |
| High Range Colonisation Scheme | 48 |
| Foreign service, dues and Reserve Bank | 43 |
| Malaria, smallpox and cholera drives | 40 |
| External debt service | 15 |
| Tenancy tribunals and labour office | 11 |
| Commodity boards and export cess | 11 |
| Korea medical team | 3 |
| **Non-Plan heads, subtotal** | **5,718** |
| Annual Plan capital and recapitalisation (the balance) | 1,836 |

The Annual Plan 1961-62 was Rs 2,498 lakh of resources at 0.8 of pace:

| Plan head | Rs lakh |
|---|---|
| Industry | 523 |
| Education | 320 |
| Agriculture | 244 |
| Health | 204 |
| Irrigation | 167 |
| Power | 167 |
| Transport | 64 |
| Housing and other | 58 |

**Revenue** Rs 5,195 lakh: Rs 4,871 lakh before the year's measures and Rs 324 lakh of new tax steps. The World kept no revenue heads beyond
abkari (Rs 487 lakh over 12 months) and land revenue (about Rs 974 lakh).

**Financing of the deficit (Rs 2,536 lakh needed):**

| Source | Rs lakh |
|---|---|
| Reserve Bank (monetised) | 1,856 |
| External credit | 680 |
| Market loans | 618 |
| Ways and means advances | 63 |

**ME 1138, draft (Rust Treasury, July 1962 to June 1963, levers as they stand).** Revenue Rs 5,726 lakh:

| Head | Rs lakh |
|---|---|
| Customs (tariff) | 1,557 |
| Corporation tax and residual heads (land revenue, stamps, other indirect, D-210) | 1,420 |
| Sales tax | 895 |
| Household direct taxes (income and agricultural income tax) | 850 |
| Excise (abkari) | 492 |
| State companies' dividends | 358 |
| External grants and other | about 154 |

Spending Rs 8,578 lakh, by economic type:

| Type | Rs lakh |
|---|---|
| Public wage bill (all cadres) | 2,946 |
| Goods and services | 2,370 |
| Works | 1,300 |
| Transfers to households | 1,225 |
| Interest (of which external 153) | 738 |

The Plan's purchases (Rs 3,737 lakh) fall within goods and works.

- **Deficit:** Rs 2,852 lakh.
- **External loan inflow:** Rs 680 lakh.
- **External debt service:** Rs 274 lakh.
- **The Corporation (off budget):** sales Rs 3,596 lakh against a cost of Rs 3,478 lakh, so a surplus of Rs 118 lakh, kept by it. No debt.

**Bases differ.** The World budget is by department; the Rust Treasury is by economic type. The Rust corporation-tax line carries the residual
heads (1963 builds A7). Ration money is outside the Rust Treasury from April 1962 (the Corporation), but inside the World's 1961 heads (the
subsidy and the handling loss).

### Halt 1 answered (user, 2026-12-06: "Go ahead with recommended")
1 (a) 15% devaluation from September (`devaluation-1962-09`); 2 (a) credit talks; 3 (a) Plan at the 1961 level; 4 (a) no new tax; 5 (a) the
Kudikidappukar Bill to a select committee; 6 (a) the Third Plan drafted by the Planning Board.

**Rerun.** On resume the run ignored the steer: it was read from another checkout (V3-328, a breaking bug, fixed). It was rerun from January
on seed 1962. January to June is identical, and the devaluation applies from September.

## Halt 2: October 1962, the Sino-Indian war (planned, proposal D1)

### 1. Since June
| | Jun | Jul | Aug | Sep | Oct |
|---|---|---|---|---|---|
| Approval | 37.4% | 38.0 | 38.6 | 40.9 | 41.0 |
| KSC / CPK intention | 40.9 / 31.2 | 41.1 / 31.2 | 41.3 / 31.1 | 42.0 / 30.7 | 42.2 / 30.2 |
| Consumer prices | 413.9 | 412.9 | 412.4 | 413.4 | 413.6 |
| Reserve cover (months) | 5.3 | 5.2 | 5.2 | 4.9 | 4.8 |
| Exports (Rs lakh a month) | 830 | 1,073 | 1,011 | 1,138 | 1,253 |
| Unemployment | 8.8% | 8.7 | 8.6 | 8.4 | 8.0 |

- The KSC held Vamanapuram in July (N. A. Divakaran Asan, 56.4%).
- The Appropriation (No. 2) and Finance Acts received assent on 12-13 August.
- Six routine Acts were passed.
- The Kudikidappukar Bill is in committee.

After the devaluation, exports rose about a fifth. Prices rose 0.3%, which is understated (1963 builds A5).

### 2. Proposals
1. **The Kingdom's stance in the war** (20 October-21 November) and on India's Emergency (26 October).
   - (a) **Sympathetic neutrality.**
     - The Prime Minister speaks against the use of force to settle borders.
     - A medical team and relief go to India, as with the Korea team.
     - The Defence Force goes on alert on the northern frontier until the ceasefire.
     - Opinion: a rally to the Government, approval +2 points for three months from November (`war-1962-11`, an opinion event).
   - (b) Strict neutrality: a statement only, with no aid and no alert.
   - (c) Open support for India: supplies and volunteers, a larger rally, and a strain with the Non-Aligned line of 1961.

   **Recommended: (a).** It is close to the Non-Aligned line and to India as neighbour and market.

   Engine limit: under the Rust engine there is no steer route for one-off spending, so the relief and the alert (about Rs 25 lakh, plus
   Rs 10 lakh a month to the ceasefire) are carried within the existing heads, and the route goes to the 1963 builds.
2. **The CPK's line** (canon).
   - (a) **The CPK's leadership condemns the attack after a divided meeting**, with a minority that will not. As the CPI did on
     1 November 1962, this seeds a split storyline for 1963-64.
   - (b) The CPK refuses to condemn China.
   - (c) No CPK line.

   **Recommended: (a).** It is the real pattern, and it gives the 1964 split a cause. The engine cannot aim opinion at one party, so its
   effect is text plus the rally of (1).
3. **India's war economy:** India's prices and food in the coming months.
   - (a) **The engine's own India path**, with no change.
   - (b) Assume that India restricts rice to the Kingdom.

   **Recommended: (a).** Nothing in the research shows a restriction (not verified either way), so the Food Zone levers stay as they are.
4. **The Third Plan's draft outline (E1).** A look-ahead from October puts the Plan's size from August 1963 at:

   | Size against the Second Plan's real level | GDP 1965 (Rs lakh) | Cover Dec 1965 | Unemployment Dec 1965 |
   |---|---|---|---|
   | 1.0 | 79,071 | 3.59 | 9.0% |
   | 1.25 | 79,380 | 3.42 | 8.8% |
   | 1.5 | 79,680 | 3.27 | 8.7% |

   - (a) **The outline at 1.25 times**, with priorities power, industry and exports, and the Western credit (halt 1, 2) in its financing. It
     is published in December, and the size and mix are settled at the June 1963 halt.
   - (b) 1.0.
   - (c) 1.5.

   **Recommended: (a).** The engine's response to the Plan's size is weak (1963 builds A10), so the real case for a bigger Plan is stronger
   than these figures show. Cover is the limit: at 1.5 it falls towards 3.3 months by 1965.

Recommended: 1 (a), 2 (a), 3 (a), 4 (a).

### Halt 2 answered (user, 2026-12-06)
- **Sympathetic neutrality.** Pattom appeals to India and China to cease fighting and settle by diplomacy, and offers the Kingdom as
  mediator if both wish.
- **The CPK is united and declares solidarity with China** (canon text). The user rejected the divided-meeting proposal.
- **Approval:** left to the engine.
- **India's war economy:** the engine's own path.
- **The Third Plan outline** as proposed, after the user's direction: "much larger", "one of the fastest growing economies in the world",
  "structural changes as well".
  - Seven pillars, about 2.0 times the Second Plan's real level, reserve cover above 3 months binding.
  - Published in December; settled at the June 1963 halt after the 1963 builds (A10, A12) and a Neon design.

The look-ahead with money only, from October to 1967:

| Plan size | GDP 1967 (Rs lakh) | Reserve cover, Dec 1967 | Prices, Dec 1967 |
|---|---|---|---|
| 2.0 | 88,652 | 1.59 months | 512 |
| 2.5 | 89,047 | 1.59 months | 534 |
| 3.0 | 88,327 | 1.70 months | 550 |
