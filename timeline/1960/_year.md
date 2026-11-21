---
period: 1960
status: approved          # skeleton -> proposed (year proposal for the user) -> approved
approved: "2026-11-21"
summary: "The KSC ministry holds on through a 77-74 Finance Act (sales tax 4%) and the first panchayat elections (KSC 806 councils, CPK 402); growth 5.3% but the reserves fall to 5.2 months; Soviet funding of the CPK is exposed; a public servants' strike closes the year before the 1961 election."
sim_runs: [world-1960-01_1960-12-steer-s1960, kickoff-1960-s1960]
months: []   # no month pages from 1960 (user, 2026-11-21): the Chronology
---

# 1960

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1960, part 1 (for the user)
*Written by Claude (Opus 5.5), 2026-11-21, on the 1960 halt method (skill simulate). Nothing here is canon until approved.
Approval: **approved as recommended by the user, 2026-11-21** ("Approve as recommended").*

Answer by letter and option ("D2 (a)"), or **"approve as recommended"** for the whole page. Questions that need the run's own months wait
for a halt; where that is the recommendation, the option says so.

### The shape of the year
- **At home:**
  - The KSC ministry of Pattom A. Thanu Pillai holds 82 of 160, with approval near 33% and the CPK 7 points behind.
  - 1960 is a double campaign year: the first Kingdom-wide **local elections in November** (Act 12 of 1959) and the **general election
    in February 1961** on the 1951-census map. The Delimitation Act comes in the spring session.
- **Money:**
  - The second Annual Plan comes with the July budget. On today's engines the July 1960 budget's deficit is Rs 2,564 lakh, two thirds of
    it created by the Reserve Bank.
  - Run on to 1963, that spending empties the reserves and forces a devaluation (M below). The June halt is where that is decided.
- **Land:** the Land Reforms Commission's report stays unpublished (1959 C d). The CPK will campaign on it before both elections.
- **Outside:**
  - India splits Bombay State (1 May) and signs the PL-480 grain deal (4 May).
  - Ceylon votes twice; Sirimavo Bandaranaike becomes Prime Minister on 21 July.
  - The U-2 affair, OPEC (14 September) and the Moscow conference of communist parties (November) reach the CPK as news.

### Where the evidence comes from
- **Kickoff** `kickoff-1960-s1960`: 30 seeds from the approved 1959 World, autonomous, status quo, to December 1960.
- **Preview** `_p1960_preview`: 30 seeds to December 1961, through the general election (February 1961, entered as a draft in the steer).
- **Growth probe** `sim/backtests/miracle-1960-66/REPORT.md`, for your question on a short economic miracle: one seed to 1966.
- **Engines:** everything to 21 November, with the 1960 builds you approved "as built". The taxation engine is in shadow.
  - **One fix made at this kickoff (A-CS-5b):** the communal tension index overflowed and crashed every 1961 run. From 1960-01 it
    measures mobilisation against a strong year, not against a near-zero opening. Approved years are unchanged.
- **Steering draft:** `sim/steer/1960.yaml`.
- **Real world:** `research/real/1960.md`, researched and **not yet fact-checked**. Real facts below are pending that check.
  - Weak: no Kerala budget, price or harvest figures for 1960; commodity prices not searched; Ceylon vital rates missing.

### A. What the ensembles show (not canon)
Bands are the 10th, 50th and 90th percentiles across seeds. The economy is the same in every seed (seed variation does not reach it,
C3), so it is one run's economy under thirty draws of politics.
- **Economy (December 1960):**
  - GDP **Rs 745 crore**; total real growth **5.3%** (the 1959 harvest carried into the year); consumer prices **+2.2%**.
  - Unemployment **3.6%** (labour engine); poverty **48.6%** on the 12-month measure (50.1% in 1959).
  - Rice stocks 2.5 months.
- **Money:**
  - Reserve Bank cover falls from 6.8 to **5.3 months** by December, and to 4.2 by December 1961 (preview).
  - **The July 1960 budget (every seed):** revenue **Rs 4,569 lakh** (no new tax measures), spending Rs 7,133 lakh, deficit **Rs 2,564 lakh**.
  - Financed by Rs 792 lakh of market loans, Rs 784 lakh of foreign Plan credit, Rs 80 lakh of ways and means, and **Rs 1,643 lakh
    created by the Reserve Bank**.
  - The 1961 budget's deficit is Rs 3,192 lakh.
  - The Annual Plan's outlay is the Second Plan's Rs 19,200 lakh a year on pace, of which 83% is spent.
- **Opinion:** approval **31.2-34.3%** (median 33.0); vote intention **KSC 38%, CPK 31%**; unrest low (0.03).
- **The general election, February 1961 (preview, 30 seeds):**
  - **KSC 89 seats** (range 41-106); CPK 51 (34-102); Muslim League 12; TTNC 9.
  - A KSC majority in 25 seeds, a KSC-League coalition in 3, **a CPK government in 2**.
  - The Thanu Pillai leadership changes in 2 of 30 seeds after the election.
- **Major draws in 1960** (each a halt in a non-autonomous run):

  | Draw | Seeds | When |
  |---|---|---|
  | The government falls (no-confidence or a lost vote) | **8 of 30** | January to November |
  | A member dies; a by-election inside the World | 11 of 30 | any month |
  | The Tamil Taluks movement demands regional autonomy | 4 of 30 | February-November |
  | Britain and the United States ask for a ceiling on cotton cloth exports (as Japan 1957, Hong Kong and India) | 3 of 30 | October-December |
  | The Kannada Janata Vedike splits | 1 of 30 | August |

- **The government agent:** about 2 executive measures in 1960 and 5 in 1961, mostly tax steps (plantation, sales, excise, agricultural
  income). About 28 Acts a year, most of them routine. A general sales tax act and a state-control education act each come in 2 of 30
  preview seeds.
- **The local elections (November, build test run):** about 1,366 panchayats, a mean of 9.2 wards. The KSC wins most councils (about
  1,018), the CPK about 207. SC/ST members are 15% of the total, about 1,580 women.

### Links and levers in force at 1 January 1960
- **Live from 1959-01** (your 1959 choice): the D42 dated set:
  - remittances, Kuttanad, floods and landslides, fisheries, the health links;
  - the world price and capacity payroll, the land links (rent, tenure, prices, budget, tribunals, organisation);
  - education, research, infrastructure, the production links and abkari.
- **Off, each for a reason:**
  - C1 consumption (saving unstable);
  - K3 finance F1-F9 (bank lending 35% too low);
  - land class and politics; K7 poverty; household income; the ration quantity;
  - the taxation engine's four links (shadow since the 1960 builds; budget proposed below, D3).
- **Levers the year starts from:**
  - **The Plan:** pace 1.0, market-borrowing share 0.35, foreign-credit share 0.23 (the Soviet credit inside it).
  - **The ration:** issue price Rs 18.32 a maund, with the 1959 cuts acting as Rs 2 off the January repricing.
  - **Taxes:**
    - general sales tax 3%;
    - agricultural income tax at a tenth of the 1957-58 schedule (plantations and holdings over 15 acres);
    - plantation tax Re 1 an acre.
  - **Industry recapitalisation:** Rs 0 forced (your 1959 choice of Rs 350 lakh was not steerable then; lever `fiscal.recap.forced_lakh` now).
  - **Rice imports:** defend 1.5 months of stock.

### B. The halts and the House
**B1. Your role in the House.** (a) **Leader of the House again**; (b) a minister (name the portfolio); (c) the Speaker.
**Recommended: (a).** It worked in 1959 and carries the election-year programme.

**B2. The halts.**
- **Planned:** the spring session's opening (February), June (the budget, the Annual Plan and the July order paper), the local-election
  campaign (August, automatic), and the winter session with the general-election campaign (November).
- **Unplanned:** halts at each major draw (fall, regional demand, split, quota or credit offer).
- (a) **As listed**, non-autonomous.
- (b) The same, with standing rules for a fall (the KSC forms another ministry under a leader its members choose) and for a split (take it).

**Recommended: (a).** A fall in 8 of 30 seeds, months before two elections, is canon you should set at the time.

### C. The two elections
**C1. The general election date.** Due by February 1961 (the 1956 House's term).
- (a) **February 1961**, under the law in force at the December 1960 cutoff (first past the post; the 1951-census map, W7 a of 1959).
- (b) An early election in November 1960, alongside the local polls.

**Recommended: (a).** The map and the rolls are set for it, and a joint poll would bury the local elections. The campaign halt then comes
in November, with the winter session.

**C2. The Delimitation Act** (the 1959 report, 160 seats, 13 replaced). It is already decided (W7 a): enacted in the spring session.
No question here; the spring halt carries the bill and its contents.

**C3. The local elections** (Act 12 of 1959: polls on the 15th of November, counting by division in 3 rounds, municipal polls undated).
- (a) **Village panchayats only in 1960**, as the Act says; the campaign halt in August sets effort and any stand-downs.
- (b) Date the municipal polls for 1960 too.

**Recommended: (a).** Your 1960 build decision 7 left the towns undated, and Act 12's committee on tiers reports by 1962.

### D. Money and the Plan
**D1. The July budget and the second Annual Plan.**
- The draft deficit is Rs 2,564 lakh, with Rs 1,643 lakh created by the Reserve Bank.
- The growth probe (M) runs this status quo on: cover falls to about **1 month by mid-1963**, and the RBK devalues three times from
  November 1963 (37% in all) as prices rise 30-49% a year. Each devaluation was the model's choice at an RBK fork; in the steering run
  that fork halts and you decide.
- The 1958 rule of thumb was about Rs 500 lakh a year of RBK financing for a six-month cover floor.
- (a) **Decide at the June halt.** Claude brings a Plan the reserves can carry, with the levers below:
  - the pace, the borrowing and credit shares, and the tilts;
  - budget pins, tax measures, the industry recapitalisation and rice imports;
  - the 1961-63 reserve path for each choice.
- (b) A standing rule now: RBK financing capped at about Rs 500 lakh a year, with the Plan's pace cut to fit (about 0.6-0.7).
- (c) The engines as they are, and the 1963 crisis.

**Recommended: (a).** By June the run shows the spring revenue and the monsoon's start. The card makes the reserve path the first line.

**D2. The Soviet credit** (Rs 248 lakh, 2.5% over 12 years, for Kayamkulam unit 2).
- (a) **Move it to the new credits route from the July budget** (build A9: drawn over 4 years at its own rate), and set the
  foreign-credit share back to 0.20 from the same month, so it does not count twice.
- (b) Keep it inside the 0.23 share.

**Recommended: (a).** It ties the money to the project and the rate you signed.

**D3. The taxation engine's links** (shadow since the builds). Your build decision deferred their dates to this proposal.
- (a) **The budget link from July 1960**: the tax heads follow the engine's bases and schedules. Households, prices and politics stay in
  shadow for a year.
- (b) All four from July 1960.
- (c) Shadow for 1960.

**Recommended: (a).** The build session's recommendation. The tax link ran only inside the probe's lever push, so its own effect is not
separated.
Households and prices have no reader yet.

### M. A short economic miracle, 1960-66? (your question of 21 November)
You asked whether the economy can be steered into a short boom like those elsewhere, and whether revenue, the engines and household and
business wealth would keep up. You said I could refute it if it is not realistic.

**The verdict: an East Asian 1960s boom (8-10% a year) is not realistic for this Kerala in 1960-66, and today's levers would make it
worse.** Evidence: `sim/backtests/miracle-1960-66/REPORT.md`, one seed from the approved 1959 World.

**What the probe shows:**
- **The status quo has no boom.** After 5.2% in 1960, growth is 1.9, 2.8 and 0.3%, and the reserves run out in 1963 (above, D1).
- **A lever push** adds about half a point and brings the crisis forward: cover 1.0 month in 1963, the deficit 6.5% of GDP. The push
  is Plan pace 1.5, more borrowing and credit, tilts to industry and power, and a successor Plan of 8% of GDP.
- **Even 2 more points of productivity a year, added by hand,** give about 4% a year in 1961-63. Investment, exports and revenue do not follow.
- **Revenue does not keep up:** tax stays near **6% of GDP** in every run.
- **Exports do not respond:** about 17% of GDP throughout.
- **Wealth:**
  - Household deposits grow faster than GDP, but bank lending is flat: the banks lend about a quarter of their deposits.
  - Saving sits idle rather than funding firms.
  - No household net worth or firm equity is live, because the finance links are off.

**Why** (engine and economy alike):
- Investment is under 10% of GDP. The real booms ran at 22-27% [? secondary; research file].
- Productivity in the engine only tracks India's.
- Private investment has no levers.
- Manufactures cannot be sold abroad on price.
- The peg ties Kerala to the Indian rupee.
- The approved long-range outline already places the export turn at about 1966-72, after India's devaluation, with land reform first.

**Options:**
- (a) **Keep the outline.** 1960-65 aims at a Plan that keeps the reserves above the floor and avoids the 1963 crisis. Its growth cost is
  untested (no slower Plan was run); the June halt card shows the 1961-63 path for each pace. The missing mechanisms are built
  between years, so the outline's turn about 1966 can be a real boom:
  - productivity that rises with investment, schooling, openness and infrastructure;
  - private investment and credit as levers;
  - export manufacturing that responds to price and foreign investment;
  - saving that funds firms.
- (b) **Bring the turn forward to about 1962-63.** It needs the same builds in the 1961 build session, and policy preconditions the
  halts would set: settling the land report, a revenue reform, a capital-goods import window, foreign-investment terms, and a decision on
  the peg. This amends the approved outline. A boom then is possible, but it would be a Malaysia-like 5-6%, not Japan's 10%. That figure
  is Claude's judgement, unsourced.
- (c) **A lever push now** (the probe's L). Not recommended: the probe refutes it.

**Recommended: (a),** with the builds queued now in `collab/BUILDS-BEFORE-1961.md` (section M), so the choice between (a) and (b) can be
revisited at the 1961 proposal with the mechanisms in hand.
- Each build is a dated lever, off until you date it.
- The first thing the boom needs is not growth but **not losing the reserves in 1963**: D1 at the June halt.

### E. Land
The Commission's report has been with the Government, unpublished, since September 1959. Land salience is 0.33, second after governance.
- (a) **Held until after the general election; a bill promised in the KSC manifesto** (Claude's proposal). The CPK campaigns on the report
  before both polls, as you approved in principle in 1959 (with a KSC tenants' group).
- (b) Published at the spring session, with a bill for the 1961 House.
- (c) A tenancy bill in the winter session, before the election.

**Recommended: (a).** It is the 1959 line, and the halts can change it if the CPK campaign bites (the August and November cards).
Note for M: land reform comes before any industrial turn in the outline, so (b) or (c) is required if you choose M (b).

### F. Ceylon and the Kerala nationals
Ceylon votes in March (hung) and July (SLFP); Sirimavo Bandaranaike is sworn in on 21 July (pending fact-check). The 1958 offer to talk
about the Kerala nationals waits for a settled government.
- (a) **Congratulations in July and an offer to reopen the talks after the budget session.** The winter halt carries any reply.
- (b) News only.

**Recommended: (a).** It costs nothing, and the Tamil Taluks movement watches Ceylon (a regional demand in 4 of 30 seeds).

### G. Foreign draws
**G1. A Western ceiling on cotton cloth exports** (3 of 30 seeds, October-December).
- (a) **A halt** if it is drawn.
- (b) Accept a voluntary ceiling in advance.
- (c) Refuse in advance.

**Recommended: (a).** A small trade today, but it bears on M.

### P. Premises and open points carried forward
- **P1. The method:** halts, you as Leader of the House (B1), no builds during the year (anything new goes to `collab/BUILDS-BEFORE-1961.md`).
- **P2. Dates:**
  - the general election in February 1961 and the local elections in November 1960;
  - the 10% land-revenue grant from 1 April 1961;
  - the SC reservations lapse on 25 September 1961 unless renewed;
  - the census in March 1961;
  - the Senate's half elected in 1956 retires in March 1962.
- **P3. Projects:**
  - Kayamkulam unit 1 and the export mill are stalled (the industry account): the recapitalisation lever is now steerable (June halt).
  - Kayamkulam unit 2 starts under the Soviet credit.
- **P4.** The Devikulam inquiry sits; its judge stays unnamed until needed.

### Q. Engine faults and gaps found while preparing this (method, not canon)
- **Fixed:**
  - **The tension index overflow (A-CS-5b)**, which crashed every 1961 run; the suite passed (1,774).
- **Queued in `collab/BUILDS-BEFORE-1961.md`:**
  - **Two stale tests** (C11): they fail on main without the fix.
  - **A crash in the lever-push probe in 1964** (a complex number).
  - **The devaluation's price response** (30-49% a year after a 17% step) is unchecked.
  - **The preview tool labels the 1961 election `election_1956`.**
  - **A generated leader name, "E. Vasudevan Unnithan",** sits beside the cabinet's K. O. Vasudevan Unnithan (one seed).
- **Running-machine rule:** one heavy run at a time (user, 2026-11-21). Two ensembles together ran out of memory.
- **The economy does not vary between seeds (C3):** read politics from the bands and the economy from one run.

### H. Scheduled 1960 events that need no decision
- February: the spring session; India's budget at the end of the month; the Sino-Indian clashes (news).
- March and July: Ceylon's two elections. May: Bombay divided; PL-480.
- August-September: the Rome Olympics (Kerala's athletes compete on their own; India loses the hockey final to Pakistan, news).
- October: the AFC Asian Cup in South Korea (the 1960 "afc" decision as applied); the East Pakistan cyclones (a relief appeal is a halt option).
- November: the Moscow conference of communist parties and the CPK. The monsoon replays the IMD record: June-September 1,939 mm, a normal year.
- By-elections are held inside the World after a death.

### I. After approval
1. The steering file goes to `status: approved`:
   - non-autonomous, with the parliament block (B1) and sessions 1960-spring, 1960-budget and 1960-winter;
   - `stop_at` June and November (C1);
   - the Soviet credit (D2) and the tax link (D3) as dated directives;
   - entries in `state/decisions.md`.
2. The fact-checker checks `research/real/1960.md`.
3. The steering run starts on seed 1960 and halts first at the spring session's opening, with a halt card.

### Scheduled big events
- Jan: Year kickoff: demography, macro, firms, education annual runs
- May: India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) (Bombay State divided (Maharashtra and Gujarat), Bombay: 1 May 1960)
- Jun–Sep: South-west monsoon (onset about 1 June)
- Jul: The budget and the economic survey
- Aug–Sep: Summer Olympics (Games of the XVII Olympiad, Rome: 25 Aug – 11 Sep 1960)
- Oct: AFC Asian Cup finals (qualifiers before: research dates) (AFC Asian Cup, South Korea: 14 Oct – 23 Oct 1960)
- Nov: Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) (Moscow conference of communist parties (Sino-Soviet rift public), Moscow: Nov 1960 (month only))

## The year in brief
See "The 1960 batch" below.

## The 1960 batch (approved)
*Written by Claude (Opus 5.5), 2026-11-21. No month pages this year (user, 2026-11-21): the year is recorded in the Chronology below. **Approved by the user 2026-11-21 ("All as recommended").***

**Run:** `world-1960-01_1960-12-steer-s1960`, seed 1960.
- Halts 1-6 were answered in the session: `collab/1960-halts.md`.
- Archives:
  - r1-r2: the first runs;
  - r3: the run with the administration pin error;
  - r4-r6: each halt's paused run;
  - r7-stopped: the endorsement rerun, stopped at your word.
- Review: `collab/1960-run-review.md` (R1-R13).

### What changed after the proposal
- **Halt 1, spring session (February).**
  - The order paper was led by the [[Kerala Delimitation (Amendment) Act 1960]].
  - The [[Kerala Abkari (Amendment) Act 1960]] and the [[Kerala Land Tax (Second Amendment) Act 1960]] were given their contents.
  - The 1959 duplicate bills were withdrawn. The no-confidence motion was lost 72-78.
- **Halt 2, June (the budget and the Plan).**
  - The Plan runs at pace 0.8, with a 4% sales tax and administration held. Rs 350 lakh went to recapitalise the industry account. The
    ration price is left to the 1961 spring halt.
  - Your check of spending growth found the ration subsidy, not administration, behind it (builds C15-C18).
- **Halt 3, the local campaign (August).**
  - The campaign turned toward the CPK on displeasure at the handling of land and at poverty.
  - I found my error in the administration pin. 1960 was rerun from January, and January to June replayed exactly.
  - A dynamic ration subsidy and a targeted PDS are queued for 1961 (C17, C19).
- **Halt 4 (2 August).** The Finance Bill's third reading was carried 77-74.
- **Halt 5, winter session (November).** All the bills were taken as paper only; the second Sales Tax amendment was deferred to 1961.
- **Halt 6, the general-election campaign (November).** There is no pre-poll alliance; a post-poll arrangement is decided at the election
  halt if needed. The endorsement leanings wait for 1961 (A4).
- **Review.**
  - R3: the Soviet-funding exposure is canon. Your change to its effect (A-J2k) waits for 1961 (A5).
  - R4: the NSS endorsement is stated plainly.

### Method this year
- **Only breaking faults are fixed mid-year** (your rule, 2026-11-21). The tension-index crash (A-CS-5b) was fixed at the kickoff. Every
  other fault went to `collab/BUILDS-BEFORE-1961.md`, with ready patches for A4 and A5 in `collab/patches/`.
- **Month pages are retired.** The year page carries a dated Chronology instead; the skills and `year_status` follow.
- **One heavy run at a time:** the kickoff, the preview and the probes no longer run together.

### The year in brief
- **Politics.**
  - The KSC ministry of [[Pattom Thanu Pillai|Pattom A. Thanu Pillai]] holds **82 of 160** all year.
  - It wins the February confidence vote 72-78 and the Finance Bill 77-74, but loses two routine bills in November.
  - Approval holds near 32-33% (31.6% in December). Vote intention ends at KSC 37.6% and CPK 31.0%, a gap of 6.6 points (6.9 in
    January).
  - [[K. Ibrahim Haji]] (CPK) dies in April; the CPK holds Manjeri in September.
  - Soviet funding of the CPK is exposed in October, and the NSS declares for the CPK in December.
- **Local government.** The first [[1960 Kerala local elections|panchayat elections]] (15 November): KSC 806 councils, CPK 402, TTNC 84,
  League 71. 1,583 women and 1,910 SC/ST members are elected.
- **Law.** **28 Acts and 8 Ordinances.** Among them:
  - [[Kerala Delimitation (Amendment) Act 1960]] (Act 1);
  - [[Kerala Abkari (Amendment) Act 1960]] (Act 3);
  - [[Kerala Land Tax (Second Amendment) Act 1960]] (Act 7);
  - [[Kerala Finance Act 1960]] (Act 13);
  - the Village Panchayats amendments (Acts 16 and 21).
- **Money and the Plan.**
  - The ME 1136 budget (5 July): revenue Rs 4,569 lakh, spending Rs 7,046 lakh, a deficit of Rs 2,477 lakh with its new taxes.
  - The second Annual Plan runs at 0.8 of its pace.
  - Kayamkulam is recapitalised: the industry account goes from -Rs 218 lakh to +Rs 118 lakh in August.
  - Work begins on Walayar cement, the Cochin export processing zone, the electric steel mill and light engineering.
  - The Engineering College, the export mill and five irrigation projects open.
- **Economy.**
  - Real growth **5.3%**; income per head Rs 336, **+3.0%** real. The harvest is flat (1.194 Mt); plantations and the Plan's works carry
    the growth.
  - Prices **+2.2%** (December). Poverty **48.6%** (12-month mean; 50.1% in 1959). Unemployment 4.2%.
  - **The reserves fall:**
    - the current account is -Rs 1,222 lakh, and RBK reserves go from Rs 7,206 lakh to Rs 6,618 lakh;
    - cover is **5.2 months** in December (6.8 at the end of 1959);
    - this is the drain foreseen in June, and the 1961 budget is where it must be met.
- **Labour.** Strikes:
  - state transport (21,700 workers, February);
  - textiles (8,600, August);
  - **public servants (about 311,000, 27 December, 7 days)**, a month before the poll.
- **Abroad.**
  - Congratulations to [[Sirimavo Bandaranaike]] (July) and an offer to reopen the talks on the Kerala nationals.
  - India's PL-480 agreement and the Indus Waters Treaty; the Moscow conference shows the Sino-Soviet rift.
- **Society.** Population **22.42 million**; birth rate 37.3, death rate 15.9; adult literacy 64.1%. The High Range Colonisation Scheme
  reaches 60 colonies (9,759 families).
- **Sport.** Kollam Cashew Workers' Club win the 1959-60 league; Malabar beat Canara 6-0 in the inter-division final. FACT SC (Alwaye)
  lead the 1960-61 league in December.
- **Against India.** Income per head is **1.02** of India's (1.03 in 1959). India's strong 1960-61 (+5.0% real per head) outpaces
  Kerala's +3.0%.

### Open points (not decisions)
- The general election falls in February 1961, in the next year. Its result halts for you (post-poll arrangements, the ministry).
- Not named:
  - the Home Department's source for the Soviet-funding exposure;
  - the NSS's reasons;
  - the chair of the Land Reforms Commission.
- 1961 builds that touch the campaign and the result: A2-A5 (government formation after a defeat, intention after the poll, endorsement
  leanings, the exposure's effect).

### Decisions for the user (all approved as recommended, 2026-11-21)
1. **The year page and the Chronology.** (a) Approve as drafted. (b) Approve with changes. **Recommended: (a).** *Done: approved as drafted.*
2. **The wiki pages:**
   - [[Kerala Finance Act 1960]], [[Kerala Land Tax (Second Amendment) Act 1960]], [[Kerala Abkari (Amendment) Act 1960]] and
     [[Kerala Delimitation (Amendment) Act 1960]];
   - [[1960 Kerala local elections]];
   - the enactment section on [[Delimitation Commission (1958)]].

   (a) Approve. (b) Approve with changes. **Recommended: (a).** *Done: approved.*
3. **Act papers for the four Acts with settled contents** (Acts 1, 3, 7 and 13), skill bill-paper.
   - (a) Write them at approval (Haiku, four spawns).
   - (b) Only the Finance Act (Act 13).
   - (c) None.
   - **Recommended: (a).** *Done: four Act papers (skill bill-paper), linked from each Act's page.*
4. **The approved World and the State at 1 January 1961.** (a) Build them at approval, then the 1961 build session on
   `collab/BUILDS-BEFORE-1961.md`. **Recommended: (a).** *Done: `world_approved` built; "State at 1 January 1961" written.*

## Chronology
Markers: (R) real; (◇) real but altered; (◆) alternate, decided by the user; (S) the steering run `world-1960-01_1960-12-steer-s1960`.
No month pages from 1960 (user, 2026-11-21); this list is the year's record.

**January**
- 1 Jan (S): the [[High Range Colonisation Scheme]] reaches 56 colonies (9,039 families on five-acre plots).
- 19 Jan (R): the revised US-Japan Security Treaty is signed.

**February**
- 1 Feb (S): the [[Kerala Engineering College]] and the [[Kerala export composite mill]] (25,000 spindles, 500 looms) open.
- 3 Feb (S): the [[Popular Assembly of Kerala|Assembly]] meets for the spring session, opened by [[Chithira Thirunal|the Maharaja]]'s
  address. The Government withdraws the duplicate 1959 bills (◆, halt 1).
- 5 Feb (◆): the Assembly passes the [[Kerala Delimitation (Amendment) Act 1960]] on a voice vote (assent 14 February, Act 1; [[The Kerala Delimitation (Amendment) Act, 1960 (text)|text]]). It enacts
  the Commission's 1951-census map of 160 seats for the next general election.
- 10-11 Feb (S): [[A. K. Gopalan]]'s motion of no confidence in the [[Pattom Thanu Pillai|Pattom A. Thanu Pillai]] ministry is lost 72-78,
  with 6 abstentions.
- 11 Feb (S): the [[Kerala Legislature (Removal of Disqualifications) Act 1960|Removal of Disqualifications Bill]] goes to a select
  committee.
- 22 Feb (◆): the [[Kerala Abkari (Amendment) Act 1960]] (Act 3; [[The Kerala Abkari (Amendment) Act, 1960 (text)|text]]) raises the abkari duties by about a tenth from 1 July, after the rise of May 1959.
- 23 Feb (S): state transport workers (about 21,700) strike for 8 days and settle at 6.5%.

**March**
- 5 Mar (◆): the [[Kerala Land Tax (Second Amendment) Act 1960]] (Act 7; [[The Kerala Land Tax (Second Amendment) Act, 1960 (text)|text]]): Rs 3 an acre, holdings under 2 acres exempt, from 1 July.
  11 Acts by 17 March.
- 19 Mar (R): Ceylon's general election is hung (UNP 50, SLFP 46 of 151).

**April**
- 1 Apr (S): work begins on the electric steel and re-rolling mill (30,000 t a year). The Village Panchayats (Amendment) Ordinance is made
  (Ordinance 1).
- April (S): [[K. Ibrahim Haji]] (CPK, Manjeri) dies; his seat is vacant until September.
- April (S): Kollam Cashew Workers' Club win the 1959-60 [[Kerala Football League]].

**May**
- 1 May (R): Bombay State is divided into Maharashtra and Gujarat. 4 May (R): India signs the PL-480 wheat and rice agreement.
- 1 May (S): the five Travancore-Cochin irrigation projects (Peechi, Chalakudy, Wadakkanchery, Neyyar, Perinchani) are finished.
- May (S): Malabar beat Canara 6-0 in the inter-division championship final at Thrissur.
- 19 and 30 May (S): three more ordinances (Electricity Supply, Abkari Second Amendment, Land Tax).

**June**
- June (S): a strike stops the titanium pigment expansion for the month. Rice stocks fall to 2.5 months before the harvest.
- June (◆, halt 2): the Cabinet and the Planning Board settle the July budget and the second Annual Plan:
  - the Plan at 0.8 of its phased pace;
  - a general sales tax of 4%;
  - administration and police held at last year's level;
  - Rs 350 lakh to recapitalise the industry account (Kayamkulam unit 1);
  - the ration price left to the 1961 spring session.

**July**
- 1 Jul (S): work begins on the [[Walayar cement works]] (200,000 t a year) and the [[Cochin export processing zone]] (Willingdon Island).
- 5 Jul (◆): Finance Minister [[T. M. Varghese]] presents the budget for ME 1136: revenue Rs 4,569 lakh, spending Rs 7,046 lakh, a deficit
  of Rs 2,477 lakh, its tax measures included.
- 21 Jul (R): [[Sirimavo Bandaranaike]] is sworn in as Prime Minister of Ceylon after the SLFP wins the 20 July election. Kerala sends
  congratulations and offers to reopen the talks on the Kerala nationals (◆, halt 2 J9).
- 28 Jul (S): the [[Kerala Appropriation Act 1960]] passes on a voice vote (assent 9 August, Act 12). One cut motion was carried 68-64.

**August**
- 2 Aug (◆, halt 4): the [[Kerala Finance Act 1960]] is carried **77-74** at its third reading, closer than the party line, with several
  Government members absent. Assent 15 August, Act 13 ([[The Kerala Finance Act, 1960 (text)|text]]). The general sales tax rises from 3% to **4% from 1 September**; foodgrains stay
  exempt.
- August (◆, halt 3): the land report stays unpublished. Displeasure at the handling of land and at poverty spreads beyond the tenants,
  and the CPK campaigns on both.
- 16-31 Aug (S): the replacement Acts for the April and May ordinances pass: Village Panchayats (Act 16), Electricity Supply (Act 17),
  Abkari Second Amendment (Act 18).
- 19 Aug (S): textile workers in Thrissur and Kollam (8,600) strike for 11 days and settle at 6.7%.

**September**
- 1 Sep (S): the [[Kerala Legislature (Removal of Disqualifications) Act 1960]] (Act 19).
- 1 Sep (S): at the Manjeri by-election, E. Abdulla Sahib (CPK) holds the seat with 41.7% on an 81% turnout, a margin of 2.5 points. He
  takes his seat, and the House is full again at 160.
- 19 Sep (R): India and Pakistan sign the [[Indus Waters Treaty]] at Karachi.

**October**
- October (◆): Soviet funding of the CPK (about Rs 9.8 lakh a year) is exposed.
  - It is made public in a Home Department statement and reported in the press. The CPK denies it.
  - The party's vote intention falls from 31.1% to 29.6%, then recovers to 30.5% by November.
- 1 Oct (S): work begins on the light-engineering works under licence (diesel engines, pumps, implements). The High Range Colonisation
  Scheme reaches 60 colonies (9,759 families).

**November**
- 6 Nov (S): a cyclone strikes the coast; no deaths.
- 7-28 Nov (S): the winter session.
  - The Government is defeated on two routine bills: Motor Vehicles Taxation 71-74 (14 November), and District Boards 74-75 (17 November)
    with one KSC rebel, E. Vijayan. The ministry carries on (◆, halt 6).
  - The supplementary demands are carried 78-74.
  - Acts 20-27 include the [[Kerala Village Panchayats (Second Amendment) Act 1960]] (Act 21) and the Weights and Measures Act (Act 22).
  - The second Sales Tax amendment is deferred to 1961 (◆, halt 5).
- 15 Nov (◆, S): the first local-body elections under Act 12 of 1959 (1,366 village panchayats, 12,595 wards).
  - Councils: KSC 806, CPK 402, TTNC 84, Muslim League 71, Loyalists 3; 99 without a majority. Turnout 60.6%.
  - The CPK holds Malabar and gains councils in all four divisions.
  - 1,583 women and 1,910 SC/ST members are elected.
- November (R): the Moscow conference of communist parties shows the Sino-Soviet rift.

**December**
- 2 Dec (S): the Agricultural Income Tax (Amendment) Act (Act 28), the last of the year's 28 Acts.
- December (S): the [[Nair Service Society]] declares for the CPK in the coming general election.
- 27 Dec (S): about 311,000 public servants (clerks, teachers and hospital staff) strike for 7 days, a month before the general election.
  They settle at 4.5% (they asked 5.9%; the Government offered 3.6%).
- At the year's end:
  - approval of the Government is 31.6%; vote intention KSC 37.6%, CPK 31.0%;
  - prices are 2.2% above December 1959;
  - Reserve Bank cover is 5.2 months;
  - the general election is due in February 1961.

## Annual engines
Source: `world-1960-01_1960-12-steer-s1960` against `world-1959-01_1959-12-steer-s1959` (S)

| Engine | 1959 | 1960 | Note |
|---|---:|---:|---|
| Population, December (M) | 21.94 | **22.42** | mean for the year 22.20 M |
| Birth rate / death rate, per 1,000 | 38.1 / 16.0 | **37.3 / 15.9** | births 764,938, deaths 325,954 |
| Adult literacy | 63.9% | **64.1%** | Canara 55.0%, Cochin 65.8%, Malabar 61.3%, Travancore 67.5% |
| Urban share | 14.8% | **15.1%** | |
| GDP, current prices (Rs crore) | 680.8 | **745.0** | econ price level 1.156 to 1.206 |
| Real growth (total, chained) | 4.58% | **5.26%** | |
| Real income per head | — | **+3.0%** | population growth 2.21% |
| Income per head, current prices (Rs) | 314 | **336** | GDP over mean population |
| Poverty headcount | 46.2% | **44.7%** | |
| Workers (thousand) | 7,091 | **7,230** | |
| Tax / GDP | 5.40% | **5.99%** | |
| Overall budget balance / GDP | -1.34% | **-2.38%** | debt 10.4% of GDP |
| Exports / imports, % of GDP | 18.2 / 20.0 | **17.8 / 18.7** | current account 0.68% |
| Plantations, % of GDP | 19.5 | **19.1** | |
| Rice harvest (t) | 1,184,458 | **1,193,963** | virippu 480,153, mundakan 548,100, puncha 165,710 |
| Rubber / tea / coffee output (t, December) | 2,017 / 2,209 / 370 | **2,126 / 2,231 / 390** | |
| Teachers / hospital beds / road miles | 28,144 / 7,157 / 8,880 | **28,897 / 7,209 / 8,880** | pipeline: teachers 1,313, beds 837, dispensaries 12, roads 4,213 |
| Development projects open / jobs | 28 / 5,168 | **31 / 7,927** | |

Sport (state at December): inter-division final Malabar 6–0 Canara at Thrissur; league 1960–61 led by FACT SC (Alwaye).

National accounts (Rs lakh; 1960: accounts.year; 1959: accounts.year)

| Account | 1959 | 1960 | Note |
|---|---:|---:|---|
| Exports | 12,395 | **13,246** | 17.8% of GDP |
| Imports | 13,568 | **15,715** | 21.1% of GDP |
| Trade balance | -1,173 | **-2,468** |  |
| Remittances | 1,205 | **1,314** |  |
| Current account | -18 | **-1,222** | owner: accounts; econ's planned figure 0.68% of GDP; realised -1.6% of GDP |
| Capital account | 289 | **634** |  |
| Change in reserves | 271 | **-588** | from the second month the accounts cover |
| Government revenue | 9,341 | **9,805** | 13.2% of GDP |
| Government spending | 9,885 | **12,406** | 16.7% of GDP |
| Government net lending | -543 | **-2,600** | owner: accounts; econ's planned overall balance -2.38% of GDP; realised -3.5% of GDP |
| Household balance (receipts less payments posted) | 856 | **1,257** | consumption is not posted (D15 phase 1) |
| RBK reserves, December | 7,206 | **6,618** | owner: ledger; econ's own (synced each January from 1958): 6,859 |
| Public debt, domestic | 5,971 | **8,138** |  |
| Public debt, external | 416 | **1,050** | total 12.3% of GDP; econ: 10.4% of GDP |
| Bank deposits / loans | 10,183 | **10,832** | loans 3,373 |
| Poverty, cells (12-month mean, %) | 50.1 | **48.6** | December 41.0; series break from 1955 (the year page uses the mean); econ: 44.7 |
| Gini, cells (December) | 0.347 | **0.349** | econ: 0.301 |
| Unemployment, labour engine (year mean, %) | 4.8 | **4.2** | econ: 5.3 |

*Reading the table.*
- **Growth without a harvest:** real growth is total GDP growth (A-EC-G1). Income per head rises **3.0%** in real terms, with population
  up 2.21%. The rice harvest is flat (1.194 Mt against 1.184 Mt). The growth comes from:
  - plantations: rubber +5.4%, coffee +5.5% (December output);
  - the Plan's works: their output runs at Rs 351 lakh a year in December, against Rs 49 lakh;
  - investment: Rs 614 lakh against Rs 490 lakh in December, public investment Rs 161 lakh against Rs 25 lakh.
- **The budget's year:** calendar-year accounts show the previous July's budget at work.
  - The July 1959 budget (ME 1135) gives 1960's net lending of **-Rs 2,600 lakh** (-3.5% of GDP).
  - The July 1960 budget (ME 1136: revenue Rs 4,569 lakh, spending Rs 7,046 lakh, deficit Rs 2,477 lakh, its tax measures included) falls
    in 1961.
- **The reserves** fall from Rs 7,206 lakh to **Rs 6,618 lakh** (a change of -Rs 588 lakh). The current account moves to **-Rs 1,222
  lakh**, as imports rise 16% against exports' 7%. This is the drain the June card foresaw. Cover is **5.2 months** in December, from 5.9.
- **Public debt** rises to 12.3% of GDP (accounts; econ 10.4%): domestic Rs 8,138 lakh, external Rs 1,050 lakh (the Soviet credit and
  the Plan credits).
- **Two engines, two measures:** sentences use the labour engine's unemployment (4.2% for the year) and the cells' 12-month poverty mean
  (**48.6%**, from 50.1%). Econ's own figures are 5.3% and 44.7%.
- **Prices:** consumer prices +2.2% in December over December (`cpi_yoy`); econ's price level is up 4.3% (1.156 to 1.206).

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head, 1960 (current Rs) | 336 (GDP over mean population) | 328.2 (1960-61, NNP at factor cost per head) | 608 (GNP per head, 1962 report; *unchecked*) | S; Economic Survey 1999-2000, App. Table 1.1 (old series, base 1980-81); Central Bank of Ceylon, Annual Report 1962 (search snippet) |
| Kerala / India, income per head (current prices) | 1950 **1.23**, 1951 **1.23**, 1952 **1.18**, 1953 **1.06**, 1954 **1.17**, 1955 **1.18**, 1956 **1.01**, 1957 **1.06**, 1958 **0.99**, 1959 **1.03**, 1960 **1.02** | 238.8, 247.5, 238.8, 255.8, 233.8, 233.1, 273.6, 273.3, 298.1, 306.0, 328.2 (1950-51 to 1960-61) | — | S; same table; Kerala calendar years against India's April-March years |
| Real income per head, 1960 | **+3.0%** | **+5.0%** (1960-61; constant prices 1,285.8 to 1,350.3) | **+0.3%** (real product per head, 1962 report; real GNP about +3.7%; *unchecked*) | S; same tables |
| Literacy | 64.1% (adults) | 28.3% (1961 census, all ages; *unchecked*) | 65.4% (1953 census; *unchecked*) | S; definitions differ |
| Death rate, per 1,000 | 15.9 | 22.8 for the decade 1951-60 (*unchecked*) | not found for 1960 (about 10 in the 1957 file) | S; Economic Survey 1996-97, Table 10.2 |
| Infant mortality | not modelled yet | 146 for the decade 1951-60 (*unchecked*) | not found for 1960 (about 67-71 in the 1957 file) | as above |

*Why the ratio slips from 1.03 to 1.02.*
- **Volumes:** India has the better year. Its real income per head rises 5.0% in 1960-61 (a strong harvest and the Second Plan's last
  year), against Kerala's 3.0%. Kerala's harvest is flat.
- **Prices:** Kerala's income per head at current prices rises **7.0%** (Rs 314 to 336), India's **7.3%** (Rs 306.0 to 328.2).
- **Position:** Kerala stays just ahead of India at current prices and is about half of Ceylon's per-head income.
  - The Ceylon figure is a later revision read from a search snippet. The 1960 report's PDF could not be read.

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
- [S] Ceylon / Sri Lanka election | March 1960 Ceylonese parliamentary election, Ceylon: 19 Mar 1960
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
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | Bombay State divided (Maharashtra and Gujarat), Bombay: 1 May 1960 | prior knowledge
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
- [S] Ceylon / Sri Lanka election | July 1960 Ceylonese parliamentary election, Ceylon: 20 Jul 1960
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] The budget and the economic survey
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed

**August**
- [A] Independence Day, 15 August
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Virippu (autumn) rice harvest
- [A] Onam (Thiruvonam in Chingam)
- [S] Summer Olympics | Games of the XVII Olympiad, Rome: 25 Aug – 11 Sep 1960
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
- [S] Summer Olympics | Games of the XVII Olympiad, Rome: 25 Aug – 11 Sep 1960
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**October**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [S] AFC Asian Cup finals (qualifiers before: research dates) | AFC Asian Cup, South Korea: 14 Oct – 23 Oct 1960 | needs decision: afc (applied)
- [A] Domestic football: league and cup
- [S] Chess Olympiad | 14th Chess Olympiad, Leipzig: Oct 1960 (month only) | month only
- [A] Nobel prizes announced (world; any Kerala nominee or laureate)
- [A] North-east monsoon

**November**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Moscow conference of communist parties (Sino-Soviet rift public), Moscow: Nov 1960 (month only) | month only; prior knowledge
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

