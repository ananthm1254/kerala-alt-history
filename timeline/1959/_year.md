---
period: 1959
status: approved          # skeleton -> proposed (year proposal for the user) -> approved
summary: ""
sim_runs: []
months: [1959/01, 1959/02, 1959/03, 1959/04, 1959/05, 1959/06, 1959/07, 1959/08, 1959/09, 1959/10, 1959/11, 1959/12]
---

# 1959

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1959, part 1 (for the user)
*Written by Claude (Opus 5.5), 2026-11-20, for the 1959 pilot (`collab/pilot/1959-halt-format.md`). Nothing here is canon until approved.
Approval: **approved as recommended by the user, 2026-11-20** ("Approve as recommended").*

Answer by letter and option ("C (d)"), or **"approve as recommended"** for the whole page. Several questions can now wait for a halt,
when the run has more to show; where that is the recommendation, the option says so.

### The shape of the year
- **At home:** the KSC ministry of Pattom A. Thanu Pillai holds 82 of 160, with approval near 31% and the CPK 6 points behind in vote intention.
  The general election is due by February 1961 and the first local elections in November 1960, so 1959 is the last full year before both campaigns.
- **Money and the Plan:** the Second Plan's first Annual Plan comes with the July budget. On today's engines the deficit roughly triples (below, D).
  That is the year's biggest decision, and it belongs to the June halt.
- **Land:** the Land Reforms Commission reports. Real Kerala passed its Agrarian Relations Bill in June 1959; here the question is whether
  the KSC publishes the report, and when a bill comes (C).
- **Outside:** the Tibetan uprising (March) reaches the CPK as Cold War news. Ceylon loses Bandaranaike in September. India's Congress turns
  against Kerala's communists, but in this world that touches only the CPK's image.

### Where the evidence comes from
- Kickoff `kickoff-1959-s1959`: 30 seeds (1959-1988) from the approved 1958 World, autonomous, status quo, to December 1959.
- Preview `_p1959_preview`: 30 seeds to December 1960 (no election falls in it).
- **Engines:** everything built to 20 November, with the 56 D42 links **live from January 1959** (your choice, P1). C1 consumption is in shadow.
- Steering draft `sim/steer/1959.yaml` (status draft). Real world: `research/real/1959.md`, fact-checked 2026-11-15, carried over from the set-aside run.
- The 1959 work of 15-16 November (branch `adv/1959-spending`) is set aside. Where you answered the same question then, the option notes it,
  because that answer still says something about what you want.

### A. What the ensembles show (not canon)
Bands are the 10th, 50th and 90th percentile across seeds. Many bands are a single value (fault G1).
- **Economy:** GDP **Rs 681 crore** (Dec; 680.6-680.9); total growth about **5%** (econ's `econ_growth_per_head`, which is total growth, A-EC-G1).
  Consumer prices **+4%** (index 424); unemployment **4.5%**; poverty **50.1%** on the 12-month measure (48.3% in 1958).
- **Money:** Reserve Bank cover **6.9 months** in December. The current account is in surplus before the monsoon and in deficit after it.
- **Opinion:** approval **29.7-31.8%** (median 31.2); vote intention **KSC 37%, CPK 31%**. Unrest is low (0.03), and no seed draws a mass agitation.
- **The July budget (preview, every seed):** revenue **Rs 3,770 lakh**, deficit **Rs 1,920 lakh**, against Rs 596 lakh in 1958. It is financed
  by Rs 943 lakh of market loans, **Rs 913 lakh created by the Reserve Bank**, Rs 628 lakh of foreign Plan credit and Rs 27 lakh of ways and means.
  1960: deficit Rs 2,024 lakh, Rs 1,184-1,320 lakh of it created by the Reserve Bank, and the cover falls to **6.0-6.2 months** by end-1960.
  The new line is the D21 Annual Plan (from July 1959), which spends the Plan's core at its pace (Rs 15,700 lakh over five years).
  The 1 January state still says only the Plan's shares act; that is out of date.
- **Major draws in 1959** (each a halt in a non-autonomous run):

  | Draw | Seeds | When |
  |---|---|---|
  | The government falls (no-confidence or a lost vote) | **10 of 30** | spread from January to September |
  | A death and a by-election (held inside the World) | 11 of 30 | any month |
  | A Soviet credit offer for Kayamkulam | **7 of 30** | about May |
  | The Tamil Taluks movement demands regional autonomy (once the Kannada Janata) | 6 of 30 | February-December |
  | A party splits: the Kannada Janata Vedike's unification wing (3); the KML (1); the KSC itself (1) | 5 of 30 | |
  | A caste justice movement among bonded labourers | 1 of 30 | August |
- **The government agent:** about 6 executive measures and 1-2 bills a year. Almost every seed raises the plantation tax by acre.
  A **general sales tax** comes in 60% of preview seeds (10 of 30 in the kickoff) and an agricultural income tax in 8 of 30. About 28 Acts
  pass a year, most of them routine.

### B. The House, the stops and the agitation
**B1. Stops at the major draws.** The pilot makes these halts. The question is whether some should run on a standing rule.
- (a) **A halt card for each** (fall, Soviet offer, regional demand, split); you decide at the time.
- (b) **Standing rules:**
  - a fall: the Maharaja asks the KSC to form another ministry, under a new Prime Minister chosen by its members;
  - a split or a regional demand: take the draw;
  - halt only for the Soviet offer.
- **Recommended: (a).** A fall in a year with 33% odds, 18 months before an election, is canon you should set, and the pilot is meant to
  test the halts. If the cards come too often, switch to (b) at the first one.

**B2. A Liberation-Struggle-type agitation.** In real Kerala the NSS and the churches brought down a communist ministry over its Education Act
and land bill. Here the KSC governs with the NSS and the Church inside its own base, and the Teachers' Service Code (Act 13 of 1958) kept
management and grant-in-aid.
- (a) **The engines only.** No seed draws a front, and unrest is 0.03.
- (b) Pin a small aided-school managements' protest against the service code's appointment rules (spring session; no ministry at risk).
- (c) Pin a CPK-led tenants' and teachers' campaign over the land report (with C (d) it becomes the 1960 storyline sooner).
- **Recommended: (a).** The real movement's cause, a communist government acting against these institutions, is absent. A protest can still come by draw.

**B3. The government's programme in the House** (you are Leader of the House). The spring-session halt is the place to set the order paper.
The proposal only fixes what must be settled before then.
- (a) **Leave the programme to the February halt.** The engines' bills and the routine Acts come to you there.
- (b) Pin now: the Land Commission's report (C), a general sales tax bill for the July session, and the Delimitation Act timing (E).
- **Recommended: (a).** It is the format's point. C and E below settle the only two that need a date now.

### C. Land: the Commission's report
**Question.** The Land Reforms Commission (announced February 1958) reports in 1959. Land salience is the second highest issue (0.36 of 1.0,
after governance 0.50). The land engine (K1) and its links are live from January 1959, so rents, tenure and tribunals now carry through
to households and the budget.
- (a) **The engines.** The report comes when the draw says, and a bill only if the government agent picks one.
- (b) **Published in the July-August session, with a bill promised for the spring of 1960**, after the local elections are announced.
- (c) **A tenancy and ceiling bill in the winter session 1959.** Risk: an NSS-Church-League front, and a split among the KSC's landed members,
  14 months before the election.
- (d) **The report is received but not published; no bill in 1959.** The KSC is hesitant: it backs reform in words and slows it in practice.
  This is your answer of 15 November, given because jenmi and landowner support inside the party makes land a flash point for the 1961 and
  local elections. You also approved in principle a KSC tenants' group and a CPK campaign on the report in 1960.
- **Recommended: (d),** for the reason you gave, which still holds: approval is 31% and the CPK is 6 points behind. The July and November
  halts let you change it if the CPK campaign starts early.

### D. Money and the Plan
**D1. The first Annual Plan and the July budget.** Today's engines put the deficit at Rs 1,920 lakh (A), with Rs 913 lakh created by the
Reserve Bank. The 1958 rule of thumb was that the six-month cover floor allows about Rs 500 lakh of such financing a year.
Prices rise only 4% in the ensemble, which may be too mild (G4).
- (a) **Decide at the June halt.** The card will show the draft budget head by head and the Annual Plan's tranche, and give you the levers:
  - the Plan's pace (`fiscal.plan.pace`);
  - its borrowing share and foreign credit;
  - pins on budget heads;
  - a general sales tax.
- (b) **A standing rule now:** Reserve Bank financing capped at about Rs 500 lakh a year, with the Plan's pace cut to fit (about 0.6).
- (c) **The engines as they are:** the full pace, the deficit near Rs 1,900-2,000 lakh in 1959 and 1960, and the cover down to about 6 months.
- **Recommended: (a).** It is the decision the June halt exists for, and by June the run will show the spring revenue and the harvest.

**D2. A Soviet credit offer** (7 of 30 seeds, about May): 2.5% over 12 years, repayable in tea, rubber and cashew, for Kayamkulam unit 2.
- (a) **A halt** if it is drawn.
- (b) Pre-accept: sign it.
- (c) Pre-decline.
- **Recommended: (a).** It feeds the Cold War storyline, since the CPK's Soviet money was exposed twice. Note that signing moves no money on
  today's engines. At the halt it can be funded through the Annual Plan's credit settings, and a proper build is queued (Q3).
  You signed it in the set-aside run.

### E. The Delimitation Commission's report (December)
The Commission (appointed March 1958) reports by December 1959, fourteen months before the election (the 1951-census map: 160 seats, 13 replaced).
- (a) The report's map is adopted by an Act in the spring session of 1960, and the 1961 election runs on it.
- (b) The old map stands for 1961; the report goes to the following election.
- (c) **Decide at the November halt,** with the report and the year's politics in hand.
- **Recommended: (c).** Nothing before December depends on it.

### F. Ceylon after Bandaranaike
S. W. R. D. Bandaranaike was shot on 25 September and died on the 26th; Dahanayake governs to March 1960. The offer made after the 1958
riots to talk about the Kerala nationals is still unanswered.
- (a) **A message of condolence and a delegation to the funeral;** the talks wait for a settled government.
- (b) News only.
- **Recommended: (a).** It costs nothing and keeps the 1958 opening alive. The Tamil Taluks movement watches Ceylon (A: a regional demand in 6 of 30 seeds).

### P. Premises and open points carried forward
- **P1. Links:** the D42 set is live from January 1959 (moved from 1960 and 1961; `policy/params`). C1 consumption is in shadow
  (1959 is its calibration window), proposed for 1961.
- **P2. The year's method:**
  - three planned halts: the spring session opening, June (the Board's tranche, the budget and the July order paper) and the winter session opening;
  - halts at the major draws (B1);
  - you are Leader of the House; no builds during the year.
- **P3. Dates:** the general election by February 1961; local elections in November 1960; the SC reservations of 1955 lapse on 25 September 1961
  unless renewed; the census in March 1961.
- **P4. The Second Plan** as sized in your 1958 Board session; the five industry projects of the Board's list start from 1960 if the industry
  account can carry them.
- **P5.** Kayamkulam unit 1 is about 1961; the Vizhinjam port is decided at the 1961 mid-term review.

### G. Engine faults and gaps found while preparing this (method, not canon)
- **G1. Narrow bands.** The budget, prices, GDP (within 0.06%), rice stocks and power are the same in every seed: seed variation does not reach
  the economy. Carried from 1958. For the pages, the canon seed is one draw of politics on a fixed economy.
- **G2. Two tools, two cover figures.** The kickoff puts December's cover at 6.9 months and the preview at 6.2. Check which reading each takes
  before quoting it.
- **G3. Abkari revenue.** With its links live, abkari's revenue (about Rs 460 lakh a year) replaces A-TX3's take (Rs 340-400 lakh), a step
  in July's revenue. Check it in the run review.
- **G4. Money created and prices.** Rs 913 lakh created by the Reserve Bank in 1959, with prices up only 4%. Check the money-price link in the run review.
- **G5. Growth of 5%** against 1.97% in 1958. The set-aside review called a similar jump a base effect of the 1958 harvest, but on older engines.
  Check it again in the run review before any page quotes it.
- **G6. Tool:** `world propose` cannot see the budget, the Annual Plan or the financing mix. These figures came from the preview's seed digests
  (a lesson for the skills rebuild).
- **G7. Two poverty measures:** the monthly figure (43.6% in December) and the 12-month figure (50.1%). Pages publish the 12-month mean (G5 of 1956).

### H. Scheduled 1959 events that need no decision
- March: the Senate's half-renewal (the half elected in 1953); the Tibetan uprising and the CPK shock.
- India's budget at the end of February.
- The July budget and economic survey, with the first Annual Plan of the Second Plan.
- The monsoon replays the IMD record: a very wet June and July (873 and 1,156 mm), so flood and landslide draws are live.
- The EMS ministry's dismissal (31 July): void here; news only.
- Ceylon reinstates the death penalty (2 October).
- By-elections are held inside the World after any death. The Delimitation report comes in December.

### I. After approval
1. The steering file goes to `status: approved`, recording your decisions:
   - `autonomous: false`;
   - the parliament block (Leader of the House; sessions 1959-spring, 1959-budget, 1959-winter);
   - `stop_at` June;
   - pins for C and F;
   - entries in `state/decisions.md`.
2. The steering run starts with the canon seed, 1959. It halts first at the spring session's opening (February), with a halt card.
3. No builds during the year: anything new goes to `collab/pilot/1959-builds-queue.md`.

### Scheduled big events
- Jan: Year kickoff: demography, macro, firms, education annual runs
- Mar: Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) (Tibetan uprising; Sino-Indian tension, Tibet: Mar 1959 (month only))
- Jun–Sep: South-west monsoon (onset about 1 June)
- Jul: The budget and the economic survey

## The year in brief
<!-- At the close: one paragraph per domain that moved, with links to the months. -->

## Months
- [[January 1959]]: timeline/1959/01.md
- [[February 1959]]: timeline/1959/02.md
- [[March 1959]]: timeline/1959/03.md
- [[April 1959]]: timeline/1959/04.md
- [[May 1959]]: timeline/1959/05.md
- [[June 1959]]: timeline/1959/06.md
- [[July 1959]]: timeline/1959/07.md
- [[August 1959]]: timeline/1959/08.md
- [[September 1959]]: timeline/1959/09.md
- [[October 1959]]: timeline/1959/10.md
- [[November 1959]]: timeline/1959/11.md
- [[December 1959]]: timeline/1959/12.md

## Annual engines
<!-- Year-kickoff runs (demography, macro, firms, fiscal, education): headline numbers with run ids. -->

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head | | | | |
| Adult literacy | | | | |
| Death rate / life expectancy | | | | |
| Infant mortality | | | | |

## Schedule
**Every month:** The world this month: world, India, neighbours, with Kerala's reactions; Government approval and polls; Money: the peg, reserves, interest rates, banks; Prices: CPI, rice and tapioca; Monthly rainfall against normal; floods and landslides; Births and deaths of notable people.

**Hazards drawn every month:** government; disaster; epidemic; founding; order; party; strike; bank; crown.

**January**
- [L] Storyline: the change to German-style MMP
- [L] Storyline: the Kerala Raksha Samithi (1955), an ultranationalist, nativist Malayali ethnic movement across caste and religion, separate from the Loyalists and the Hindu nationalist line; its influence grows later (user 2026-11-12)
- [L] Storyline: the Loyalists as the seed of a later Hindu nationalist party, reformed under the influence of India's movement (RSS, Jana Sangh) (user 2026-11-12, revised the same day); watch the RSS question and communal tension
- [L] Storyline: relations with India: friendship with sovereignty, a minor military (user 2026-10-20)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: armed neutrality: force size and cost
- [A] Mundakan (winter) rice harvest
- [L] Storyline: the Kerala rupee's peg (1966 Indian devaluation; a float)
- [L] Storyline: outward policy: limited engagement through trade, not isolation (user 2026-10-20)
- [L] Storyline: reservation and affirmative action (India's from 1950; Kerala's decision later, user 2026-10-20)
- [A] Fix this year's moving festivals (Ramadan and the Eids, Easter, Onam, Pooram) into their months
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] School arts festival (Kalolsavam) | transplant
- [A] Domestic football: league and cup
- [A] National athletics championships
- [A] Domestic first-class cricket season
- [L] Storyline: monazite, thorium and the atomic powers
- [A] Year kickoff: demography, macro, firms, education annual runs

**February**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [M] Legislature business: bills, motions, acts passed

**March**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Tibetan uprising; Sino-Indian tension, Tibet: Mar 1959 (month only) | month only; prior knowledge
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [Q] Trade: exports by commodity at real world prices; the port
- [Q] Quarterly output estimate (from the annual macro path)
- [A] Puncha (summer) rice harvest
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] School-leaving examination (results in May)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)
- [M] Legislature business: bills, motions, acts passed

**April**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Puncha (summer) rice harvest
- [A] Thrissur Pooram (Medam)
- [A] Vishu (about 14 April)
- [A] Domestic football: league and cup

**May**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Lean season before the monsoon: food stocks and rationing
- [A] School-leaving examination (results in May)
- [A] Thrissur Pooram (Medam)
- [A] Inter-division football championship (a Santosh-Trophy analogue)

**June**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [Q] Trade: exports by commodity at real world prices; the port
- [A] Monsoon fishing lull and the post-monsoon catch
- [Q] Quarterly output estimate (from the annual macro path)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] School year opens (with the monsoon)
- [A] National film awards
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**July**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] The budget and the economic survey
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed

**August**
- [A] Independence Day, 15 August
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Virippu (autumn) rice harvest
- [A] Onam (Thiruvonam in Chingam)
- [A] The August snake-boat race on Punnamada lake | transplant
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed

**September**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [A] UN General Assembly session opens
- [A] Virippu (autumn) rice harvest
- [Q] Trade: exports by commodity at real world prices; the port
- [A] Monsoon fishing lull and the post-monsoon catch
- [Q] Quarterly output estimate (from the annual macro path)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] Onam (Thiruvonam in Chingam)
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**October**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Nobel prizes announced (world; any Kerala nominee or laureate)
- [A] North-east monsoon

**November**
- [A] Honours list on the sovereign's birthday
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [A] North-east monsoon
- [M] Legislature business: bills, motions, acts passed

**December**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: Mahé and France (E10)
- [A] Mundakan (winter) rice harvest
- [Q] Trade: exports by commodity at real world prices; the port
- [Q] Quarterly output estimate (from the annual macro path)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] Christmas
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] National literary awards
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [A] University results and convocation
- [A] North-east monsoon
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)
- [M] Legislature business: bills, motions, acts passed

