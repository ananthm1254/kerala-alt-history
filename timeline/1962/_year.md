---
period: 1962
status: approved          # skeleton -> proposed (year proposal for the user) -> approved
approved: "2026-12-06"
summary: ""
sim_runs: [v3-1962-01_1962-12-steer-s1962, v3-kickoff-1962-s1962, v3-propose-1962-s1962, v3-propose-1962-run, v3-lookahead-1962-to-12]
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

## The 1962 batch (approved)
*Written by Claude (Opus 5.5), 2026-12-06. Run `v3-1962-01_1962-12-steer-s1962` (seed 1962; rerun r2 after the V3-328 fix). Run review:
`collab/1962-run-review.md`. Halts: `collab/1962-halts.md`.*

### What changed after the proposal
- **D4:** no Indian rocket range at Thumba; India builds on its own soil (user).
- **E1:** the Third Plan was added, with the user's direction of a much larger Plan with structural change.
- **Halt 1 (June):** a 15% devaluation from September; credit talks with the US and the World Bank; the Plan tranche at the 1961 level;
  no new tax; the Kudikidappukar Bill to a select committee; the Planning Board to draft the Third Plan.
- **Halt 2 (October):** sympathetic neutrality, with Pattom's appeal and mediation offer; the CPK united in solidarity with China;
  approval left to the engine; the Third Plan outline (seven pillars, about 2.0 times).
- **Method:** the steer was read from another checkout until the June halt (V3-328, fixed), and the year was rerun from January. January
  to June was identical.

### The year in brief
- **Politics:**
  - The coalition strengthened. Approval rose from 33.9% to a peak of 41.0% (October) and ended at 39.6%; KSC 41.8%, CPK 30.6%.
  - The KSC held Vamanapuram (July), so the Government was back to 88 of 160.
  - The Senate's half renewal in March left the KSC at 34.
  - 21 Acts were passed: the Land Reforms Act (12 March), the Temple Entry (Extension) Act (24 March), the Finance Act (13 August) and
    18 routine Acts.
- **Food:** the Food Security Corporation took over the ration on 1 April and sold it at cost. It ended the year with no debt and Rs 481
  lakh in cash.
- **Money:**
  - The Kerala rupee was devalued 15% against the Indian rupee from September. Exports rose about a fifth, and reserve cover was
    4.3 months in December (5.3 in January).
  - The Treasury's balance was -3.5% of GDP, on a basis that leaves the ration off budget.
  - Bank credit grew fast.
- **Economy:**
  - GDP Rs 758.9 crore at current prices, with real growth about +2.4% (estimate).
  - Unemployment 8.7% (year mean, the engines' measure), poverty 41.8% (year mean).
  - Prices were flat within the year.
- **Abroad:**
  - The Kingdom stood sympathetically neutral in the Sino-Indian war, and Pattom offered to mediate.
  - The Planning Board's Third Plan outline aims at one of the world's fastest-growing economies.

### Open points (not decisions)
- The real monsoon of 1962 was weak (June 245 mm). The run had normal rain (D3).
- Indices change basis at the change of engine (run review R5): the consumer index, teachers, hospital beds and the death rate.
- India's war economy ran on the engine's own path.

### Decisions for the user (all approved as recommended, 2026-12-06; user: "approve as recommended")
1. **C1, the Temple Entry (Extension) Act 1962** (an old CPK bill passed as a government Act; Article 106 already opens public temples).
   - (a) **Keep it, as the Act that extends entry to temples under private and family trusts that are open to worshippers.**
   - (b) Treat it as void: the Acts are renumbered on the pages, and the run is left unchanged, since it is paper.

   **Recommended: (a).**
2. **C2, the rice harvest.**
   - (a) **About 1.18 Mt on the approved series** (normal rain). This is the robustness exception to "Rust wins": Rust's paddy level is not
     yet reconciled (1963 builds A6).
   - (b) Rust's paddy, 1.30 Mt (about 0.87 Mt of rice).

   **Recommended: (a).**
3. **C3, the Asian Games (Jakarta) and the Commonwealth Games (Perth).**
   - (a) **Small teams at both, no medal.**
   - (b) One bronze, in athletics.

   **Recommended: (a).** The engine gives 0.6 expected medals and no draw (1963 builds A15).
4. **The wiki pages** (proposed):
   - the Land Reforms Act 1962;
   - the Finance Act 1962;
   - the Temple Entry (Extension) Act 1962;
   - the 1962 devaluation;
   - the Third Five-Year Plan;
   - Kerala and the Sino-Indian war;
   - the Vamanapuram by-election;
   - the 1962 Senate election.

   **Recommended: approve.**
5. **Act papers** (skill bill-paper): **the Land Reforms Act 1962 and the Finance Act 1962.** Recommended.

**Recommended: 1 (a), 2 (a), 3 (a), 4 approve, 5 as listed.**

## Chronology
- 1 Jan (S): the electoral rolls are revised (10,896,608 electors). The Vamanapuram seat is declared vacant after R. K. Kunjan's death.
- 27-28 Jan (R): an attempted coup in [[Ceylon]] is stopped and 31 people are arrested.
- 10 Feb (R): India forms its space research committee (INCOSPAR). India builds its range on its own soil, and Thumba plays no part (◆).
- 19-25 Feb (R): India's general election (Congress 361 of 494).
- 2 Mar (R): Ne Win's coup in [[Burma]], a rice exporter to the Kingdom.
- Mar (S): the half renewal of the [[Senate of Kerala]] by single transferable vote, with seven senators nominated on the Government's
  advice. KSC 34, CPK 9. No member holds two seats. See [[1962 Kerala Senate election]].
- 12 Mar (◆): assent to the [[Kerala Land Reforms Act 1962]] (Act 4; [[The Kerala Land Reforms Act, 1962 (text)|text]]) and the Appropriation Act (Act 3).
- 24 Mar (◆): assent to the [[Kerala Temple Entry (Extension) Act 1962]] (Act 9).
- 1 Apr (◆):
  - the Land Reforms Act comes into force;
  - the [[Kerala National Food Security Corporation]] takes over the ration, at cost;
  - the agricultural income tax is levied at the full 1957-58 schedule.
- Jun (R): a weak monsoon onset in real Kerala (245 mm in June). The Kingdom's season is taken as normal.
- Jul (S): the [[1962 Vamanapuram by-election]]. N. A. Divakaran Asan (KSC) wins 56.4% on a turnout of 71.9%, and the Government is back
  to 88 of 160.
- Jul (◆): the budget for ME 1138: revenue about Rs 5,726 lakh, spending about Rs 8,578 lakh, no new tax. The Government opens talks with
  the United States and the World Bank on project credit for the Third Plan.
- 9 Jul (R): India takes a $100 million IMF stand-by as its reserves fall. India's wholesale prices rise 6.1% between March and August.
- 6 Aug (S): the CPK brings in a Kudikidappukar (hutment dwellers) Bill. The Government sends it to a select committee, promising a
  hutment clause in the Land Reforms Act's first amendment.
- 12-13 Aug (◆): assent to the Appropriation (No. 2) Act and the [[Kerala Finance Act 1962]] (Act 12; [[The Kerala Finance Act, 1962 (text)|text]]).
- 24 Aug-4 Sep (R/◆): the [[1962 Asian Games]] in Jakarta, with a small Kingdom team and no medal.
- 1 Sep (◆): the [[1962 devaluation of the Kerala rupee]]: 15% against the Indian rupee, by Government order to the
  [[Reserve Bank of Kerala]].
- 11 Oct (R): the [[Second Vatican Council]] opens, and the Kingdom's bishops attend.
- 16-28 Oct (R): the Cuban missile crisis.
- 20 Oct-21 Nov (R/◆): the Sino-Indian war. The Kingdom is sympathetically neutral:
  - [[Pattom A. Thanu Pillai]] appeals to India and China to cease fighting and settle by diplomacy, and offers to mediate;
  - relief and a medical team go to India;
  - the Defence Force is on alert on the northern frontier until the ceasefire;
  - the [[Communist Party of Kerala]] declares its solidarity with China.

  See [[Kerala and the Sino-Indian war]].
- 26 Oct (R): India proclaims an Emergency.
- Nov (S): the TMK's Contractors (Blacklisting) Bill and the CPK's Homestead Rights Bill are brought in.
- 22 Nov-1 Dec (R/◆): the Commonwealth Games in Perth, with a small Kingdom team and no medal.
- 24-30 Nov (◆): assent to the Industrial Disputes (Second Amendment), District Boards (Third Amendment), Appropriation (No. 3) and
  Buildings (Lease and Rent Control) Acts.
- 3 Dec (◆): assent to the Public Health (Amendment) Act, the year's 21st Act.
- Dec (◆): the Planning Board publishes the outline of the [[Third Five-Year Plan (Kerala)]], from 1 August 1963. It aims to make Kerala
  one of the world's fastest-growing economies through structural change: exports, industry and finance, power and transport, people,
  land, labour, and a Plan of about twice the Second's real size, within a reserve floor of three months.

## Annual engines
Source: run `v3-1962-01_1962-12-steer-s1962`, replayed for the year's totals (run review). The economic figures are the Rust engine's.
1961 is on the World engine's basis; see the notes.

*Revised 2026-12-07 (user-approved; `state/decisions.md`):* (1) November-December 1962 were re-stepped after the hydro fix (V3-388: the
power stations draw on their reservoirs; a dry November had idled half the modern factories in December). GDP for 1962 is **Rs 761.9
crore** (758.9 below), income per head Rs 330, December reserves Rs 56.1 crore and approval 39.9%; the other figures move by less than
the rounding. (2) The death rate below is on the 1950s schedule; from 1963 the series is revised to the real Kerala path, and 1962 on
the new basis is about 12 per 1,000 (estimate; 1963 run review C1).

| Engine | 1961 | 1962 | Note |
|---|---:|---:|---|
| Population, December (M) | 22.89 | **23.27** | births 771,000, deaths 386,000 |
| Birth rate / death rate, per 1,000 | 36.4 / 15.7 | **33.4 / 16.7** | v3's health core; the death rate's basis changes (R5) |
| Infant mortality, per 1,000 | not modelled | **90** | life expectancy 48.7 (men), 46.8 (women) |
| Adult literacy | 64.7% | **64.8%** | ages 7 and over: 54.6% (women 44.7%, men 64.6%) |
| Urban share | 15.3% | **15.4%** | |
| GDP, current prices (Rs crore) | 758.8 | **758.9** | |
| Real growth | 1.45% | **about +2.4%** | estimate, bridged at December 1961 prices |
| Income per head, current prices (Rs) | 335 | **329** | GDP over the mean population (23.10 M) |
| Real income per head | -0.7% | **about +0.6%** | population +1.7% |
| Poverty (year mean) | 48.8% | **41.8%** | December 39.8% |
| Unemployment (year mean, the engines' measure) | about 8.9% (restated; 3.7% on the narrow measure) | **8.7%** | December 7.8% |
| Taxes / GDP | 6.3% | **6.8%** | the ration off budget from April |
| Treasury balance / GDP | -3.9% | **-3.5%** | public debt Rs 16,862 lakh (external Rs 2,194 lakh) |
| Exports / imports, % of GDP | 17.5 / 21.9 | **17.0 / 22.2** | current account -3.9% of GDP |
| Reserve cover, December | 4.1 months | **4.3 months** | RBK reserves Rs 53.9 crore |
| Bank loans, December (Rs lakh) | | **6,788** | +73% in the year (R3) |
| Rice harvest | 1.18 Mt | **about 1.18 Mt** | approved series, normal rain (C2) |
| Teachers / hospital beds | 30,049 / 7,277 | **138,516 / 20,671** | v3 counts all teachers and beds (R5) |
| Food Security Corporation, December | | **Rs 481 lakh cash, no debt** | sales at cost from April |

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon | Source |
|---|---|---|---|---|
| Income per head, 1962 (current Rs) | 329 | 351.3 (1962-63 NNP per head) | not found | S; Economic Survey 1999-2000, App. Table 1.1 (base 1980-81) |
| Kerala / India, income per head | 1961 **1.00**, 1962 **0.94** | | | |
| Real income per head, 1962 | **about +0.6%** | **-0.6%** (1962-63) | not found | S; same table |
| Literacy | 64.8% (adults) | 28.3% (1961 census, 5+) | 71.9% (1963 census; *unchecked*) | definitions differ |

*Why the ratio falls from 1.00 to 0.94.*
- **Prices:** India's current income per head rose 4.4% as its prices climbed in the war year. Kerala's current figure is flat, and its
  prices fell at the turn of the year (R5).
- **Volumes:** Kerala's real income per head rose a little (about +0.6%), and India's fell (-0.6%). So Kerala gained in volume terms while
  losing at current prices.

### Against the Asian comparators (from 1962)
GDP per head in 2011 PPP dollars (Maddison Project 2020, `research/data/comparators_annual_1950_1965.csv`). Kerala is an **estimate**: the
India figure times the Kerala/India ratio at current prices. Malaysia's figures before 1963 are taken to be Malaya's (*unchecked*).

| Country | 1955 | 1960 | 1961 | 1962 | 1955-62 | Real GDP growth, 1962 |
|---|---:|---:|---:|---:|---:|---:|
| Kerala (est.) | 1,272 | 1,224 | 1,208 | **1,136** | per head about +4% (chained real) | about +2.4% |
| India | 1,078 | 1,200 | 1,208 | 1,208 | +12% | 2.9% |
| Ceylon | 2,131 | 2,064 | 2,050 | 2,067 | -3% | 3.8% |
| Malaya / Malaysia | 2,327 | 2,439 | 2,538 | 2,609 | +12% | 6.4% |
| South Korea | 1,411 | 1,548 | 1,606 | 1,621 | +15% | 3.9% |
| Taiwan | 1,895 | 2,157 | 2,228 | 2,326 | +23% | not in WDI |

Kerala stands at about 44% of Malaya's income per head (about 55% in 1955), 70% of Korea's and 49% of Taiwan's. Its own real income per
head rose about 4% over 1955-62, against 12-23% for India, Malaya, Korea and Taiwan; only Ceylon did worse. This is the gap the Third Plan
outline is aimed at.
