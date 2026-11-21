---
period: 1960
status: proposed          # skeleton -> proposed (year proposal for the user) -> approved
summary: ""
sim_runs: []
months: [1960/01, 1960/02, 1960/03, 1960/04, 1960/05, 1960/06, 1960/07, 1960/08, 1960/09, 1960/10, 1960/11, 1960/12]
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
<!-- At the close: one paragraph per domain that moved, with links to the months. -->

## Months
- [[January 1960]]: timeline/1960/01.md
- [[February 1960]]: timeline/1960/02.md
- [[March 1960]]: timeline/1960/03.md
- [[April 1960]]: timeline/1960/04.md
- [[May 1960]]: timeline/1960/05.md
- [[June 1960]]: timeline/1960/06.md
- [[July 1960]]: timeline/1960/07.md
- [[August 1960]]: timeline/1960/08.md
- [[September 1960]]: timeline/1960/09.md
- [[October 1960]]: timeline/1960/10.md
- [[November 1960]]: timeline/1960/11.md
- [[December 1960]]: timeline/1960/12.md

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

