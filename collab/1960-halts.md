# 1960 halts

The halt cards as put to the user, and the answers. Run `world-1960-01_1960-12-steer-s1960` (seed 1960). Steer `sim/steer/1960.yaml`.

## Halt 1: the spring session opens (1960-02, planned)
**Since 1 January.**
- 1 Jan: the High Range Colonisation Scheme reaches 56 colonies (45,199 acres, 9,039 families).
- 15 Jan: a small bank fails (Rs 12.6 lakh; depositors lose Rs 3.8 lakh). No run follows.
- Approval **32.3%**; vote intention **KSC 37.8%, CPK 30.8%**; unrest 0.03.
- Prices **+4.0%** on the year; poverty (12-month) **50.0%**; unemployment **4.5%** (labour engine); rice stocks 3.6 months.
- **Reserve Bank cover 5.1 months** (5.8 in January), already below the six-month floor before the July budget.
- The 1959 ration cuts now act: the ration subsidy runs at about **Rs 48 lakh a month** (about Rs 580 lakh a year).
- Inside the kickoff bands; no major draw so far.

**The session.** 16 sittings, 3 to 25 February. Reserved: the Maharaja's address (1) and the debate on thanks (2-4).
- **A no-confidence notice is drawn for sitting 6.** The Government has 82 of 160; a lost vote halts the run (B2 a).
- No land bill is on the paper, so E (a) holds.
- Every bill on the paper is routine, and therefore paper (no effect) unless given effects here.

| Bill | Next | Support | Controversy | Minister | Note |
|---|---|---|---|---|---|
| Primary Education (Second Amendment) 1959 | introduce | 80% | 0.21 | C. Kesavan | deferred from 1959 (W5) |
| Land Revenue (Second Amendment) 1959 | introduce | 80% | 0.21 | T. M. Varghese | deferred from 1959 |
| Primary Education (Third Amendment) 1959 | introduce | 80% | 0.15 | Kesavan | deferred from 1959; **same title as a 1960 bill** |
| Entertainment Tax (Second Amendment) 1959 | introduce | 51% | 0.08 | Varghese | deferred from 1959; lost 73-73 in 1959 in its first form |
| Land Tax (Second Amendment) 1959 | introduce | 80% | 0.17 | Varghese | deferred from 1959; **same title as a 1960 bill** |
| Fisheries (Second Amendment) 1959 | introduce | 51% | 0.01 | Kesavan | deferred from 1959 |
| Ports (Amendment) 1960 | introduce | 51% | 0.00 | Kesavan | |
| Co-operative Societies (Amendment) 1960 | introduce | 80% | 0.04 | Kesavan | |
| Abkari (Amendment) 1960 | introduce | 80% | 0.17 | Varghese | can carry `tax.excise.schedule` |
| Primary Education (Third Amendment) 1960 | introduce | 80% | 0.22 | Kesavan | |
| Court Fees (Amendment) 1960 | introduce | 51% | 0.18 | Varghese | lost 72-74 in 1959 in its first form |
| Legislature (Removal of Disqualifications) 1960 | introduce | 51% | 0.15 | Kesavan | before the election |
| Registration (Amendment) 1960 | introduce | 51% | 0.01 | Kesavan | |
| Land Tax (Second Amendment) 1960 | introduce | 80% | 0.13 | Varghese | can carry `tax.land.*` |
| Factories (Amendment) 1960 | introduce | 80% | 0.20 | Kesavan | can carry `labour.min_wage.*` |

"Support" is the House's expected backing: 51% means the Government's own benches, 80% means cross-party.

**Missing from the paper: the Delimitation Bill.** Your 1959 decision W7 (a) enacts the Delimitation Commission's 1951-census map
(160 seats, 13 replaced; reserved seats 7 Travancore, 4 Malabar, 2 Cochin, 1 Canara, as the 1955 Act divides them) in this session,
for the February 1961 election. The engines already hold the map for 1961 (A-PO-R5), so the bill is a pinned Act with no further effect.

### New proposals (from the data since 1 January)
- **N1. The Delimitation (Amendment) Bill, 1960** (pinned: introduced in February, passed by March).
  - **Contents to settle:**
    - the Commission's map as reported, unamended;
    - in force at the dissolution of the House before the 1961 election;
    - by-elections before then on the old map;
    - reserved seats as the 1955 Act divides them;
    - the next delimitation after the 1961 census.
  - (a) As above. (b) Let the House amend the map. This opens every seat to bargaining, 12 months before the poll.
- **N2. The Land Tax (Second Amendment) Bill, 1960 with effects.**
  - **Why:**
    - the cover is already 5.1 months and the July deficit is heading for Rs 2,564 lakh;
    - the basic land tax is Rs 2 an acre, flat, on every holding (the taxation engine models Rs 108 lakh a year).
  - **Proposed contents:**
    - **Rs 3 an acre**, with holdings **under 2 acres exempt** (`tax.land.rs_per_acre` 3, `tax.land.exempt_acres` 2), from **1 July**;
    - the July budget link (D3 a) puts the yield into the budget.
  - **Yield:** about +Rs 30-50 lakh a year. This is Claude's estimate: +Rs 54 lakh at the full base, less the small holdings; the June
    card gives the engine's figure.
  - **Cost:** landholders over 2 acres, months before the election; smallholders gain the exemption.
  - (a) As proposed. (b) The exemption only (no rise): it costs revenue, but helps with votes. (c) Leave the bill as paper.
- **N3. The Abkari (Amendment) Bill, 1960 with effects:** the excise schedule one step up, **1.1 to 1.2**, from **1 July**.
  - **Yield:** abkari brings about Rs 458 lakh a year (Rs 38 lakh a month), so about **+Rs 40 lakh**, less what goes illicit.
  - **Kickoff:** the government agent takes an excise step in some seeds.
  - **Cost:** toddy and arrack shop contractors, and some illicit distilling.
  - (a) Yes. (b) Paper.
- **N4. The duplicate titles.** Two Primary Education (Third Amendment) bills and two Land Tax (Second Amendment) bills (1959 and 1960) are
  on the same paper.
  - (a) Withdraw the 1959 bills in favour of the 1960 ones, which carry N2.
  - (b) Keep both pairs.
- **N5. The no-confidence motion** (sitting 6):
  - (a) Meet it. The Government has 82 of 160 and won in 1958 (79-67 and 78-74). A defeat halts the run.
  - (b) Seek an early dissolution instead. Not recommended: the map is not enacted yet.
- **N6. Your own bills or proposals.**

### Suggestions (recommended first)
1. **Order:** (a) the Delimitation Bill first; then the Land Tax (1960) and Abkari bills (July effects); the Legislature (Removal of
   Disqualifications) Bill (the election needs it); the rest as the paper has them. (b) The paper's own order.
2. **The party-line bills** (Entertainment Tax, Court Fees, Fisheries, Ports, Registration, Removal of Disqualifications: 51%):
   - (a) Proceed. A lost vote is a defeat on paper; only a lost confidence vote halts.
   - (b) Defer the Entertainment Tax and Court Fees bills to July (both were lost in 1959 in their first form).
3. **Extra sittings:** (a) none: 15 bills in 16 sittings, all short. (b) Add 4 sittings.
4. **Marks:** (a) none. (b) The Delimitation Bill's third reading.

**Recommended: 1 (a), 2 (b), 3 (a), 4 (a); N1 (a), N2 (a), N3 (a), N4 (a), N5 (a).**

**Not possible without a build:** none this session. The bank failure points again at bank resolution (`B-bank-resolution`, 1960 builds
C1, not built); it stays queued.

**Answer (user, 2026-11-21): "all as recommended":** 1 (a), 2 (b), 3 (a), 4 (a); N1-N5 (a). Written into the steer (`parliament.sessions.1960-spring`, shocks `delimitation-act-1960`, `land-tax-1960`, `abkari-1960`).
