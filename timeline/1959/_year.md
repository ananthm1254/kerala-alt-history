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
See "The 1959 month batch" below.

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

## The 1959 month batch (draft, for the user)
*Written by Claude (Opus 5.5), 2026-11-21. This is the halt pilot (`collab/pilot/1959-halt-format.md`). The twelve pages are
`status: draft`; nothing here is canon until approved.*

**Run:** `world-1959-01_1959-12-steer-s1959`, seed 1959.
- Halts 1-5 were answered in the session: `collab/pilot/1959-halts.md`.
- Archives r1-r7: the set-aside run of 15 November, a crashed resume, and each halt's paused run.
- Review: `collab/pilot/1959-run-review.md`.

### What changed after the proposal
- **Halt 1, spring session (February).** The order paper was set. Your prices debate came in March, and the Government answered with a Rs 1 ration
  cut and a promise on jobs. The Agricultural Income Tax (Amendment) Act was given its contents: plantations and holdings over 15 acres, from 1 July.
- **Halt 2, the Soviet offer (May).** Signed: about Rs 248 lakh for Kayamkulam unit 2, on the line "state credits yes, party money no".
  The Foreign Contributions bill of halt 1 was dropped, because Act 13 of 1957 is already law (Claude's error). The year was rerun, and the
  rerun brought **three government defeats in February** (the ministry carries on).
- **Halt 3 (May).** A drawn split of the KSC was declined.
- **Halt 4 (June).** The Annual Plan's borrowing share was raised to 0.35, the foreign-credit share to 0.23 (the Soviet credit), and
  public works got +Rs 75 lakh; no new tax. The Rs 350 lakh industry recapitalisation could not be steered (build A5).
- **Halt 5, winter session (November).** You set the contents of the Panchayats and Municipalities, Essential Commodities and Debt Relief
  Bills, and a judicial inquiry into Devikulam. The 1951-census map for 1961 is confirmed.
- **Review (R1).** The ration cuts (Rs 2 a maund) take effect with the January 1960 repricing: the rule A-RT9b had overridden every ration
  price step since 1956 (build A2).

### Method this year
- **No builds during the year.** Every fault went to `collab/BUILDS-BEFORE-1960.md` (A1-A9, B1-B7, C1-C5, D1-D3).
- **New:** the skill `bill-paper` and the agent `bill-drafter`; halt cards with data-led bills whose contents you settle; look-aheads from a
  scratch copy of a halted run.

### The year in brief
- **Politics.**
  - The KSC ministry of [[Pattom Thanu Pillai|Pattom A. Thanu Pillai]] holds **82 of 160** all year, but loses three bills in February
    (73-73 and 63-63 on the Speaker's casting vote; 72-74).
  - Four ordinances lapse in August. The Appropriation (No. 3) Bill is carried **70-62**.
  - Approval holds near 32% (31.9% in December). Vote intention is KSC 37.6%, CPK 30.7%; the gap narrows from 7.4 to 6.9 points.
- **Law.** **24 Acts and 5 Ordinances.** Among them:
  - [[Kerala Agricultural Income Tax (Amendment) Act 1959]] (Act 2);
  - [[Kerala Finance Act 1959]] (Act 6);
  - [[Kerala Municipalities (Amendment) Act 1959]] (Act 8) and [[Kerala Village Panchayats (Amendment) Act 1959]] (Act 12), which set up the
    1960 local elections: an Election Commissioner, single-member wards, and SC/ST seats with one seat for women in every panchayat;
  - [[Kerala Essential Commodities (Control) Act 1959]] (Act 14);
  - [[Kerala Agriculturists' Debt Relief Act 1959]] (Act 17).
- **Money and the Plan.**
  - Sales tax goes to 3% (April); excise rises a tenth and a plantation tax of Re 1 an acre comes in (May).
  - The ME 1135 budget (7 July) has a deficit of about Rs 1,930 lakh after its new taxes (Rs 2,456 lakh printed before them).
  - The first Annual Plan of the [[Second Five-Year Plan (Kerala)]] is **Rs 2,042 lakh**, against Rs 3,862 lakh on the Plan's pace.
  - The [[Soviet credit for Kayamkulam (1959)]] is signed.
  - The industry account runs short: Kayamkulam unit 1 and the export mill stall. The Vizhinjam fishing harbour (August), the Aluva tyre
    works (September) and the Kottayam rubber-goods estate (November) open.
- **Economy.**
  - Real growth **4.6%**; income per head Rs 314, **+2.3%** real. The rice harvest is **1.184 Mt** (1958: 1.108 Mt) after a very wet June and July.
  - Prices **+4.4%**; poverty **50.1%** (12-month mean; 52.0% in 1958); unemployment 4.5%.
  - Reserve cover is **6.8 months**, after dipping to 5.0 in March. Rice stocks fall to 1.5 months in November.
- **Land.** The Land Reforms Commission reports in September; the Government does not publish it, and there is no land bill.
  [[Delimitation Commission (1958)]] reports in December.
- **Abroad.** Condolence and a funeral delegation for Bandaranaike (September). The Tibetan uprising (March) reaches the CPK as Cold War news.
- **Society.** Population **21.94 million**; birth rate 38.1, death rate 16.0; adult literacy 63.9%. A Hindu-Muslim clash at Tellicherry
  (March), and the Devikulam clash with Tamil-taluk agitators (20 November), followed by a judicial inquiry.
- **Sport.** Alappuzha Coir Mills SC win the 1958-59 league; Canara beat Travancore 1-0 in the inter-division final.
- **Against India.** Income per head is **1.03** of India's (0.99 in 1958): Kerala's harvest year against India's flat 1959-60.

### Open points (not decisions)
The month pages' open points are in `collab/scratch/1959-months/OPEN-POINTS.md`. None of these bodies or people is named:
- the chair of the Land Reforms Commission and of the Delimitation Commission;
- the Devikulam inquiry's judge;
- the failed banks;
- the foreign tyre maker at Aluva.

### Decisions for you
Answer by number, or "approve as recommended".
1. **The twelve month pages.** (a) Approve all twelve as drafted. (b) Approve with changes, by month. **Recommended: (a).**
2. **The enacting formula for Act papers** (skill bill-paper): "BE it enacted by the Maharaja and Parliament of Kerala in the ninth year of
   the Constitution as follows:—". (a) Approve. (b) Another wording. **Recommended: (a).**
3. **Act papers for the five Acts with settled contents** (Acts 2, 8, 12, 14, 17).
   (a) Write them at approval (Haiku, five spawns).
   (b) Later, with the skills rewrite.
   **Recommended: (a).**
4. **The unnamed chairs and judge** (open points). (a) Leave them unnamed until a later year needs them. (b) Name them now from the
   registry (Claude proposes). **Recommended: (a).**

## Annual engines
Source: `world-1959-01_1959-12-steer-s1959` against `world-1958-01_1958-12-steer-s1958`

| Engine | 1958 | 1959 | Note |
|---|---:|---:|---|
| Population, December (M) | 21.45 | **21.94** | mean for the year 21.72 M |
| Birth rate / death rate, per 1,000 | 38.7 / 16.2 | **38.1 / 16.0** | births 764,335, deaths 321,968 |
| Adult literacy | 63.8% | **63.9%** | Canara 54.8%, Cochin 65.6%, Malabar 61.1%, Travancore 67.2% |
| Urban share | 14.6% | **14.8%** | |
| GDP, current prices (Rs crore) | 629.3 | **680.8** | econ price level 1.119 to 1.156 |
| Real growth (total, chained) | 1.97% | **4.58%** | |
| Real income per head | — | **+2.3%** | population growth 2.27% |
| Income per head, current prices (Rs) | 296 | **314** | GDP over mean population |
| Poverty headcount | 48.3% | **46.2%** | |
| Workers (thousand) | 6,952 | **7,091** | |
| Tax / GDP | 5.41% | **5.40%** | |
| Overall budget balance / GDP | -1.14% | **-1.34%** | debt 8.1% of GDP |
| Exports / imports, % of GDP | 18.5 / 19.7 | **18.2 / 20.0** | current account -0.18% |
| Plantations, % of GDP | 19.6 | **19.5** | |
| Rice harvest (t) | 1,108,151 | **1,184,458** | virippu 487,200, mundakan 541,516, puncha 155,742 |
| Rubber / tea / coffee output (t, December) | 1,826 / 2,204 / 364 | **2,017 / 2,209 / 370** | |
| Teachers / hospital beds / road miles | 27,880 / 7,109 / 8,880 | **28,144 / 7,157 / 8,880** | pipeline: teachers 1,313, beds 698, dispensaries 9, roads 2,118 |
| Development projects open / jobs | 24 / 3,307 | **28 / 5,168** | |

Sport (state at December): inter-division final Travancore 0–1 Canara at Thrissur; league 1959–60 led by Kollam Cashew Workers' Club.

National accounts (Rs lakh; 1959: accounts.year; 1958: accounts.year)

| Account | 1958 | 1959 | Note |
|---|---:|---:|---|
| Exports | 11,610 | **12,395** | 18.2% of GDP |
| Imports | 12,541 | **13,568** | 19.9% of GDP |
| Trade balance | -931 | **-1,173** |  |
| Remittances | 1,188 | **1,205** |  |
| Current account | 209 | **-18** | owner: accounts; econ's planned figure -0.18% of GDP; realised -0.0% of GDP |
| Capital account | -15 | **289** |  |
| Change in reserves | 195 | **271** | from the second month the accounts cover |
| Government revenue | 8,837 | **9,341** | 13.7% of GDP |
| Government spending | 9,946 | **9,885** | 14.5% of GDP |
| Government net lending | -1,109 | **-543** | owner: accounts; econ's planned overall balance -1.34% of GDP; realised -0.8% of GDP |
| Household balance (receipts less payments posted) | 429 | **856** | consumption is not posted (D15 phase 1) |
| RBK reserves, December | 6,934 | **7,206** | owner: ledger; econ's own (synced each January from 1958): 7,178 |
| Public debt, domestic | 4,571 | **5,971** |  |
| Public debt, external | 127 | **416** | total 9.4% of GDP; econ: 8.1% of GDP |
| Bank deposits / loans | 9,839 | **10,183** | loans 2,918 |
| Poverty, cells (12-month mean, %) | 52.0 | **50.1** | December 43.7; series break from 1955 (the year page uses the mean); econ: 46.2 |
| Gini, cells (December) | 0.351 | **0.347** | econ: 0.300 |
| Unemployment, labour engine (year mean, %) | 5.1 | **4.8** | econ: 8.0 |

*Reading the table.*
- **Growth and harvest:** real growth is total GDP growth (A-EC-G1). Income per head rises **2.3%** in real terms, with population up 2.27%.
  The rise comes mainly from the harvest: rice 1.184 Mt against 1.108 Mt, after the very wet June and July (873 and 1,156 mm); plantations
  hold at 19.5% of GDP.
- **The budget's year:** the July 1959 budget (ME 1135) is booked to the 1960 ledger year, so 1959's accounts (net lending -Rs 543 lakh,
  -0.8% of GDP) show the 1958 budget at work. The 1959-60 budget's deficit, about Rs 1,930 lakh after its new taxes, falls in 1960.
- **Two engines, two measures:** sentences use the labour engine's unemployment (4.8% for the year) and the cells' 12-month poverty mean
  (50.1%). Econ's own figures are 8.0% and 46.2%. One owner for each is an open item.

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head, 1959 (current Rs) | 314 (GDP over mean population) | 306.0 (1959-60, NNP at factor cost per head) | about Rs 587 (derived: GNP Rs 5,677 million, population +2.5% on the 1958 base; *unchecked*) | S; Economic Survey 1999-2000, App. Table 1.1 (old series, base 1980-81); Central Bank of Ceylon, Annual Report 1959, Part I |
| Kerala / India, income per head (current prices) | 1950 **1.23**, 1951 **1.23**, 1952 **1.18**, 1953 **1.06**, 1954 **1.17**, 1955 **1.18**, 1956 **1.01**, 1957 **1.06**, 1958 **0.99**, 1959 **1.03** | 238.8, 247.5, 238.8, 255.8, 233.8, 233.1, 273.6, 273.3, 298.1, 306.0 (1950-51 to 1959-60) | — | S; same table; Kerala calendar years against India's April-March years |
| Real income per head, 1959 | **+2.3%** | **-0.2%** (1959-60; constant prices 1,288.7 to 1,285.8) | **+1.3%** (real product per head; real GNP +3.8%) | S; same tables |
| Literacy | 63.9% (adults) | about 25% (all ages, interpolated between the 1951 and 1961 censuses, *unchecked*) | 65.4% (1953 census, *unchecked*) | S; definitions differ |
| Death rate, per 1,000 | 16.0 | 22.8 for the decade 1951-60 (*unchecked*) | about 10.1-10.5 (the 1957 file's estimate; *unchecked*) | S; Economic Survey 1996-97, Table 10.2; research/real/1957.md |
| Infant mortality | not modelled yet | 146 for the decade 1951-60 (*unchecked*) | about 67-71 (*unchecked*; 1957 file) | as above |

*Why the ratio rises from 0.99 to 1.03.*
- **Volumes:** the main cause. Kerala's real income per head rises 2.3% (the rice harvest +6.9%, real growth 4.6% against population growth
  of 2.3%), while India's falls 0.2% in 1959-60 (its NNP +1.7% against population growth of about 2%).
- **Prices:** Kerala's income per head at current prices rises **6.1%** (Rs 296 to 314), with econ's price level up 3.3% (1.119 to 1.156).
  India's rises **2.6%** (Rs 298.1 to 306.0).
- **Position:** Kerala gains about 2.5 points on India in real income per head, and about 1 point on Ceylon. One good harvest does not settle
  the growth-trend question (A-EC-G2), and the review checks the 4.6% (R7).
- **Ceylon:** the per-head figure is derived, not read. The Central Bank gives real product per head +1.3%, and later revisions raise 1959 GNP
  to Rs 5,835-5,844 million.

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

