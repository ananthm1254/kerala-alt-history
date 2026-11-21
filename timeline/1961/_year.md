---
period: 1961
status: approved          # skeleton -> proposed (year proposal for the user) -> approved
summary: "The KSC falls two short and governs with the League (88 of 160); the ration is sold at cost and a Food Security Corporation is founded; the agricultural income tax is restored and a Land Reforms Bill introduced; growth slows to 1.5% as rubber and pepper fall, and reserve cover drops to 4.1 months."
sim_runs: [world-1961-01_1961-12-steer-s1961, kickoff-1961-s1961]
months: []   # no month pages from 1960 (user, 2026-11-21): the Chronology
---

# 1961

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1961, part 1 (for the user)
*Written by Claude (Opus 5.5), 2026-11-21, on the halt method (skill simulate). Nothing here is canon until approved.
Approval: **approved by the user, 2026-11-21**: the ration subsidy ends from January 1961 ("b from january", replacing D2; the 1959
cuts were meant to be temporary), and "take others as recommended" for the rest.*

Answer by letter and option ("D2 (a)"), or **"approve as recommended"** for the whole page. Questions that need the run's own months wait
for a halt; where that is the recommendation, the option says so.

### The shape of the year
- **At home:**
  - **The second general election comes first, in February,** on the 1951-census map of 160 seats. Pattom A. Thanu Pillai's KSC ministry
    goes in with 82 seats, approval near 32% and the CPK 6 points behind. There is no pre-poll alliance.
  - From 1961 the engines form a new ministry when the government changes hands, and a new government starts with fresh approval (builds
    A2, A3). The election result is a halt.
  - The census (reference date 1 March) and the first grants to the panchayats (1 April) follow.
  - The reserved seats for the former slave castes **lapse on 25 September** unless a constitutional amendment renews them (F).
- **Money:** the drain goes on. Reserve cover falls from 5.2 months to about 4.1 by December, and to **about 3.0 by December 1962**. The
  July budget's deficit is Rs 2,360 lakh, about 80% of it new Reserve Bank money. The June halt is where this is decided (D1).
- **The ration** is sold at cost from January, repriced every month: the 1959 cuts end (your decision, below).
- **Land:** the Commission's report has been held since 1959 for "after the general election". The year must decide what follows (E).
- **Outside:**
  - Ceylon's Tamil satyagraha and emergency (February to April).
  - The first Non-Aligned summit at Belgrade (September; the Kingdom was at Bandung in 1955).
  - India takes Goa (December).
  - Gagarin, the Bay of Pigs and the Berlin Wall reach the CPK as news.
- **The weather:** the monsoon replays the 1961 record, a very wet year: June to September about 150-175% of normal, with floods in July,
  August and September in the run.

### Where the evidence comes from
- **Kickoff** `kickoff-1961-s1961`: 30 seeds from the approved 1960 World, autonomous, status quo, to December 1961.
- **Preview** `_p1961_preview`: 30 seeds to December 1962 (the 1962 budget and the reserve path).
- **Engines:** everything to 21 November, with the 1961 builds (`collab/BUILDS-BEFORE-1961.md`): the panchayat grant, the change of
  ministry, the fresh approval of a new government, the endorsement and scandal fixes, the tax timing fix, the ordinance fixes, and
  (built after the first draft of this page, at your word "Do 2 and 3") the ration's twelve-month budget line and the repricing levers
  (C17, below). Both ensembles were rerun on it, and again with the ration at cost from January (your decision); the earlier runs are
  archived as `_archive_*-pre-c17` and `_archive_*-pre-ration-end`.
- **Steering draft:** `sim/steer/1961.yaml` (autonomous, the February election and the ration directives).
- **Real world:** `research/real/1961.md`, researched and fact-checked (2026-11-21; the last year with a separate fact-check, user's word).
  Corrections: India's census total and Kunhikoman as a partial strike-down.
  - Weak: no real Kerala budget, price, harvest or ration figures for 1961; no commodity prices; Ceylon and India vital rates missing.
  - One correction to carry: the Supreme Court struck at real Kerala's Agrarian Relations Act on **5 December 1961** (Kunhikoman), not in
    1962 as `research/real/1960.md` says.

### A. What the ensembles show (not canon)
Bands are the 10th, 50th and 90th percentiles across seeds. The economy is the same in every seed (C3), so it is one run's economy under
thirty draws of politics.
- **The general election, February 1961 (30 seeds):**
  - **KSC 88.5 seats on average** (range 68-104); CPK 51 (30-73); Muslim League 11.5; TTNC 9.
  - **Governments:** a KSC majority in 25 seeds; a KSC-League coalition in 3; **a CPK-led coalition in 2** (with the League in one, the
    TTNC in the other). The canon seed (1961) gives **KSC 79, CPK 63, League 9, TTNC 9**: a KSC-League coalition.
  - Pattom stays KSC leader in every seed. The CPK's leader is A. K. Gopalan in 26 seeds, E. M. S. Namboodiripad in 4.
- **Economy (December 1961):**
  - GDP **Rs 763 crore**; total real growth about **2.1%** (5.3% in 1960, when the 1959 harvest carried into the year).
  - Consumer prices rise 4-5% in the spring and end the year **-1.5%**.
  - Unemployment **3.5%** (labour engine); poverty **48.4%** on the 12-month measure (48.6% in 1960; 47.8% with the subsidy).
  - Rice stocks 2.6 months; imports about 414,000 tonnes in the year.
- **Money:**
  - **Reserve cover:** 5.2 months (December 1960), 4.4 in January (the January rice purchases take Rs 386 lakh), **4.1 by December**,
    **3.0 by December 1962** (reserves Rs 66 crore, then Rs 54 crore, then Rs 39 crore). With the subsidy kept: 3.7 and 2.2.
  - **The July 1961 budget (median seed):** revenue **Rs 5,195 lakh**, of which Rs 324 lakh is the government agent's own new tax
    steps (sales, excise, plantation and agricultural income tax); spending Rs 7,555 lakh, with the ration at Rs 553 lakh (the second
    half of 1960, still subsidised, inside the twelve months it books); deficit **Rs 2,360 lakh** (Rs 2,699 with the subsidy).
  - **Financed by** Rs 680 lakh of foreign Plan credit (the Soviet credit's Rs 62 lakh within it), Rs 628 lakh of market loans, a little
    ways and means and **Rs 1,847 lakh created by the Reserve Bank**.
  - The grant to the panchayats is about **Rs 97 lakh a year** from April (Act 12 of 1959; build A1).
  - **The July 1962 budget: deficit Rs 2,217 lakh** (median seed), with Rs 1,773 lakh created by the Reserve Bank and no ration line
    (Rs 3,255 lakh with the subsidy, its ration line Rs 1,119 lakh).
  - **The ration price people pay:** Rs 18.32 a maund in 1960, Rs 21.35 in June 1961 and **Rs 25.34 in June 1962**, the cost of rice
    each month. That 1962 rise (19% in a year) is the rice cost still queued for checking against real prices (1962 builds A3).
  - **A fault:** the dearer ration leaves approval, vote intention and the seats exactly as they were with the subsidy; the price people
    pay does not reach opinion (1962 builds C18). Read the opinion figures below as too kind to the Government.
  - The Annual Plan's outlay stays the Second Plan's Rs 19,200 lakh a year at pace 0.8; about 71% is spent.
- **Opinion:** approval **31.7-33.4%** at December (median 32.6); vote intention **KSC 39%, CPK 32%**; unrest low (0.03).
- **Major draws in 1961** (each a halt in a non-autonomous run):

  | Draw | Seeds | When |
  |---|---|---|
  | Britain and the United States ask for a ceiling on cotton cloth exports | **11 of 30** | February-December |
  | The government falls (no-confidence or a lost vote) | 6 of 30 | January, June-December |
  | A party splits (the KSC in one seed) | 4 of 30 | July-November |
  | The Tamil Taluks movement demands regional autonomy | 4 of 30 (8 by 1962) | January-September |
  | A member dies; a by-election inside the World | 17 of 30 | any month |

- **The government agent:** about 4 executive measures a year (the four tax steps above), about 27 Acts a year, most of them routine. A
  state-control education act comes in 2 of 30 preview seeds.

### Links and levers in force at 1 January 1961
- **Live:** the D42 set from 1959 (remittances, Kuttanad, floods and landslides, fisheries, health, the world price and capacity payroll,
  the land links, education, research, infrastructure, production, abkari), and the **taxation engine's budget link from July 1960**.
- **Off, each for a reason:**
  - C1 consumption (`households_v2`): saving oscillates (now 1962 builds M6);
  - K3 finance F1-F9: bank lending about 35% too low (now 1962 builds A6);
  - the land links to class and politics; household income; the ration quantity; trade's border link;
  - the taxation engine's households, prices and politics links (D3 below; prices and politics have no reader yet, 1962 builds C5).
- **Levers the year starts from:**
  - **The Plan:** pace 0.8; market-borrowing share 0.35; foreign-credit share 0.20; the Soviet credit through the credits route.
  - **The ration:** issue price Rs 18.32 a maund (the offset anchor at Rs 20.32); 60% of rice through the ration; the import floor 1.5 months.
  - **Taxes:** general sales tax 4% (from September 1960); excise schedule 1.2; land tax Rs 3 an acre, holdings under 2 acres exempt.
  - **The panchayat grant:** 10% of land revenue from 1961-04 (`localgov.grant.land_revenue_share`).
  - **New from the 1961 builds:** `politics.formation.new_ministry` (on), `politics.formation.honeymoon_approval` 0.55 and
    `honeymoon_blend` 1.0 (C2), and the steer form `cabinet` (a halt names the Prime Minister or a minister).

### B. The halts and the House
**B1. Your role in the House.** (a) **Leader of the House again**; (b) a minister (name the portfolio); (c) the Speaker.
**Recommended: (a).** It carried 1959 and 1960. If the KSC loses office at the election, you act for the new government's leader of the
House; the election halt can change this.

**B2. The halts.**
- **Planned:**
  - the election result (February, automatic): the new House, the ministry, any coalition (C1-C3);
  - the spring session's opening: the new House's first programme, the ration price (1960 J4), the reservation amendment (F);
  - June: the budget, the Annual Plan tranche and the July order paper (D1);
  - the winter session's opening (November), with the land bill (E) and the Senate renewal of March 1962 in view.
- **Unplanned:** halts at each major draw (fall, split, regional demand, quota or credit offer).
- (a) **As listed**, non-autonomous.
- (b) The same, with standing rules: a cloth quota accepted at the requested level; a split taken as drawn.

**Recommended: (a).** The quota comes in 11 of 30 seeds and bears on exports (M); a fall or split in an election year is canon you should set.

### C. The election and the new ministry
The election is already set (1960 C1 a: February 1961, first past the post, the 1951-census map; no pre-poll alliance, 1960 E2).

**C1. Forming the ministry.**
- (a) **The engine's default, shown at the election halt:** the largest party's leader is asked to form; ministers come from the governing
  parties. You confirm, or name the Prime Minister and ministers by the steer `cabinet` form. A KSC re-elected keeps Pattom and his cabinet
  unless you change it.
- (b) Name now: if the KSC governs, Pattom's 1960 cabinet carries on unchanged.

**Recommended: (a).** The result is not known yet: 25 majorities, 3 KSC-League coalitions and 2 CPK-led ones in 30 seeds.

**C2. A new government's starting approval** (build A3; used only when the government changes hands, so a CPK-led or a new coalition).
- (a) **0.55, as built:** a fresh start above the winner's vote share (Claude's figure, unsourced).
- (b) 0.45: a smaller honeymoon.
- (c) No reset: the new government inherits the outgoing ministry's approval (the old behaviour, which swung intention about 20 points).

**Recommended: (a),** as the build set it; the lever can be moved at the election halt with the result in hand.

**C3. A hung House** (no party with 81). 1960 E2 left a post-poll arrangement to the election halt.
- (a) **Decide at the election halt** with the seat count: the KSC-League coalition the engine forms, or another arrangement.
- (b) A standing rule now: the KSC seeks the League first, as the Muslim League backed it in 1960's local councils.

**Recommended: (a).**

### D. Money and the Plan
**D1. The July budget and the third Annual Plan (1961-62).**
- The draft deficit is Rs 2,360 lakh, Rs 1,847 lakh of it created by the Reserve Bank, and cover reaches about 3.0 months by December 1962.
  The 1960 growth probe ran the same path on to a devaluation in late 1963.
- With the ration at cost from January the ration line ends in 1962; the rest of the drain is the Plan's imports and the rice bill.
- (a) **Decide at the June halt.** Claude brings a Plan the reserves can carry: pace, borrowing and credit shares, tilts, budget pins, tax
  measures, the ration price and rice imports, with the 1961-63 reserve path for each choice; the first line of the card is the reserve
  path.
- (b) A standing rule now: Reserve Bank financing capped at about Rs 500 lakh a year (the 1958 rule of thumb), the Plan's pace cut to fit
  (about 0.5).
- (c) The engines as they are.

**Recommended: (a).** By June the run shows the new ministry, the spring revenue and the monsoon's start. If the June card finds no
budget that holds cover above about 3 months through 1962, it offers (b) there.

**D2. The ration price. Decided (user, 2026-11-21):** the 1959 cuts were meant to be temporary; the subsidy ends from **January 1961**
and rationed rice is sold at cost, repriced every month (steer directives `ration-*-1961-01`); the Government's own ration-price steps are
kept off its menu for the year. Your direction for later years: a price control lasts a quarter and then resets, renewed only by a
session of the House; a **Kerala National Food Security Corporation** is to take the ration over, keeping its surpluses and borrowing
to carry the subsidies the Government orders, with grants or a debt takeover from the Government when needed (1962 builds A7; its
founding Act proposed for the winter session).

**D3. The taxation engine's other links** (shadow since July 1960, "for a year" under 1960 D3 a).
- (a) **Keep all three in shadow for 1961:** prices and politics have no reader yet (1962 builds C5); the households link's effect has not
  been tested on its own.
- (b) The households link from July 1961 (the households' direct-tax incidence reaches their incomes).

**Recommended: (a).** The June halt can bring (b) with a look-ahead of its effect if you want it.

### E. Land
The Commission's report has been with the Government, unpublished, since September 1959, held "until after the general election"
(1960 E a), with a land bill in the KSC manifesto. Land salience is about 0.3, third after governance and industry.
- (a) **Publish at the budget session (July) and introduce a Land Reforms Bill in the winter session;** its contents (ceilings, fixity of
  tenure, rents, the jenmi rights in Malabar, the high ranges) settled at the June and winter halts.
- (b) Publish at the spring session; the bill in the budget session.
- (c) Hold the report until 1962.

**Recommended: (a).** It keeps the manifesto's promise in the new House's first year and leaves time to draft. Real Kerala's Agrarian
Relations Act, struck at by the Supreme Court in December 1961 over its reach beyond "estates" (pending fact-check), is the cautionary
model: the bill should be written to the Kingdom's own property clause. If a CPK-led government forms, it would move faster; the election
halt reopens this.

### F. The reserved seats
The Constitution's reserved seats for the former slave castes (14 since the 1955 Act) **lapse on 25 September 1961** unless an amendment
renews them, each renewal for ten years at most (on the model of India's Article 334). An amendment needs two thirds of the Assembly and a
Senate majority (Art. 200), so it needs the CPK's votes.
- (a) **Renew for ten years** by a Constitution (Amendment) Bill introduced at the spring session and passed by the budget session; the
  question of tribal seats goes to the post-census delimitation (no tribal seats before the 1961 review, 1953 decision).
- (b) Renew for ten years and add tribal seats now, ahead of the census figures.
- (c) Let them lapse.

**Recommended: (a).** The renewal is uncontroversial across the KSC and CPK, and the census gives the population the next delimitation
needs. The engine does not yet model the lapse (it changes nothing before the 1966 election), so the Act is paper with its effect noted;
the expiry date as a lever goes to the 1962 builds file.

### G. Abroad
**G1. The first Non-Aligned summit, Belgrade, 1-6 September** (25 states; India and Ceylon attended; pending fact-check).
- (a) **The Kingdom is invited and attends,** as at Bandung in 1955: the Prime Minister speaks for armed neutrality and against blocs.
- (b) Observer status only.
- (c) Stays away.

**Recommended: (a).** The Kingdom meets the summit's own tests (an independent policy, no alliance, no foreign bases), and Bandung is
canon. No engine effect beyond a small approval event, if you want one.

**G2. Goa, 17-19 December.**
- (a) **A statement welcoming the end of colonial rule in Goa while regretting the use of force,** with consular help for Malayalis there.
- (b) Full support for India.
- (c) Silence.

**Recommended: (a).** It fits "friendship with sovereignty" and armed neutrality, and keeps Mahé (France, E10) apart.

**G3. Ceylon's Tamil crisis** (the satyagraha from 20 February, the emergency of 17-18 April).
- (a) **News, with a quiet note on the safety of the Kerala nationals,** and the 1960 offer of talks kept open.
- (b) A public statement on the Tamils.

**Recommended: (a).** The Tamil Taluks movement watches Ceylon (a regional demand in 4 of 30 seeds), and a public statement would feed it.

**G4. A Western ceiling on cotton cloth exports** (11 of 30 seeds). (a) **A halt if drawn**; (b) accept in advance; (c) refuse in advance.
**Recommended: (a).**

### M. Growth (the 1960 question, revisited)
The 1960 recommendation said this proposal would revisit the economic miracle with the growth mechanisms built. They are not built: the
1961 build session deferred them (your choice to defer what is not needed now), and moved two forward to the 1962 builds' must-do list:
revenue that grows with the economy (A5) and credit that reaches firms (A6), both before the 1963 reserve risk. The rest (productivity,
private investment, export manufacturing, saving) are due by about 1965.
- (a) **Keep the outline** (the export turn about 1966-72) and revisit at the 1962 proposal with A5 and A6 built.

**Recommended: (a).** The binding question in 1961 is the reserves (D1), not growth.

### P. Premises and open points carried forward
- **P1. The method:** halts, you as Leader of the House (B1), no builds during the year (anything new goes to `collab/BUILDS-BEFORE-1962.md`).
- **P2. Dates:**
  - the census on 1 March 1961 (the Kingdom's own; real Kerala's 16.9 million is not the Kingdom's area and is a comparator only);
  - the panchayat grant from 1 April;
  - the reserved seats lapse on 25 September unless renewed (F);
  - the Senate's half elected in 1956 retires in **March 1962** (the winter card carries the renewal);
  - municipal polls stay undated (Act 12's committee on tiers reports by 1962).
- **P3. Projects:** Kayamkulam unit 2 under the Soviet credit (drawn Rs 62 lakh a year); 32 development projects open by December, about
  8,200 jobs; power 116.5 MW.
- **P4.** The Devikulam inquiry sits; the Ceylon talks wait for Colombo's answer.
- **P5.** The MMP storyline waits for the next House (the 1966 election); nothing this year.

### Q. Engine faults and gaps found while preparing this (method, not canon)
- **Fixed after the first draft (C17, at your word):** the budget booked 12 x June's ration subsidy, so the 1962 line doubled (A-RT8b);
  the repricing rule is now a set of levers (A-RT9d). Suite 1,796 passed.
- **The rice cost** still rises 19% in a year (Rs 21.3 to 25.3 a maund); queued (1962 builds A3).
- **The reserved seats' lapse** is not modelled: to the 1962 builds file (the expiry as a lever the election engine reads).
- **The generated proposal reports "signed credits drawn in the Plan: 0"** although the Soviet credit draws Rs 62 lakh a year: it reads the
  draw after the budget has consumed it. A reporting fault only; to the 1962 builds file.
- **The generated proposal's death rate and literacy rows are blank** (indicator names): to the 1962 builds file.
- **The economy does not vary between seeds (C3):** read politics from the bands and the economy from one run.
- **Running-machine rule:** one heavy run at a time.

### H. Scheduled 1961 events that need no decision
- January: the Queen in India (from about 20 January); Kennedy inaugurated; Lumumba killed.
- February: India's census (10-28 February); the Tamil satyagraha in Ceylon (from 20 February).
- March: the Kingdom's census (1 March); South Africa announces it will leave the Commonwealth.
- April: India's Third Plan; Gagarin (12th); the Bay of Pigs (17th); Ceylon's emergency.
- May-September: a very wet monsoon (the 1961 record); floods in the run in July to September.
- August: the Berlin Wall (13th). September: Belgrade (G1); Hammarskjöld killed (18th).
- November: Nehru in the United States; India's forward policy. December: Goa (G2).
- By-elections are held inside the World after a death.

### I. After approval
1. The steering file goes to `status: approved`:
   - non-autonomous, with the parliament block (B1) and sessions 1961-spring, 1961-budget and 1961-winter;
   - `stop_at` June (D1);
   - the decisions as dated directives and shocks where they act (the reservation amendment as a pinned bill, F; any lever choices);
   - entries in `state/decisions.md`.
2. The fact-checker checks `research/real/1961.md`.
3. The steering run starts on seed 1961 and halts first at the election result (February), with a halt card.

### Scheduled big events
- Jan: Year kickoff: demography, macro, firms, education annual runs
- Feb: General election due (term expires 1961-02)
- Mar: Census (reference date 1 March)
- Jun–Sep: South-west monsoon (onset about 1 June)
- Jul: The budget and the economic survey

## The year in brief
See "The 1961 batch" below.

## The 1961 batch (approved)
*Written by Claude (Opus 5.5), 2026-11-22. No month pages: the year is recorded in the Chronology below. **Approved by the user in advance,
2026-11-21 ("Ok continue, approve as recommended").***

**Run:** `world-1961-01_1961-12-steer-s1961`, seed 1961.
- The three halts were answered in the session: `collab/1961-halts.md`.
- Archives r1-r3 are each halt's paused run.
- Review: `collab/1961-run-review.md` (R1-R15).

### What changed after the proposal
- **Halt 1, the election and the spring session (February).**
  - The KSC fell two seats short.
  - The [[Pattom Thanu Pillai|Pattom]] ministry continued as a KSC-League coalition (88 of 160).
  - Four ministers were sworn in for the four who lost their seats.
  - The reserved-seats amendment was carried.
- **Halt 2, June (the budget and the Plan).**
  - The budget was taken as drafted, and the Plan's third tranche at pace 0.8.
  - The taxation engine's household link went live from July (your word: "switch the tax engine on now").
  - The Rs 467 lakh ration line is kept and goes to builds (C22).
  - The Land Reforms Commission's report was published at the budget session.
- **Halt 3, the winter session (November).**
  - The agricultural income tax was restored to its full 1957-58 schedule.
  - The Food Security Corporation Act was passed.
  - The Land Reforms Bill was introduced and goes to a select committee.
  - The Soviet-funding exposure was referred to the police, with a statement laid before the House.
- **Review.** All fifteen findings were accepted or queued. The engine's 84-9 count on the amendment is a known fault (C21); pages say "with
  the support of all parties".

### Method this year
- **The fact-check step is removed** from the year skills (your rule).
- **Only breaking faults are fixed mid-year:** none arose. Every other fault went to `collab/BUILDS-BEFORE-1962.md` (C14, C18-C22, D1).
- **The simulate skill gained a "Quick reads for a halt card" list** and the year's mechanics (the look-ahead's limits, pinned bills across
  years, titles without the year).

### The year in brief
- **Politics.**
  - The second general election (February, the 1951-census map of 160 seats, turnout 77.3%) gave the KSC 79 seats and the CPK 63, with 9
    each for the League and the TMK ([[1961 Kerala general election]]).
  - The [[Pattom ministry (1961)|Kingdom's first coalition]] holds 88 seats, 87 of 159 after the death of R. K. Kunjan (KSC, Vamanapuram) in November.
  - [[A. K. Gopalan]]'s July no-confidence motion was lost by three votes (70-73) after seven Government members broke ranks.
  - Approval rose from 29.7% to 32.9%. Vote intention ends at KSC 39.6% and CPK 31.9%.
  - Soviet funding of the CPK was exposed again in November.
- **Law.** **29 Acts.** Among them:
  - the [[Constitution of Kerala (Amendment) Act 1961]] (Act 7: the reserved seats to 1971);
  - the [[Kerala Finance Act 1961]] (Act 12);
  - the [[Kerala National Food Security Corporation Act 1961]] (Act 20);
  - the [[Kerala Agricultural Income Tax (Amendment) Act 1961]] (Act 23).

  The [[Kerala Land Reforms Bill, 1961]] is before a select committee.
- **Food.**
  - The ration has been sold at cost from January, repriced each month.
  - The [[Kerala National Food Security Corporation]] takes it over on 1 April 1962.
- **Money and the Plan.**
  - The ME 1137 budget (5 July): revenue Rs 5,195 lakh, spending Rs 7,554 lakh, a deficit of Rs 2,359 lakh. The deficit includes a
    Rs 467 lakh ration provision carried over from 1960.
  - The Plan's third tranche runs at 0.8.
  - Kayamkulam unit 1 opened (June); the Alupuram smelter enlargement began (October).
- **Economy.**
  - Real growth **1.5%** (5.3% in 1960); income per head Rs 335, **-0.7%** real. Rubber and pepper prices fell, and the rice harvest
    stood still (1.18 Mt).
  - Prices **-1.6%** (December). Poverty **48.4%** (12-month mean). Unemployment 3.7% in December.
  - **The reserves fall again:** from Rs 6,618 lakh to Rs 5,182 lakh, with cover at **4.1 months** in December (5.2 a year earlier). The
    current account is -2.6% of GDP.
- **Disasters and order.**
  - The July floods in central Travancore and Cochin killed about 42, and the September floods in Canara about 14.
  - A clash at Manjeri in December left 7 injured.
  - Six small banks failed.
- **Abroad.**
  - The Kingdom attended the Belgrade Non-Aligned summit (September).
  - It noted the Ceylon satyagraha with concern for Kerala nationals.
  - It welcomed the end of Portuguese rule in Goa while regretting the use of force.
- **Society.** Population **22.89 million**; birth rate 36.4, death rate 15.7; adult literacy 64.7%. The High Range colonies reach 10,719
  families.
- **Sport.** FACT SC (Alwaye) win the 1960-61 league; Malabar beat Cochin 1-0 in the inter-division final.
- **Against India.** Income per head is **1.00** of India's (1.02 in 1960).

### Open points (not decisions)
- The Vamanapuram by-election falls in 1962. The member who died, R. K. Kunjan (KSC), is named from the approved World's House roll (run review R6).
- The Land Reforms Bill must pass by March 1962 to come into force on 1 April. Its shock is carried into the 1962 steer (D1).
- The 1961-62 revenue and deficit may be revised once the 1962 builds turn on the finance and tax engines (C22, A5, A8).
- Vanaja Textiles is still drawn to fail and kept open (C19).

### Decisions for the user (all approved as recommended, in advance)
1. **The year page and the Chronology.** (a) Approve as drafted. **Recommended: (a).** *Done: approved.*
2. **The wiki pages:**
   - the [[1961 Kerala general election]] and the [[Pattom ministry (1961)]];
   - the four Acts above;
   - the [[Kerala Land Reforms Bill, 1961]];
   - the [[Kerala National Food Security Corporation]] and the [[Land Reforms Commission]].

   (a) Approve. **Recommended: (a).** *Done: approved.*
3. **Act papers** for the Acts whose contents were settled at a halt, skill bill-paper.
   - (a) The agricultural income tax (Act 23) and the Corporation (Act 20); the Land Reforms Bill once it passes in 1962.
   - (b) None.
   - **Recommended: (a).** *Done: two Act papers.*
4. **The approved World and the State at 1 January 1962.** (a) Build them at approval, then the 1962 build session on
   `collab/BUILDS-BEFORE-1962.md`. **Recommended: (a).** *Done.*

## Chronology
Markers: (R) real; (◇) real but altered; (◆) alternate, decided by the user; (S) the steering run `world-1961-01_1961-12-steer-s1961`.
No month pages from 1960 (user, 2026-11-21); this list is the year's record.

**January**
- 1 Jan (◆): the ration is sold at cost from the new year, repriced each month. The 1959 cuts were temporary, and the subsidy ends
  (proposal D2, the user's decision).
- 1 Jan (S): the [[High Range Colonisation Scheme]] reaches 62 colonies (9,999 families on five-acre plots). [[Cochin Mahalakshmi Cotton Mills]]
  closes.
- 6 and 13 Jan (S): three ordinances while the House is dissolved: Prisons (Amendment), Buildings (Lease and Rent Control) and
  Legislature (Removal of Disqualifications).
- 15 Jan (S): public servants and teachers get a 4.5% dearness-allowance rise. A small bank fails (depositors lose Rs 3.9 lakh).
- 17 Jan (R): Lumumba is murdered in Katanga. 20 Jan (R): Kennedy takes office. 20 Jan-1 Feb (R): Queen Elizabeth II tours India.

**February**
- February (S): the second general election, on the 1951-census map of 160 seats (turnout 77.3%): [[Kerala State Congress]] 79 seats
  (43.3%), [[Communist Party of Kerala]] 63 (34.6%), [[Kerala Muslim League]] 9, [[Tamizh Makkal Katchi]] 9. The KSC falls two short of
  a majority ([[1961 Kerala general election]]).
- 1 Feb (◆): [[Pattom Thanu Pillai|Pattom A. Thanu Pillai]] forms a **KSC-League coalition** (88 of 160), the Kingdom's first. Four
  ministers have lost their seats. [[S. Sankaran]] (Revenue and Land), [[G. A. Saraswathi Amma]] (Education, the first woman minister),
  [[A. Kumaran]] (Health) and [[C. K. Ibrahim Saheb]] (League, Public Works) are sworn in.
- 8 Feb (S): [[Chithira Thirunal|the Maharaja]] opens the spring session of the [[Popular Assembly of Kerala|Assembly]].
- 10-28 Feb (R): India's census. 20 Feb (R): the Federal Party's satyagraha begins in Ceylon; the Kingdom's note is on the safety of
  Kerala nationals (◆ G3).
- 20 Feb (S): the Appropriation Act is carried 84-67.

**March**
- 1 Mar (◆): the Kingdom's census (reference date; the engines count about 22.5 million).
- 1 Mar (◆): the [[Constitution of Kerala (Amendment) Act 1961]] renews the reserved seats of the former slave castes for ten years, to
  25 September 1971. It is carried with the support of all parties (Senate 28-0; assent 13 March, Act 7).
- 23 Mar (S): the [[Kerala Essential Commodities (Control) Act 1961]] (Act 11) closes the spring session's eleven Acts.
- 15 Mar (R): South Africa announces it will leave the Commonwealth.

**April**
- 1 Apr (◆): the village panchayats receive their first grant, a tenth of land revenue, under the [[Kerala Village Panchayats (Amendment) Act 1959]] (Act 12).
- April (S): the sales tax and the abkari duties are raised one step. A small bank fails (Rs 45.8 lakh of liabilities; depositors lose
  Rs 13.8 lakh).
- April (S): [[FACT SC]] (Alwaye) win the 1960-61 [[Kerala Football League]].
- 12 Apr (R): Gagarin orbits the Earth. 17 Apr (R): the Bay of Pigs. 17-18 Apr (R): a state of emergency in Ceylon.

**May**
- May (S): the agricultural income tax and the plantation acreage tax are raised one step.
- May (S): Malabar beat Cochin 1-0 in the inter-division football final at Thrissur.
- 31 May (R): South Africa becomes a republic outside the Commonwealth.

**June**
- 1 Jun (S): the first unit of the [[Kayamkulam Thermal Power Station]] (30 MW, coal) opens. A strike stops the titanium pigment expansion
  for the month.

**July**
- 5 Jul (S): [[T. M. Varghese]] presents the budget for ME 1137: revenue Rs 5,195 lakh, spending Rs 7,554 lakh, a deficit of Rs 2,359
  lakh. It includes Rs 467 lakh for the ration, carried over from the subsidised months of 1960. The third tranche of the
  [[Second Five-Year Plan (Kerala)|Second Plan]] keeps a pace of 0.8 (◆, halt 2).
- 5 Jul (◆): the [[Land Reforms Commission]]'s report is published at the budget session.
- 10-11 Jul (S): [[A. K. Gopalan]]'s motion of no confidence is lost by three votes, 70-73, after seven Government members break ranks.
- 15 Jul (S): floods in ten taluks of Cochin and central Travancore (Mukundapuram, Paravur, Vaikom, Kottayam): about 42 dead,
  3,054 ha of paddy lost. Smaller floods follow in August (about 9 dead).
- 18 Jul (S): an adjournment motion on the eviction of Malabar tenants is lost 65-81.
- 24 Jul and 2 Aug (S): [[Tamizh Makkal Katchi]] members crowd the well of the House over corruption in the civil supplies department.

**August**
- 2 Aug (S): the [[Kerala Finance Act 1961]] is carried 82-69 (assent 9 August, Act 12).
- 13 Aug (R): the Berlin Wall goes up.

**September**
- 1-6 Sep (◆): the Kingdom attends the first Non-Aligned summit at Belgrade; the Prime Minister speaks for armed neutrality and against
  blocs (G1).
- 15 Sep (S): floods in 19 taluks of Canara (Kundapura, Udupi, Karkal, Mangalore): about 14 dead.

**October**
- 1 Oct (S): work begins on enlarging the [[Alupuram aluminium smelter]] (the state's share, +10,000 t a year). The High Range colonies
  reach 10,719 families.

**November**
- 2 Nov (S): the winter session opens. The member for Vamanapuram, R. K. Kunjan (KSC), has died; the by-election falls in 1962. The Government holds 87
  of 159.
- 2 Nov (◆): [[S. Sankaran]] introduces the **[[Kerala Land Reforms Bill, 1961]]** (leave 115-9):
  - a ceiling of 15 acres of double-crop paddy for a family of five (one more a member, 25 at most), with plantations and trusts exempt;
  - fair rent in Travancore and Cochin;
  - tenants' right to buy at 12 times the fair rent;
  - transfers after 2 November disregarded for the ceiling.

  It goes to a select committee, to pass by March 1962.
- 3 Nov (◆): the [[Kerala National Food Security Corporation Act 1961]] passes on a voice vote (Senate 37-0; assent 18 November,
  Act 20; [[The Kerala National Food Security Corporation Act, 1961 (text)|text]]). It establishes the Corporation from 1 April 1962, which will take over the ration.
- 6 Nov (◆): the [[Kerala Agricultural Income Tax (Amendment) Act 1961]] restores the full 1957-58 schedule from 1 April 1962
  (companies 25-35%). It is carried 83-9 after the CPK walks out, calling it too little, too late (assent 27 November, Act 23; [[The Kerala Agricultural Income Tax (Amendment) Act, 1961 (text)|text]]).
- November (S): **Soviet funding of the CPK is exposed again** (about Rs 8.3 lakh a year). The Government refers it to the
  police under the [[Kerala Foreign Contributions (Regulation) Act 1957]] and lays a statement before the House (◆).
- 5-14 Nov (R): Nehru visits the United States.

**December**
- 3 Dec (S): a Hindu-Muslim clash at Manjeri after a procession past a mosque: 7 injured, 77 arrested.
- 5 Dec (R): in real Kerala the Supreme Court strikes down the Agrarian Relations Act in part (Kunhikoman). The Kingdom's constitution
  protects its land laws, so the case has no equivalent here.
- 13 Dec (S): the Police (Amendment) Act is the year's 29th Act.
- 17-19 Dec (R): India takes Goa. The Kingdom welcomes the end of colonial rule while regretting the use of force, and gives consular
  help to Malayalis there (◆ G2).
- The year (S): six small banks fail. Consumer prices are 1.6% lower in December than a year before. Reserve cover is 4.1 months.

## Annual engines
Source: the steering run `world-1961-01_1961-12-steer-s1961` (seed 1961) against the approved 1960 run, from `tools/year_annual.py 1961`.
- **Poverty and unemployment:** pages use the household cells' 12-month poverty mean (48.4%) and the labour engine's unemployment (3.4%
  for the year, 3.7% in December). Econ's 48.8% and 7.1% are the other owners (C2).
- **The budget:** the figures below are the calendar-year accounts. The July 1961 budget (ME 1137) had:
  - revenue Rs 5,195 lakh, Rs 324 lakh of it from the year's four tax steps;
  - spending Rs 7,554 lakh;
  - a deficit of Rs 2,359 lakh, of which Rs 467 lakh was a ration provision carried over from the subsidised months of 1960 (review R3).

Source: `world-1961-01_1961-12-steer-s1961` against `world-1960-01_1960-12-steer-s1960`

| Engine | 1960 | 1961 | Note |
|---|---:|---:|---|
| Population, December (M) | 22.42 | **22.89** | mean for the year 22.67 M |
| Birth rate / death rate, per 1,000 | 37.3 / 15.9 | **36.4 / 15.7** | births 761,591, deaths 329,561 |
| Adult literacy | 64.1% | **64.7%** | Canara 55.6%, Cochin 66.3%, Malabar 61.9%, Travancore 67.9% |
| Urban share | 15.1% | **15.3%** | |
| GDP, current prices (Rs crore) | 745.0 | **758.8** | econ price level 1.206 to 1.233 |
| Real growth (total, chained) | 5.26% | **1.45%** | |
| Real income per head | — | **-0.7%** | population growth 2.14% |
| Income per head, current prices (Rs) | 336 | **335** | GDP over mean population |
| Poverty headcount | 44.7% | **48.8%** | |
| Workers (thousand) | 7,230 | **7,371** | |
| Tax / GDP | 5.99% | **6.28%** | |
| Overall budget balance / GDP | -2.38% | **-3.88%** | debt 14.6% of GDP |
| Exports / imports, % of GDP | 17.8 / 18.7 | **17.5 / 17.3** | current account 1.30% |
| Plantations, % of GDP | 19.1 | **18.8** | |
| Rice harvest (t) | 1,193,963 | **1,182,878** | virippu 467,040, mundakan 541,576, puncha 174,261 |
| Rubber / tea / coffee output (t, December) | 2,126 / 2,231 / 390 | **2,253 / 2,264 / 417** | |
| Teachers / hospital beds / road miles | 28,897 / 7,209 / 8,880 | **30,049 / 7,277 / 8,880** | pipeline: teachers 1,313, beds 965, dispensaries 12, roads 5,480 |
| Development projects open / jobs | 31 / 7,927 | **32 / 8,184** | |

Sport (state at December): inter-division final Malabar 1–0 Cochin at Thrissur; league 1961–62 led by FACT SC (Alwaye).

National accounts (Rs lakh; 1961: accounts.year; 1960: accounts.year)

| Account | 1960 | 1961 | Note |
|---|---:|---:|---|
| Exports | 13,246 | **13,282** | 17.5% of GDP |
| Imports | 15,715 | **16,625** | 21.9% of GDP |
| Trade balance | -2,468 | **-3,343** |  |
| Remittances | 1,314 | **1,424** |  |
| Current account | -1,222 | **-2,004** | owner: accounts; econ's planned figure 1.30% of GDP; realised -2.6% of GDP |
| Capital account | 634 | **568** |  |
| Change in reserves | -588 | **-1,436** | from the second month the accounts cover |
| Government revenue | 9,805 | **11,529** | 15.2% of GDP |
| Government spending | 12,406 | **14,504** | 19.1% of GDP |
| Government net lending | -2,600 | **-2,974** | owner: accounts; econ's planned overall balance -3.88% of GDP; realised -3.9% of GDP |
| Household balance (receipts less payments posted) | 1,257 | **1,366** | consumption is not posted (D15 phase 1) |
| RBK reserves, December | 6,618 | **5,182** | owner: ledger; econ's own (synced each January from 1958): 5,414 |
| Public debt, domestic | 8,138 | **10,440** |  |
| Public debt, external | 1,050 | **1,619** | total 15.9% of GDP; econ: 14.6% of GDP |
| Bank deposits / loans | 10,832 | **11,358** | loans 3,530 |
| Poverty, cells (12-month mean, %) | 48.6 | **48.4** | December 40.9; series break from 1955 (the year page uses the mean); econ: 48.8 |
| Gini, cells (December) | 0.349 | **0.347** | econ: 0.302 |
| Unemployment, labour engine (year mean, %) | 4.2 | **3.4** | econ: 7.1 |

*Why growth slowed (review R4).* Real growth fell from 5.3% to 1.5%, and real income per head slipped 0.7%.
- **Prices:** rubber export prices fell about 21% and pepper about 30% against the Stabilisation Fund's base (`export_price_rel_rubber`
  1.03 to 0.81, `export_price_rel_pepper` 1.41 to 0.99). In the real record too, rubber came down from its 1960 high.
- **Volumes:** the rice harvest stood still (1.18 Mt against 1.19 Mt); plantation output rose 1-6%.
- **The external account:** imports rose 6% while export earnings were flat. The current account went from -1.6% to -2.6% of GDP, and the
  reserves fell from Rs 6,618 lakh to Rs 5,182 lakh (cover 4.1 months in December).
- **Model note:** revenue and credit that do not grow with the economy are known gaps (1962 builds A5, A6). The slowdown itself follows
  from prices and the harvest.

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head, 1961 (current Rs) | 335 (GDP over mean population) | 336.6 (1961-62, NNP at factor cost per head) | not found for 1961 | S; Economic Survey 1999-2000, App. Table 1.1 (old series, base 1980-81) |
| Kerala / India, income per head (current prices) | 1950 **1.23**, 1951 **1.23**, 1952 **1.18**, 1953 **1.06**, 1954 **1.17**, 1955 **1.18**, 1956 **1.01**, 1957 **1.06**, 1958 **0.99**, 1959 **1.03**, 1960 **1.02**, 1961 **1.00** | 238.8, 247.5, 238.8, 255.8, 233.8, 233.1, 273.6, 273.3, 298.1, 306.0, 328.2, 336.6 (1950-51 to 1961-62) | — | S; same table; Kerala calendar years against India's April-March years |
| Real income per head, 1961 | **-0.7%** | **+0.4%** (1961-62; constant prices 1,350.3 to 1,355.1) | about **+1.6%** (real GNP +4.2% at 1959 prices, less population growth of about 2.6%; *unchecked*) | S; same table; Central Bank of Ceylon, Annual Report 1961 (search snippet) |
| Literacy | 64.7% (adults) | 28.3% (1961 census, 5+) | 71.9% (1963 census; *unchecked*) | S; definitions differ. Real Kerala 1961: 55.08% (5+) |
| Death rate, per 1,000 | 15.7 | 22.8 for the decade 1951-60 (*unchecked*) | not found for 1961 | S; Economic Survey 1996-97, Table 10.2 |
| Infant mortality | not modelled yet | 146 for the decade 1951-60 (*unchecked*) | not found for 1961 | as above |

*Why the ratio slips from 1.02 to 1.00.*
- **Prices:** Kerala's income per head at current prices is flat (Rs 336 to 335) as export prices fall. India's rises 2.6% (Rs 328.2 to
  336.6).
- **Volumes:** India's real income per head rises 0.4% in 1961-62, the Third Plan's weak first year. Kerala's falls 0.7%: its harvest is
  flat and its population grows 2.1%.
- **Position:** Kerala is level with India at current prices and well behind Ceylon. Ceylon's terms of trade also fell (94 from 102), but
  its real product grew faster.

## Schedule
**Every month:** The world this month: world, India, neighbours, with Kerala's reactions; Government approval and polls; Money: the peg, reserves, interest rates, banks; Prices: CPI, rice and tapioca; Monthly rainfall against normal; floods and landslides; Births and deaths of notable people.

**Hazards drawn every month:** government; disaster; epidemic; founding; order; party; strike; bank; crown.

**January**
- [L] Storyline: the change to German-style MMP
- [L] Storyline: the Kerala Raksha Samithi (1955), an ultranationalist, nativist Malayali ethnic movement across caste and religion, separate from the Loyalists and the Hindu nationalist line; its influence grows later (user 2026-11-12)
- [L] Storyline: the Loyalists as the seed of a later Hindu nationalist party, reformed under the influence of India's movement (RSS, Jana Sangh) (user 2026-11-12, revised the same day); watch the RSS question and communal tension
- [L] Storyline: relations with India: friendship with sovereignty, a minor military (user 2026-10-20)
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
- [D] General election due | term expires 1961-02
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [M] Legislature business: bills, motions, acts passed

**March**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
- [L] Storyline: Mahé and France (E10)
- [Q] Trade: exports by commodity at real world prices; the port
- [Q] Quarterly output estimate (from the annual macro path)
- [A] Puncha (summer) rice harvest
- [D] Census (reference date 1 March)
- [L] Storyline: partition and Hindu-Muslim relations in Kerala (user 2026-10-20)
- [A] School-leaving examination (results in May)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)
- [M] Legislature business: bills, motions, acts passed

**April**
- [A] Puncha (summer) rice harvest
- [A] Thrissur Pooram (Medam)
- [A] Vishu (about 14 April)
- [A] Domestic football: league and cup

**May**
- [A] Lean season before the monsoon: food stocks and rationing
- [A] School-leaving examination (results in May)
- [A] Thrissur Pooram (Medam)
- [A] Inter-division football championship (a Santosh-Trophy analogue)

**June**
- [L] Storyline: the Cold War and the Communist Party of Kerala (user 2026-10-20)
- [L] Storyline: tenancy and land reform in Malabar (jenmi riots 1946)
- [L] Storyline: the Tamil taluks of the south and the high ranges
- [L] Storyline: language and the border: Canara, the Tamil taluks and India's linguistic states (E23; user 2026-10-20: a flashpoint with India)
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
- [A] The budget and the economic survey
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed

**August**
- [A] Independence Day, 15 August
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
- [S] Non-Aligned summit | 1st Non-Aligned Summit, Belgrade: 1 Sep – 6 Sep 1961 | needs decision: nam (undecided)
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
- [A] Domestic football: league and cup
- [A] Nobel prizes announced (world; any Kerala nominee or laureate)
- [A] North-east monsoon

**November**
- [A] Honours list on the sovereign's birthday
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

