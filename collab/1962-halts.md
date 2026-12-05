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
