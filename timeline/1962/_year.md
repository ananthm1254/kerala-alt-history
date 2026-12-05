---
period: 1962
status: proposed          # skeleton -> proposed (year proposal for the user) -> approved
summary: ""
sim_runs: [v3-kickoff-1962-s1962, v3-propose-1962-s1962, v3-propose-1962-run, v3-lookahead-1962-to-12]
months: []   # no month pages from 1960 (user, 2026-11-21): the Chronology
---

# 1962

## Year proposal 1962, part 1 (for the user)
*Written by Claude (Opus 5.5), 2026-12-05, on the halt method (skill simulate). The first year on Core v3, with the Rust engine as the
single economic owner (user, 2026-12-05). Nothing here is canon until approved.
Approval: **approved by the user, 2026-12-05**: D4 changed ("we don't want Indian operation here, India would prefer to operate in its own
land"); "everything else approve as recommended". E1 (the Third Plan) was added after the user asked when the next Plan falls.*

Answer by letter and option ("D1 (a)"), or **"approve as recommended"** for the whole page.

### The shape of the year
- **At home:** the KSC-League coalition under Pattom (88 of 160, 87 with Vamanapuram vacant) enters its second year. The Land Reforms Bill
  comes out of select committee and passes in March, in force 1 April. On the same day the Food Security Corporation takes over the
  ration, sold at cost. The restored agricultural income tax also starts in April. Half the Senate is renewed in March and Vamanapuram
  votes in July.
- **Money:** the June budget (ME 1138) and the fourth Annual Plan tranche. Your standing direction of 22 November is a Kerala devaluation
  in 1962 or 1963 (B2).
- **Abroad:** India's Emergency and its war with China (20 Oct-21 Nov) are the year's largest event next door, together with India's
  reserve squeeze (an IMF stand-by on 9 July, wholesale prices +6.1% from March to August). Also: the Cuban crisis (October), the opening
  of Vatican II (11 October), an aborted coup in Ceylon (January), and the Asian and Commonwealth Games.
- **Weather:** the real monsoon was weak (Kerala 3,376 mm against 4,258 in 1961; June only 245 mm). See D3.

### Where the evidence comes from
- **Engines:** Core v3 from the approved World cut 1961-12, with the Rust engine owning every economic flow from January (`year.econ_rs_mode`
  2). The 1962 builds are done (`collab/BUILDS-BEFORE-1962.md`, re-scoped in `collab/core-v3/V3-1962-BUILDS-MODE2.md`).
- **Runs:**
  - the kickoff ensemble `v3-kickoff-1962-s1962` (20 seeds, shocks on);
  - the plain run `v3-lookahead-1962-to-12` (seed 1962, shocks off: the same basis as the steering run).
- **Which figure wins** (user, 2026-12-05): the Rust engine's, unless another engine handles the item more robustly.
- **Reading the two:** the economy is read from the plain run. A fault makes every shocked seed's output too low (G1). Politics is read
  from the bands.
- **Real world:** `research/real/1962.md` (researched, not fact-checked; open items marked [?]).

### A. What the runs show (not canon)
| Figure | Jan | Jun | Dec | Ensemble band, Dec (p10-p90) |
|---|---|---|---|---|
| Government approval | 33.9% | 37.4% | 39.6% | 35.3-38.1% |
| Vote intention KSC / CPK | 39.9 / 31.8 | 40.9 / 31.2 | 41.8 / 30.6 | |
| Unemployment (Rust measure) | 9.0% | 8.8% | 7.7% | 9.3-12.2% |
| Poverty | 44.1% | 45.3% | 40.4% | 43.5-48.0% |
| Consumer prices (1939=100) | 413.8 | 413.9 | 413.1 | 412.9-415.7 |
| Reserve cover | 5.3 months | 5.3 | 4.2 | 3.4-4.0 |

- **Output:**
  - GDP for 1962 is about Rs 761 crore at current prices, against Rs 759 crore approved for 1961.
  - Prices are flat.
  - The ensemble median is lower (Rs 697 crore), but that is fault G1, not risk.
- **Treasury** (Rust, calendar 1962):
  - revenue Rs 6,469 lakh;
  - deficit Rs 2,712 lakh.

  v3 counted ration sales as revenue, so its 1961 figures are not on the same basis (G4).
- **Trade:**
  - exports Rs 12,233 lakh;
  - imports Rs 16,631 lakh, rising from about Rs 1,070 lakh a month in January to Rs 1,580 lakh in December;
  - cover falls from 5.3 to 4.2 months.

  This is the year's main economic risk, and the background to B2.
- **The ration and the Corporation:**
  - sales are Rs 296 lakh a month at cost, with no subsidy;
  - the Corporation ends the year with no debt and Rs 481 lakh in cash.
- **The House** (the plain run): 19 Acts.
  - Of note: the Land Reforms Act (12 March), the Appropriation and Finance Acts (August), and a Temple Entry (Extension) Act in March
    (G3).
  - The CPK brings a Kudikidappukar (hutment dwellers) Bill in August (C2).
  - No fall and no split in the plain run.
- **The Senate** after March: KSC 34, CPK 9, IND 3, TMK 2 and others. No one holds two seats.
- **Vamanapuram** (July): the KSC holds it in the plain run (56% on a 72% turnout).

### Links and levers in force at 1 January 1962
- **Rust engine** (mode 2): it owns production, prices, wages, households, the Treasury, banks, trade and the ration. v3 keeps
  demography, health, education, politics, the legislature, government, land and society, all fed from the Rust month.
- **New for 1962:**
  - the Food Security Corporation (`fsc.on` from April; borrows from the banks; Rs 443 lakh opening capital; halts at Rs 1,200 lakh of
    debt);
  - the quarterly sunset on any price below cost (`food.ration.subsidy_sunset_months` 3);
  - by-elections, vacancies and January rolls;
  - the Senate renewal with no person in two seats;
  - the two-thirds rule for constitutional bills;
  - the land feed into households and politics;
  - the jobs response `labour.emp_elasticity` 0.5.
- **Levers the decisions start from:**
  - ration at cost;
  - agricultural income tax at the full 1957-58 schedule from April;
  - Plan pace 0.8 (1961);
  - peg 1:1 to the rupee, following India's moves (`fx.follow_inr` 1; Kerala's own step is `fx.border_mult`).

### B. The halts, the House and money
**B1. The halts.**
- **Planned:**
  - **June:** the budget, the Annual Plan tranche and the July order paper.
  - **October**, if D1 is (a): the Sino-Indian war's outbreak (20 October), so you set the Kingdom's stance with the year's own figures in
    front of you.
- **Unplanned:** a halt at each major draw: a ministry falling, a constitutional bill reaching a vote, the Corporation's debt ceiling, the
  cover rule, a hazard with more than 300 deaths, a bank loss.
- **Your role:** Leader of the House again.
- (a) **As listed**, non-autonomous.
- (b) June only.

**Recommended: (a).** The war is the year's largest outside event, and its card needs the run's own October figures.

**B2. The devaluation (your direction, 22 November 2026: 1962 or 1963).**
- (a) **Decide at the June halt**, with a look-ahead of the cover path to 1963. The size and the month are set there, if it is to be 1962.
- (b) Put it off to 1963 now.

**Recommended: (a).** Cover falls from 5.3 to 4.2 months as imports rise, so June is the natural moment to judge it.

Caveat: the Rust engine passes a devaluation through to prices weakly (3.3% of the CPI a year after a 30% step; the fix is deferred to
1963, A5 of the 1963 builds). The June card will say so, and give the price effect from the real range beside the engine's.

**B3. Western and IMF credit** (your direction of 22 November: allowed for Plan projects, with the US the main lender).
- (a) **Decide at the June halt** with the Plan's financing.
- (b) Seek no credit in 1962.

**Recommended: (a).**

### C. Land and society
**C1. The Land Reforms Act** (canon, 1961 halt 3: passing by March, in force 1 April). The engine passes it on 12 March as introduced.
- (a) **As introduced:**
  - a ceiling of 15 acres of double-crop paddy for a family of five, one more acre a member, 25 at most;
  - plantations and trusts exempt;
  - fair rent in Travancore and Cochin;
  - tenants may buy at 12 times the fair rent in 16 instalments;
  - transfers after 2 November 1961 disregarded.
- (b) Amended in select committee: name the change.

**Recommended: (a).** The 1961 decision already settled its contents. Real Kerala's 1962 amendments to the Agrarian Relations Act are the
model for any later amendment, not for this one.

**C2. The CPK's Kudikidappukar (hutment dwellers) Bill** (drawn for August in the plain run).
- (a) **Decide the Government's line at the June halt**, from the July order paper.
- (b) The Government opposes it now.
- (c) The Government takes it over now.

**Recommended: (a).** Its timing and wording are the run's own, and hut-dwellers' purchase was left out of the land bill on purpose
(1961).

### D. Abroad
**D1. The Sino-Indian war (20 October-21 November) and India's Emergency (26 October).** The Kingdom is armed-neutral and Non-Aligned
(Belgrade, 1961), and India is its neighbour, main market and rice source.
- (a) **Decide at an October halt** (B1). The likely menu: sympathetic neutrality (a statement against the use of force, relief and
  medical aid to India, no troops); a defence alert on the northern border; or open support for India (supplies, volunteers).
- (b) Fix it now: **sympathetic neutrality**, as above.
- (c) Strict neutrality, with no aid.

**Recommended: (a).** The choice bears on the budget (a defence alert), on opinion and on the CPK (real Indian communists were detained
under the Defence of India Rules, and the war split the CPI in 1964). It is best set with October's figures.

Engine limits:
- an opinion shock can only raise an issue against the Government (it cannot be aimed at the CPK);
- defence spending is a budget head.

**D2. India's Emergency at home.** India's detentions of communists do not reach the Kingdom (a sovereign state).
- (a) **News only**; anything for the CPK follows D1.
- (b) The Government restricts CPK activity under the 1957 Act.

**Recommended: (a).** There is no cause in the Kingdom's own law. The 1957 Act covers foreign funding, which is already referred to the
police (1961).

**D3. The monsoon.** The canon steering run has no weather draw (shocks off). Real 1962 was weak (June 245 mm, the year about 79% of
1961).
- (a) **Pin real 1962 rain** as a dated input, so paddy and hazards follow the real season.
- (b) Leave the year at normal rain.

**Recommended: (b), for now.** The Rust paddy response reads month ratios without seasonal weights (G1), so a pinned dry month would cut
paddy too far. Real rain is pinned once the 1963 builds weight it (A8). The weak season is noted on the year page as a real fact that the
run does not reflect.

**D4. Thumba and India's space committee (INCOSPAR, February 1962).** In the real world Thumba, on the magnetic equator near
Thiruvananthapuram, was chosen in 1962 for India's rocket range (first launch November 1963). Here it is Kingdom soil.
- (a) **India asks; talks open late in 1962**, and the terms are decided in 1963.
- (b) The Kingdom founds its own space committee instead.
- (c) Not this year.

**Recommended: (a).** A real event with a clear cause (the equator site), and Indo-Kerala science ties. It needs a canon decision on the
lease in 1963, not a build.

**Decided (user, 2026-12-05): no Indian operation in the Kingdom.** India prefers to build its range on its own soil, and does not ask for
Thumba. Where India sites it is news for a later year (not decided here; no site is named until researched).

**D5. Smaller items abroad (news only):**
- the Ceylon coup plot (January);
- Burma's coup (March), relevant to rice imports;
- the Cuban crisis (October);
- Vatican II (11 October): the Kingdom's bishops attend.

**Recommended: as news.**

### E. The Plan
**E1. The Third Five-Year Plan (added after approval, at the user's question).** The [[Second Five-Year Plan (Kerala)]] runs from
1 August 1958 to 31 July 1963. Its fourth and last full Annual Plan (1962-63) is set at the June 1962 halt. The Third Plan would start
on **1 August 1963**. In the engine it is the placeholder levers `plan.next.*`:
- start 1963-08;
- size 1.0 times the Second Plan's real level;
- growing with output;
- the Second Plan's sector mix.

So the year must set when the Planning Board drafts it and who settles its size and priorities.
- (a) **The Planning Board drafts it in 1962:**
  - its terms of reference (size range, priorities, financing, including any Western or IMF credit, B3) are set at the June halt;
  - a draft outline is published in the winter (decided at the October halt, with the war's effects in view);
  - the Plan is adopted at the 1963 June halt, with the levers dated from 1963-08.
- (b) Draft and adopt it all in 1963.
- (c) Delay the Third Plan a year (a "plan holiday", 1963-64), as India did in 1966-69.

**Recommended: (a).** A five-year Plan needs a year of drafting. The war and India's reserve squeeze bear on its size, and the October
halt gives them a voice before the outline.

### P. Premises and open points carried forward
- The ration stays at cost from 1 April under the Corporation (1961 D2, Act 20). Any price below cost lasts a quarter unless the House
  renews it.
- Unemployment on the pages is the engines' measure (about 9%). The 1961 figure is restated on that basis, with the old 3.7% as a note
  (decision 2026-12-05).
- Rice and every other figure: Rust's figure wins, unless another engine is more robust (decision 2026-12-05). The paddy level (Rust
  1.30 Mt against the approved 1961 harvest of 1.18 Mt) is settled in the run review.
- Devikulam inquiry: still to report (its judge unnamed).

### G. Engine faults and gaps found while preparing this (method, not canon)
- **G1. Dry-season rain shocks** (engine fault). In shocked runs v3's month rain ratio reaches the Rust paddy unweighted by season.
  - Every seed's GDP is low: median Rs 69,717 lakh against 76,076 plain.
  - The steering run is unaffected (shocks off).
  - Queued: 1963 builds A8.
- **G2. The month's Acts were missing from run events** (bug). Fixed: V3-327, reporting only.
- **G3. A Temple Entry (Extension) Act passes in March in the plain run, from a CPK bill of 1953** that the kernel carried as a
  government bill (to check). If it is drawn in the steering run, its contents are settled at the June card or in the review.
- **G4. Revenue's basis changes.** Rust's Treasury does not count ration sales as revenue, and v3's 1961 figure did. The year page gives
  both bases for 1961-62.
- **G5. Bank loans rise from Rs 3,919 to Rs 6,794 lakh in the plain run (+73%).** A credit surge, to be checked in the run review
  (Rust's opening loan book against its new term credit).
- **G6. Imports rise about 50% between January and December.** Partly turnkey machinery for the Plan (R3). The run review checks it
  against the Plan's import content.

### H. Scheduled 1962 events that need no decision
- **January:** the electoral roll revision; the Vamanapuram vacancy.
- **March:** the Senate half renewal.
- **1 April:**
  - the Land Reforms Act in force;
  - the Food Security Corporation takes the ration;
  - the agricultural income tax at its full schedule.
- **June:** the monsoon (normal rain, D3).
- **July:** the Vamanapuram by-election.
- **August-September:** the Asian Games, Jakarta (24 Aug-4 Sep).
- **November-December:** the Commonwealth Games, Perth (22 Nov-1 Dec). The sport engine draws the Kingdom's entry and results, as in 1958.

### I. After approval
1. The steering file `sim/steer/1962.yaml` goes to `status: approved`:
   - non-autonomous;
   - `parliament.halt_sessions: [budget]` and the role Leader of the House;
   - the decisions as directives or shocks where they act.

   Entries also go in `state/decisions.md`.
2. The steering run: `python -m kerala_sim.core_v3.year run 1962`, seed 1962. It halts at June (and earlier at any major draw). After
   June, `resume --stop-at 1962-10` for the war halt (D1).
