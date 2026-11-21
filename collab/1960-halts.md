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

## Halt 2: June: the budget and the second Annual Plan (1960-06, planned)
**Since February** (check of the spring answers: all took):
- The Delimitation (Amendment) Act (Act 1, 14 Feb) passed on a voice vote.
- The Abkari (Amendment) Act (Act 3) passed 79-20, with excise 1.2 from 1 July (queued).
- The Land Tax (Second Amendment) Act (Act 7) passed 78-20: Rs 3 an acre, holdings under 2 acres exempt, from 1 July (queued).
- The no-confidence motion was lost **72-78**.
- The 1959 duplicates were withdrawn; the Entertainment Tax and Court Fees bills are held for July.
- The Removal of Disqualifications Bill went to a select committee.
- 11 Acts by March.
- The export composite mill and the Engineering College opened in February; the five Travancore-Cochin irrigation projects in May.
- A state transport strike (21,700 workers, 8 days) was settled at 6.5% in February. The electric steel mill was started in April.
- A strike stopped the titanium pigment expansion in June.
- Two routine ordinances were made in May (Abkari, Land Tax; paper only); replacement bills are on the July paper.
- Kollam Cashew Workers' Club won the league; Malabar won the inter-division championship (6-0 Canara).
- **June:** approval **32.6%**; KSC 37.9%, CPK 31.0%; prices **+4.4%**; poverty (12-month) **49.7%**; unemployment 4.3%.
- **Reserve Bank cover 5.9 months** (4.9 in March); **rice stocks 2.5 months** (4.0 in April), 2.2 by July in the look-ahead.
- Nothing is outside the kickoff bands.

**The draft July budget** (look-ahead, not canon; books to the 1961 ledger year):
- Revenue **Rs 4,569 lakh**; spending **Rs 7,092 lakh**; deficit **Rs 2,523 lakh**.
- Financed by Rs 792 lakh of market loans, Rs 744 lakh of foreign Plan credit (with the Soviet credit), Rs 80 lakh of ways and means,
  and **Rs 1,643 lakh created by the Reserve Bank**.
- **Heads:**

  | Head | Rs lakh |
  |---|---|
  | General administration and police | 2,353 (+160 grown) |
  | Schools and the university | 909 |
  | **Food department (ration handling loss)** | **672** |
  | Kerala Defence Force | 407 |
  | Public works | 283 |
  | Interest | 206 |
  | Institutions | 199 |
  | Industry recapitalisation | 100 |
  | Others | small |

- **The ration:** issue price Rs 15.92 a maund against an economic cost of Rs 18.11. The gross subsidy is **Rs 644 lakh a year**.
- **The Annual Plan 1960-61:** resources **Rs 2,343 lakh** (capital 1,640, revenue 703) on a phased Rs 4,152 lakh, plus Rs 744 lakh of credit.
  - By head: industry 566, education 298, agriculture 203, health 189, irrigation 139, power 139, housing 54, transport 53.
- **The industry account:** **Rs 210 lakh short**. The automatic recapitalisation is Rs 113 lakh.
  - Kayamkulam unit 1 (34 of 47 months built) has begun to stall.
  - The Neriamangalam hydro (65 of 135 months) and the electric steel mill are building.
  - Cement at Walayar, light engineering, the **Cochin export processing zone** and the Alupuram enlargement wait.

**The reserve path, 1960-63, for each choice** (look-aheads to December 1963, autonomous, one possible future; the devaluation is the
model's choice at an RBK fork):

| Choice from July 1960 | July 1960 deficit | Of it RBK-created | Cover Jun 1961 / Jun 1962 / Jun 1963 | Prices, Dec 1963 | Unemployment, Dec 1963 |
|---|---|---|---|---|---|
| Plan pace 1.0 (as is) | 2,523 | 1,643 | 4.2 / 2.4 / **1.2** | **+30%** | 6.8% |
| Pace 0.7 | 2,319 | 1,643 | 4.1 / 2.2 / 2.0 | +44% | 6.9% |
| Pace 0.5 | 1,994 | 1,454 | 4.1 / 2.2 / 1.9 | +44% | 6.9% |
| **Package:** pace 0.8, sales tax 4%, administration held, ration +Re 1 from March 1961, recapitalisation Rs 350 lakh | 2,317 | 1,823 | 4.2 / 2.7 / **2.0** | **+19%** | 7.0% |

**What this says:**
- **No choice at this halt avoids the 1963 crisis.**
  - The Plan's pace hardly matters: a slower Plan draws less foreign credit, so the Reserve Bank's share barely falls.
  - Spending grows about 13% a year (Rs 7,092 lakh, then 7,961 and 9,325) against revenue's 3-5%.
- **The package softens it:** two months of cover instead of one, and prices up 19% rather than 30% by end-1963.
- **The 1961 and 1962 budgets must do the rest:** revenue that grows, foreign credit, and the ration.
- **A likely engine fault:** tax increases reach the budget a year late. Land tax, excise and the sales tax add only about Rs 23 lakh to
  the 1961 budget's measures; the sales tax shows only in 1962 (Rs 189 lakh). See "Not possible" below.

**The July session's order paper:** 10 bills, all routine and paper:
- the Entertainment Tax and Court Fees bills (held from February);
- the Removal of Disqualifications Bill (back from the select committee);
- the Village Panchayats (Amendment) Bill 1960 (before the November polls);
- Electricity Supply; Motor Vehicles Taxation; District Boards; Stamp;
- the Abkari (Second and Third Amendment) bills, which replace the May ordinances.

The Finance and Appropriation Bills come with the budget.

### Proposals and suggestions (recommended first)
- **J1. The Plan's pace from July.** (a) **0.8** (b) 1.0 (c) 0.5.
  - (a) saves about Rs 200 lakh a year and keeps the projects moving.
  - Lower paces save more spending but lose foreign credit, so they do not protect the reserves (table).
- **J2. A general sales tax of 4% (from 3%)** in the Kerala Finance Bill 1960.
  - **Contents to settle:**
    - **rate:** 4% on the general turnover;
    - **exemptions:** foodgrains stay exempt, and the existing turnover threshold is unchanged;
    - **who administers it:** the commercial taxes department;
    - **commencement:** 1 September, after the Finance Act.
  - **Yield:** about +Rs 220 lakh a year on the taxation engine's Rs 660 lakh base, but the engine books it to the July 1962 budget (fault above).
  - **Cost:** traders and urban consumers, six months before the election. It is the largest revenue the House can give.
  - (a) Yes. (b) No new tax this year.
- **J3. General administration and police:** (a) **hold at last year's level** (-Rs 160 lakh against its growth); (b) let it grow.
- **J4. The ration price** (subsidy Rs 644 lakh a year).
  - (a) **Decide at the 1961 spring halt,** after the election.
  - (b) Announce Re 1 a maund from March 1961 now (in the package).
  - (c) Re 1 now. Not recommended: it costs approval in an election year.
  - (b) and (c) save about Rs 290 lakh a year.
- **J5. The industry recapitalisation.**
  - (a) **Rs 350 lakh in this budget** (your 1959 choice J2, now steerable): it restarts Kayamkulam unit 1 and covers the account's
    Rs 210 lakh shortfall. Cost: about Rs 240 lakh more created by the RBK.
  - (b) The automatic Rs 113 lakh.
- **J6. Rice imports:** stocks are at 2.2-2.5 months before the harvest. (a) **Keep the floor at 1.5 months**; the autumn harvest refills
  stocks. (b) Raise it to 2.0, at a cost in reserves.
- **J7. The July order:**
  - (a) the Finance and Appropriation Bills first;
  - the Village Panchayats (Amendment) Bill (the polls);
  - the Removal of Disqualifications Bill (the election);
  - the two Abkari ordinance bills (otherwise the ordinances lapse in August);
  - the rest.
  - (b) The paper's own order.
- **J8. Marks:** (a) **the Finance Bill's third reading** (the sales tax; the Government has 82 of 160). (b) None.
- **J9. Ceylon (F a):** congratulations to Sirimavo Bandaranaike when she is sworn in (21 July), and an offer to reopen the talks after
  the session. Canon text; no engine effect.
- **J10. Your own proposals.**

**Recommended: J1 (a), J2 (a), J3 (a), J4 (a), J5 (a), J6 (a), J7 (a), J8 (a), J9 (a).**

**Not possible without a build** (to `collab/BUILDS-BEFORE-1961.md` if you agree):
- **(i) The tax lag:** check why schedule changes reach the budget a year late, with the taxation engine's budget link live.
- **(ii) A foreign credit or aid consortium:** a World Bank or Western programme loan cannot be sought; only a drawn offer can be signed.
- **(iii) Non-Plan spending growth** of about 13% a year: check what drives it before 1961.

**Answer (user, 2026-11-21): "All as recommended, but check the spending growth now. The other stuff can be addressed in the 61 build."**
J1-J9 (a). Written into the steer (directives `plan-pace-1960-07`, `recap-1960-07/08`; budget pin `admin-hold-1960`; `parliament.sessions.1960-budget`
order and the Finance Bill mark; the sales tax lever set at the third-reading halt). Builds (i) and (ii) to `collab/BUILDS-BEFORE-1961.md`;
(iii) checked below.

### The spending growth, checked (user, 2026-11-21: "check the spending growth now")
Look-ahead to July 1962 (status quo, autonomous; `collab/scratch/la_1962_07.json`). Budget spending rises from Rs 7,092 lakh to 7,961 and
9,325. By head:

| Head | July 1960 | July 1961 | July 1962 |
|---|---|---|---|
| **Ration subsidy** | 0 | **868** | **1,953** |
| Food department (handling loss) | 672 | 645 | 614 |
| General administration and police | 2,353 | 2,270 | 2,202 |
| Schools and the university | 909 | 924 | 939 |
| Kerala Defence Force | 407 | 389 | 380 |
| Public works | 283 | 320 | 336 |
| Interest | 206 | 262 | 320 (plus a Rs 217 lakh overdraft line in 1962) |
| Annual Plan resources | 2,343 | 2,440 | 2,763 |

**Finding:**
- **The ordinary heads do not grow.** The government trims administration, police, defence and the food department each year.
- **The ration subsidy drives the growth,** with the Plan's catch-up (+Rs 420 lakh) and interest (+Rs 114 lakh) behind it.
- **Why the subsidy grows:**
  - The issue price is reset only each January, to the January cost less the Rs 2 of the 1959 cuts.
  - The rice cost rises through each year: Rs 18.1 to 21.9 a maund by July 1961, and 20.9 to 25.6 between January and July 1962,
    with a lean-season jump in May 1962.
  - So the subsidy actually paid is **Rs 911 lakh in 1960-61** and **Rs 1,144 lakh in 1961-62**.
- **How the budget estimates it** (`government.py`, A-RT8): 12 times the budget month's subsidy, and the budget month is July, the
  dearest month. It came out under the paid figure in 1960-61 (644 against 911) and well over it in 1962-63 (1,953, after the spike).
- **For the 1963 crisis:**
  - A real part: the 1959 ration cuts plus rising rice costs, about Rs 600-1,100 lakh a year.
  - A method part: a noisy annual estimate.
- **The policy lever is J4,** the ration price at the 1961 spring halt.
- **Queued for 1961:** builds C17 (the estimate method) and C18 (why the rice cost jumps in 1962).

## Halt 3: the local-election campaign (1960-08, automatic, C3 a)
**Since June** (checks of the June answers):
- **The July budget** (5 July): revenue Rs 4,569 lakh, spending **Rs 6,886 lakh**, deficit **Rs 2,317 lakh**.
  - The Plan is at pace 0.8 and the recapitalisation is in (**Rs 363 lakh**, forced).
  - The Appropriation Act passed on 28 July; demands for grants were carried, with one cut motion carried 68-64.
- **An error of mine in the steer (J3):** the administration and police head is **Rs 2,033 lakh, Rs 160 lakh below last year's Rs 2,193
  lakh**. You chose to hold it at last year's level. The budget pin was written as a cut of 160 on top of removing its growth.
- **The Finance Bill** (the 4% sales tax, J2) is through its clause stage (3 of 36 amendments adopted). Its third reading is marked, so
  the run halts there next.
- **Three June ordinances lapsed on 16 August** (Village Panchayats, Electricity Supply, Abkari Second Amendment): the budget business
  left no time for their bills. All three were routine and paper. The local polls run under Act 12 of 1959, so nothing in the election
  changes.
- **Work began on 1 July** on the Walayar cement works and the **Cochin export processing zone** (Willingdon Island).
- A textile strike (8,600 workers, Thrissur and Kollam, 11 days) ended at 6.7%.
- **August:** approval **33.0%**; KSC 38.1%, CPK 31.0%; prices +3.8%; poverty 49.4%; unemployment 4.1%; cover **5.5 months**; rice
  stocks 2.9 months.
- The House shows 159 seats: one is vacant. No death appears in the events; this is to be checked in the run review.
- Inside the kickoff bands.

**The local polls** (15 November, Act 12 of 1959): 1,366 village panchayats, 12,595 wards (965 SC/ST, 1,366 women's), electorate
9.61 million, expected turnout 61%.

| Division | Bodies | KSC share / councils | CPK share / councils | Other councils |
|---|---|---|---|---|
| Travancore | 470 | 42.3% / 382 | 25.8% / 0 | TTNC 88 (9.2%) |
| Cochin | 116 | 46.9% / 116 | 26.4% / 0 | |
| Malabar | 358 | 29.7% / 0 | **47.1% / 324** | League 34 (10.4%) |
| Canara | 422 | 42.6% / 392 | 16.0% / 0 | League 30 (13.4%); KJV 8.7%, none |
| **Total** | 1,366 | **38.4% / 890** | **32.4% / 324** | TTNC 88, League 64 |

Expected vote: KSC 38.4%, CPK 32.4%, Loyalists 8.1%, independents 6.3%, KSP 5.1%, League 4.7%, TTNC 4.2%, KJV 0.8%. Councils are
counted by majority of wards and follow the division's lead closely, so Malabar is the CPK's and the rest the KSC's.

### Suggestions (recommended first)
- **L1. Campaign effort** (a log-share shift per party, within plus or minus 0.5; you act above the parties).
  - (a) **None:** each party's own campaign, as the engines draw it.
  - (b) KSC +0.2: the governing party's machine.
  - (c) Your figures.
  - Recommended (a): the general election in February is the test that matters, and a thumb on the scale here carries into the
    November card's standings.
- **L2. Local understandings** (a party standing down takes no ward in a whole division).
  - (a) **None.**
  - (b) The League stands down in Canara for the KSC: the KSC likely gains Canara's 30 League councils. It could be paired in
    canon with KSC goodwill in Malabar, which the engine cannot express division by division.
  - Recommended (a): a KSC-League pact is a general-election question (the November card), as it was in real Kerala in 1960.
- **L3. The lapsed ordinances:** (a) **accept** (paper, no effect on the polls); (b) bring the bills back in the winter session.
  Recommended (a), with the Village Panchayats bill also listed for winter.
- **L4. My J3 error.**
  - (a) **Correct it:** rerun 1960 from January on the same seed with the pin fixed (head set to Rs 2,193 lakh from July).
    - January to June replays exactly (same seed, same steer to June), so the spring halt's outcomes hold.
    - From July the draws may differ slightly. Your earlier answers stay in the steer.
  - (b) Accept the deeper cut as canon (Rs 160 lakh off administration and police). It lowers the deficit, but it is not what you decided.
  - Recommended (a).

**Recommended: L1 (a), L2 (a), L3 (a), L4 (a).**

**Answer (user, 2026-11-21):** "Can we change the outlook of the campaigns, increase the voter turnout for CPK and reduce to KSC on the back
of some displeasure in handling of the land issue and increased poverty rate. Also we have to find a way to fix the subsidy as it should
be a dynamic number, rather than a fixed rice price. We may have to overhaul the system through a PDS scheme later to give subsidized
grain to only BPL households not all the people and rest would take the market price, still controlled by the government."
- **Campaign:** effort CPK +0.3, KSC -0.2 (Claude's sizes, within the 0.5 cap). Also a politics event from August for six months:
  grievance land +0.03, prices +0.02, approval -0.01. It carries into the general-election campaign.
- **L2 (a), L3 (a), L4 (a)** as recommended (not objected to). The administration pin is corrected to Rs 2,193 lakh, and 1960 is rerun
  from January on seed 1960.
- **The ration:** a dynamic subsidy (C17) and a targeted PDS for BPL households with a controlled fair price for the rest (C19), both in
  `collab/BUILDS-BEFORE-1961.md`. Until then the ration price is your choice at the 1961 spring halt (J4).

## Halt 4: the Finance Bill's third reading (1960-08-02, marked, J8 a)
**The rerun's checks:**
- January to June replayed exactly: Acts 1, 3 and 7, and the no-confidence motion lost 72-78.
- The July budget now holds administration and police at Rs 2,193 lakh: spending **Rs 7,046 lakh**, deficit **Rs 2,477 lakh**.
- The August displeasure event is in: approval 32.6% (33.0% without it); KSC 38.0%, CPK 31.1%.
- The Village Panchayats ordinance (April) lapsed on 16 August again, as accepted (L3).

**The vote:**
- The Kerala Finance Bill 1960 carries the general sales tax at 4% from 1 September (J2; foodgrains exempt).
- Party lines: aye 82 (KSC); no 77 (CPK, Loyalists, League, TTNC, KJV, KSP); independents free. Expected support 51.3%, controversy 0.3.
- 36 amendments were moved at the clause stage and 3 adopted (the Government's).
- **A lost division is retaken once with members recalled; a second loss defeats the Finance Bill.** That is a confidence matter and
  would halt the run.

**Choices:**
- (a) **Proceed** with the 4% tax.
- (b) Concede: accept the opposition's dilution, which raises support. The tax rise becomes smaller or none, and the revenue is lost.
- (c) Defer the third reading to the winter session.
- (d) Withdraw.

**Recommended: (a).**
- The party line holds a majority of five.
- The Government won the February confidence vote 78-72, though 6 abstained.
- The revenue is needed for the reserves (June card). The engine books it late (builds C15).

If it passes, the steer sets `tax.sales.rate` 0.04 from September (written now; removed if the bill falls before then).

**Answer (user, 2026-11-21): "Proceed".** The steer records the decision and sets `tax.sales.rate` 0.04 from 1960-09 (the live rate was 0.03 from April 1959).

## Halt 5: the winter session (1960-11-07, planned)
**Since August** (checks of the earlier answers):
- **The Kerala Finance Act 1960** (Act 13, assent 15 August).
  - The third reading was carried **77-74**, closer than the party line (82-77): some members were absent or abstained.
  - The general sales tax is **4% from 1 September**. The Appropriation Act is Act 12.
- **The local polls (15 November)** were held under Act 12 of 1959. Council results:

  | Division | KSC | CPK | Others |
  |---|---|---|---|
  | Travancore | 326 | 58 | TTNC 84, Loyalists 2 |
  | Cochin | 93 | 23 | |
  | Malabar | 42 | 293 | League 23 |
  | Canara | 345 | 28 | League 48, Loyalists 1 |
  | **Total** | **806** | **402** | TTNC 84, League 71, Loyalists 3; 99 with no majority |

  - In August, before your campaign answer, the forecast was KSC 890 and CPK 324.
  - The CPK now also takes councils in Travancore, Cochin and Canara.
- **The Manjeri by-election (1 September)** was won by E. Abdulla Sahib (CPK) with 41.7%. This fills the vacant seat; the House is back
  to 160. Why the seat fell vacant is still to be checked in the run review.
- **October:** Soviet covert funding of the CPK (about Rs 9.7 lakh a year) is **exposed**. CPK voting intention dipped from 31.1% to
  29.6%, then recovered to 30.5% by November. This is an engine draw, to be worded in the review.
- **Openings and starts:**
  - Light engineering under licence (diesel engines, pumps) began in October.
  - The High Range Colonisation Scheme reached 60 colonies (9,759 families).
  - A cyclone struck on 6 November with no deaths.
- **November:**
  - Approval is **33.0%**; intention KSC 38.6%, CPK 30.5%.
  - Prices +3.4%; poverty (12-month) 48.8%; unemployment 3.7%.
  - Reserve cover 5.6 months.
  - **Rice stocks are down to 1.5 months**, the import floor: imports now hold them there.
- No no-confidence motion was drawn for this session. Inside the kickoff bands.

**The order paper** (15 sittings, 7-28 November; sittings 9 and 10 reserved for the supplementary demands). All 12 bills are routine,
on paper only. Five *could* carry effects if you give them contents:
- **General Sales Tax (Amendment)** and **General Sales Tax (Second Amendment):** the sales tax is already at 4%.
- **Village Panchayats (Second Amendment):** the bill you listed for winter (L3).
- **Agricultural Income Tax (Amendment).**
- **Co-operative Societies (Second Amendment).**

The rest are Entertainment Tax (Second Amendment, held from 1959), Motor Vehicles Taxation, District Boards, Stamp (two), Registration,
and Weights and Measures.

### Suggestions (recommended first)
- **W1. Order.**
  - (a) Village Panchayats (Second Amendment) first, then the paper's order.
  - (b) The paper's order.
- **W2. Contents.**
  - (a) **All as paper:** no new tax or local-government effects two months before the election.
  - (b) Give the Agricultural Income Tax bill a schedule rise (revenue, at a cost among planters and the KSC's own base).
- **W3. The General Sales Tax (Second Amendment) Bill** (controversy 0.27, the highest on the paper).
  - (a) **Defer to 1961:** a second sales-tax debate after the 77-74 vote is avoidable before the poll.
  - (b) Take it as paper.
- **W4. Marks.** (a) **None.** (b) Mark the supplementary demands.
- **W5. Rice imports** (stocks at the 1.5-month floor before the February poll).
  - (a) **Keep the floor:** imports hold stocks there, and the winter harvest refills them.
  - (b) Raise it to 2.0 from December, at a cost in reserves (cover 5.6 months).
- **W6. Your own proposals.**

The 1961 election campaign has its own halt next, after this session: the KSC-League question (L2), manifestos and effort.

**Recommended: W1 (a), W2 (a), W3 (a), W4 (a), W5 (a).**

**Answer (user, 2026-11-21): "All as recommended".** W1 (a), W2 (a), W3 (a), W4 (a), W5 (a).

## Halt 6: the general-election campaign (1960-11-30, planned, C1 a)
**The winter session** (7-28 November): Acts 20 to 27 of 1960 assented; the Stamp Bill went to a select committee.
- The Village Panchayats (Second Amendment) Act passed (Act 21).
- The General Sales Tax (Second Amendment) Bill was deferred, as you chose.
- The supplementary demands were carried 78-74.
- **The Government lost two routine bills:** Motor Vehicles Taxation 71-74, and District Boards 74-75 with one KSC rebel.
  - In both cases the ministry carries on, as in 1958 and 1959.
  - Both bills were paper only, so nothing in the engines changes.
- No no-confidence motion was drawn.

**The election:** polling is in February 1961, first past the post, on the new 1951-census map. 160 seats; electorate 10.9 million.
Today: approval 33%; intention KSC 38.6%, CPK 30.5%. The Left Front (CPK and KSP) is in force from 1956.

**Look-aheads to March 1961** (one draw each from this halt; not canon):

| | KSC | CPK | League | TTNC | Loyalists (vote) | Government |
|---|---|---|---|---|---|---|
| As things stand: votes | 29.9% | 37.5% | 4.7% | 4.1% | 10.7% | |
| As things stand: seats (engine's own 90% range) | **46** (51-91) | **93** (47-89) | 12 | 9 | 0 | **CPK majority** |
| With a KSC-League front: votes | 32.9% | 35.0% | 7.9% | 4.4% | 9.3% | |
| With a KSC-League front: seats (range) | **81** (47-85) | **56** (53-95) | 14 | 9 | 0 | **KSC majority** |

**How to read this:**
- **The election is a toss-up.** The engine's own ranges overlap widely. In the first look-ahead the campaign draws moved about 7 points from
  the KSC to the CPK between January and polling day.
- **An engine fault drives much of that swing (E1 below):**
  - In the first look-ahead, the NSS (December), then the SNDP and **the Church** (February) all "declare for" the CPK.
  - The engine picks the side for each community body by a coin toss, with no leaning.
  - A Church endorsement of the communists is not credible for 1960 Kerala; nor, after 1959, is one from the NSS.
- **Other faults, for the builds file** (they act after the poll, in 1961):
  - (i) In the unsteered look-ahead, CPK ministers were sworn into Pattom's cabinet after the CPK won. A steered run halts at the result for
    your decision, so this does not touch canon.
  - (ii) Voting intention jumps after the poll (KSC 49.5%) against the votes cast.

### Proposals and suggestions (recommended first)
- **E1. The community bodies' endorsements** (a fix, not canon).
  - (a) **Give each body a leaning:**
    - the Church and the Samastha never declare for the CPK;
    - the NSS leans 3 to 1 toward the Government (Pattom is a Nair leader);
    - the SNDP is left free.
    - These are weak assumptions logged as A-PC-E1.
    - The run is rerun from January on the same seed. January to November replays exactly, because the endorsement draws only come
      in the election window, and the random draws are taken as before.
  - (b) Leave it as drawn.
  - Recommended (a).
- **E2. A pre-poll alliance.**
  - (a) **A KSC-League front ("Democratic Front")** from December, with seat sharing. The real Congress-League-PSP alliance won Kerala in
    February 1960. In this world the League holds 71 councils and Malabar seats.
  - (b) None: the KSC fights alone.
  - The front gave the KSC a majority in its single draw, but the ranges overlap. It is a canon choice, yours.
- **E3. The land-and-poverty displeasure** (your August event, six months).
  - (a) **Let it end in January** as set.
  - (b) Extend it to the poll (February), to favour the CPK further.
- **E4. The two November defeats:** (a) **the ministry carries on** (routine bills).
- **E5. Your own proposals:** campaign issues, a manifesto promise or an event, written as an event shock.

**Recommended: E1 (a), E2 (a), E3 (a), E4 (a).** After your answer:
- I make the E1 fix and its test.
- I rerun 1960 from January (the earlier answers stay in the steer).
- I then take the run through December to its end and into the run review.

**Answer (user, 2026-11-21): "Two corrections, for E1 - Put SNDP to back CPK more likely and E2- No alliance, maybe post poll if needed".** E1 with the SNDP leaning to the CPK (A-PC-E1); E2 none (post-poll if needed); E3 (a); E4 (a). The run is redone from January.

**Amended (user, 2026-11-21): "Don't change endorsements now wait for 1961".** E1 moves to the 1961 builds (A4). The rerun was stopped (archived r7-stopped), the halted run restored, and the year resumes from this halt with the endorsements drawn as before.
