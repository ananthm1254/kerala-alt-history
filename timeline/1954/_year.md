---
period: 1954
status: approved          # skeleton -> proposed (year proposal for the user) -> approved
summary: "The First Plan's first full year: the Thottappally Spillway and Sengulam open, export-crop land sales begin; the deficit falls to Rs 108 lakh in the rice glut; the TTNC's Liberation Day passes without force; Mahé passes to India as a Union enclave."
sim_runs: [world-1954-01_1954-12-steer-s1954, games-1954-s1954]
months: [1954/01, 1954/02, 1954/03, 1954/04, 1954/05, 1954/06, 1954/07, 1954/08, 1954/09, 1954/10, 1954/11, 1954/12]
---

# 1954

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1954, part 1 (for the user)
*Written 2026-11-03 by Claude. **Approved as recommended by the user on 2026-11-03** ("approve as recommended"): B1–B5, C1–C2, D1–D4 (with D3x), E1–E6 and F1–F5 take the recommended option (D1 (b), all others (a)); D13 merged under B4. Settings go to `sim/steer/1954.yaml`; builds to
`collab/tasks/`. Real-world facts are from `research/real/1954.md` (agy T-0086, merged 2026-11-03), **fact-checked 2026-11-03 (T-0088)**:
the football result in F1 was corrected; the Thottappally date (5 December 1954), Mahé's dates and the colonisation scheme's
figures were confirmed.*

**The shape of the year.** 1954 is the first full year of the First Plan, and the year the language question turns
violent next door.
- **At home.**
  - The rice glut lowers the cost of the ration, and prices fall about 2%.
  - Sengulam is finished, taking supply to 86.5 MW.
  - The Plan's first schemes and the export-crops programme start (B).
  - There is no election until February 1956, and the ensembles show the Congress losing ground towards it.
- **On the border.**
  - In our history the Travancore Tamil Nadu Congress (TTNC) held a "Liberation Day" on 11 August, and the police fired
    at Marthandam and Puthukkada.
  - India's States Reorganisation Commission (SRC) toured the south.
  - Pattom's government began colonising the high ranges.

  All three have their causes here too (D). Your hidden direction on settlement (D3, D4) starts this year.
- **Outside.**
  - Panchsheel and Geneva;
  - US arms for Pakistan and SEATO;
  - the Colombo Powers;
  - France leaves India, and Mahé is caught in it (E1);
  - the tea and coffee boom, while rubber and coconut stay weak.

**Where the evidence comes from.**
- **Two 30-seed ensembles** from the approved end-1953 World (`world-1953-01_1953-12-steer-s1953/world_approved`, with the
  Sengulam canon fix), under the draft steer `sim/steer/1954.yaml` (the status quo: no menus, pins or shocks).
  - `sim/runs/kickoff-1954-s1954` gives the indicator bands for 1954.
  - `sim/runs/_p1954_preview` runs to the February 1956 election.
- **Both ensembles ran on the old household engine.** The D13 household cells are being built now, in their own session.
  Poverty, Gini and the grievance figures will move once the cells run native (B4).
- **Real world:** `research/real/1954.md`, with Claude's correlation table.

---

### A. What the ensembles show (not canon)
These are medians across 30 seeds. As in 1953 the runs are nearly deterministic: weather, harvests and output barely vary
between seeds, and only the political draws do.

**Politics.**
- **Approval is flat:** 33.2% in December 1954 (32.5–33.4). Vote intention is Congress 31%, CPK 23%.
- **The MMP trigger is above its threshold all year.** The risk measure is 0.40 in January 1954, 0.46 in 1955 and 0.50 in
  1956, against 0.35. The approved course (the bill after the 1956 election) stands, so nothing new is asked.
- **The 1956 election (FPTP, not canon) is less safe than last year's preview showed.**
  - The Congress governs in all 30 seeds, but alone in only 15. It governs with the community lists in 12, and in 3
    other combinations.
  - Mean seats: Congress 74 (18–121), CPK 41 (19–57), community lists 30 (5–71), TTNC 10 (7–11), League 5.
  - In the weakest seeds (18 and 29 Congress seats) the community lists take 69–71 seats on 28–30% of the vote.
  - The canon seed gives the Congress 91 seats and a majority.
- **The government's agenda is quiet in 1954.** No new executive choices. About 27 Acts pass (20–33), mostly finance and
  routine ones, including the Delimitation and Representation of the People Act 1954 (approved in 1953).
  *Note (2026-11-04): carried to 1955 and passed as the [[Delimitation and Representation of the People Act 1955]] (Act 8 of 1955, assent 13 July 1955; `timeline/1955/07.md`).*
- **Forks before 1956:**
  - concessional grain on the PL 480 model (63% of seeds);
  - universal ration cards (27%);
  - state control in an Education Act (20%).

**Money and food.**
- **The rice glut does the work.** The ration's economic cost falls from Rs 21.52 a maund (1954) to Rs 19.01 (1955), and
  the issue price stays at Rs 21.32.
  - The subsidy is Rs 39 lakh in 1954.
  - From 1955 the ration earns about Rs 449 lakh a year into the food price-equalisation account (approved C2, 1953).
- **The budget.** The deficit is Rs 209 lakh in 1954, all financed by market loans. In 1955 there is a surplus of about Rs
  145 lakh, thanks to the equalisation margin.
- **Reserves and prices.**
  - Market loans outstanding are Rs 1,020 lakh at the end of 1954.
  - Reserve cover is 7.6 months.
  - The consumer index falls about 2%.
- **Power.** Sengulam's units come in during 1954, taking supply to **86.5 MW**, the Plan's 1957–58 target, three years
  early.
- **Growth.** National income is Rs 521 crore at current prices (December 1954), and real growth is **1.6%**: still the
  A-EC-G2 trend, against the Plan's 3.2% (B5).
- **Plan fulfilment** is 0.37 in 1954 and 0.61 in 1955.

---

### B. The First Plan in the engines, and the economy
The Plan document is approved (2026-11-03, with your P7). It is text only, so the engines build none of its new schemes
yet. Its P3 queue comes here.

| # | Question | Options | Recommended |
|---|---|---|---|
| B1 | **The Plan's works schemes into the pipeline** (W-2, I-1, W-5, S-6, S-3) | (a) **build an irrigation and flood-control project kind** in the development kit, which raises rice yields on irrigated acres and cuts flood losses in Kuttanad. Then add: (i) the six Travancore-Cochin irrigation projects as one batch (provision Rs 578 lakh, R, the *Review* 1957); (ii) Malampuzha; (iii) the **Thottappally Spillway** for Kuttanad, which in our history was commissioned 5 December 1954 (pending the fact-check); (iv) the Neriamangalam investigation, with construction later; (v) the transmission line; (vi) a second batch of rural health centres; (vii) an engineering college. The West Coast Canal waits for a transport build. Costs come from research; where none is found, a logged unit cost. (b) Only the projects of existing kinds (health centres, college, Neriamangalam), with irrigation deferred to 1955. (c) Keep the plan text only | **(a)**. Without irrigation, the Plan's rice target (1.25 Mt) has nothing to reach it with, and the 1956 review would find a plan the engines never ran |
| B2 | **The export-crops programme (W-1E, your P7)** | (a) **build it**: (i) state land sales in the high and mid ranges, about 20,000 acres a year from 1954-08, as a planting push into the plantations engine (rubber, tea, coffee; cardamom and pepper are recorded as acres only, not modelled); (ii) a **Plantation Finance Corporation** with a foreign credit line; (iii) Kerala's own **commodity boards** (rubber, tea and coffee, spices, coir, cashew) with the earmarked cess. In our history India's Rubber Board sat at Kottayam and its Tea and Coir Boards were set up in 1954; (iv) an **Export Promotion Board**. (b) Land sales and the planting push only, with the institutions later. (c) Text only | **(a)**. The board and corporation are small institutions, but they give the engines the levers the Plan promises |
| B3 | **Borrowing abroad** (the Plan's Rs 1,000 lakh) | (a) **menus with the lenders** (E6), with the debt-service ceiling (5% of export earnings) written into the fiscal rules as a check that halts the run for you; (b) borrowing as a budget assumption only | **(a)**. Ceylon's first World Bank loan (Aberdeen-Laksapana hydro, July 1954) is the precedent |
| B4 | **The D13 household cells** (approved design; you asked to bring it into 1954) | (a) **native from 1954-01**: households owns the class shares (D-HH-4), and deprivation replaces `bust_distress` (D-HH-5). This happens after the shadow check over 1952–53 shows politics within the approved band. (b) Shadow through 1954, native in 1955 | **(a)**, as you asked. The build is running now. If the shadow check fails, I bring it back to you before the run |
| B5 | **The growth trend (A-EC-G2)** | (a) **research the real Travancore-Cochin and Kerala state income for 1950–60**, and refit the econ engine's trend (total factor productivity) to it through a logged assumption, if the engine is outside the real band. (b) Leave it: the Plan's 3.2% is the Board's hope, and the review in 1956 will find it missed. (c) Pin growth to the Plan target (not allowed: it would fudge an output) | **(a)**. A research task before the run. The 1954 figures are not final until it is settled |

---

### C. Food and money

| # | Question | Options | Recommended |
|---|---|---|---|
| C1 | **India decontrols rice** (10 July 1954; pending the fact-check) while Kerala's ration earns a margin from 1955 | (a) **left to the government agent**: it sets the issue price by salience, cost and votes. India's decontrol and falling Indian prices reach Kerala as news (prices salience). The margin goes to the equalisation account. (b) Pin a cut in the issue price to cost in the ME 1130 budget (July 1954). (c) Follow India: end statutory rationing and keep only fair-price shops | **(a)**. In the ensemble the agent cuts by Re 1 in 1956. A ration that earns money in a glut is a quiet tax, and the CPK will say so. That makes it a real political choice, not a canon fix |
| C2 | **US surplus grain (PL 480)** | (a) **left to the agent** (a fork in 63% of seeds before 1956); (b) forbid it under armed neutrality; (c) a menu with the US in 1954 | **(a)**. Kerala is short of rice, not wheat, and in a glut it needs no aid. PL 480's date and terms are to be researched before it can be drawn |

---

### D. Language, the border and the high ranges
In our history, three things happened in 1954 (fact-checked 2026-11-03, T-0088; the death toll is disputed: 4, 7, 9 or 11 by source):
- The TTNC demanded that the five southern taluks and the high ranges (Devikulam, Peermade) go to Madras. It held a
  "Liberation Day" on 11 August, and the police fired at Thoduvetty (Marthandam) and Puthukkada, killing 9 by one
  account, 4 or 7 by others. More than a thousand were arrested.
- The SRC took memoranda (the TTNC claimed nine taluks), and in 1955 rejected the high ranges' transfer. Among its
  reasons were the High Range Colonisation Scheme and the migrant character of the Tamil estate labour.
- Pattom's ministry began that scheme in 1954: 50,000 acres in Devikulam and Peermade, 40,000 of them for 8,000 landless
  families in five-acre plots, with Rs 2,000 a family. The first colony, Kallar Pattom, opened on 20 January 1955.

| # | Question | Options | Recommended |
|---|---|---|---|
| D1 | **A Liberation Day** | (a) **leave it to the movement engine**: the TTNC calls mass action when its support and organisation allow, with the SRC and Madras news feeding it, and the police response is drawn (dispersal, lathi charge, firing with deaths), shaped by police restraint (P3); (b) **schedule the call for August 1954, as in our history**, with the response still drawn; (c) forbid it | **(b)**. Its causes are all present here: the TTNC is real and organised, the SRC is touring, and the high-range settlement begins. The outcome stays a draw, not a pin |
| D2 | **The SRC and the TTNC's memoranda** (India's commission has no power over Kerala) | (a) **the TTNC submits memoranda in Madras (May–June). Kerala protests under the Treaty of Friendship and repeats its 1953 statement; it does not appear before the SRC**; (b) ignore it; (c) let Kerala appear to rebut the claims | **(a)**. It is consistent with D1 of 1953, and it gives the engines the news shock |

**D3 and D4 are hidden** (your direction of 2026-11-03). They are never stated on a page unless the engines draw an
exposure. The pages may show their visible effects: the colonies, the TTNC's complaints, and minority grievances.

| # | Question | Options | Recommended |
|---|---|---|---|
| D3 | **The high-range settlement** (hidden). The public face is the **High Range Colonisation Scheme**: about 50,000 acres from August 1954, within the Plan's W-1E high-range sales, for landless families, with the real scheme's terms. The hidden part is the allotment and the siting, which favour Malayali settlers from the midlands, and colonies placed among the Tamil estate areas. From the base of Devikulam 19% Malayalam and Peermade 53% (1951 census, A-RG13) | (a) **Like our history, carried on**: about 8,000 families (about 40,000 people) by 1958. Peermade is clearly Malayalam-majority by 1961 and Devikulam about a third. Later waves in the 1960s, through the Plan's sales and roads, take the high ranges as a whole to a large Malayalam majority by 1971, with Devikulam's estate core the last. (b) **Faster**: twice the scale, with estate-labour pressure (labour contracts not renewed, a resettlement grant to return to Madras). Devikulam is Malayalam-majority by 1961, with more forest cleared and a higher risk of exposure. (c) **Light**: the colonies only, with no bias in allotment | **(a)**. It is your "same as real life" and keeps the 1956 SRC-style arguments plausible |
| D3x | **Exposure** of D3 | (a) **a yearly hazard**, base about 5%, rising with the TTNC's organisation, the CPK's interest and the size of the scheme. On exposure come a news shock, TTNC escalation, a protest from Madras and India, an inquiry demand in the Assembly, and a decision for you. (b) never exposed | **(a)**. A secret this size leaks sometimes. The draw decides when |
| D4 | **Bias in practice** (hidden; your direction): minorities are equal in law but not in practice | (a) **a standing gap, moderate**: Tamil, Kannada and Tulu speakers (and the adivasis, through the same term) get public posts below parity (about 0.85 of their share), slower land pattas and police complaints, and a floor on their language grievance. This feeds the movements and the vote. (b) strong (0.70); (c) mild (0.95) | **(a)**. It produces the grievance without pinning any event. Its size is a logged assumption (A-RG14, weak) to refine when research on 1950s minority representation is in |

---

### E. Foreign relations: the 1954 menus

| # | Question | Options | Recommended |
|---|---|---|---|
| E1 | **Mahé**. In our history: the liberation movement (April–May); the handover to a people's council under I. K. Kumaran (16 July); the Kizhur vote of 170 to 8 (18 October); de facto transfer to India (1 November); the treaty of cession in 1956. **Here France tied Mahé to its talks with India (October 1952, canon), so its October 1954 settlement with India covers Mahé.** | (a) **a menu in October 1954**: India takes Mahé on 1 November with the rest; then, under the Treaty of Friendship, India agrees to cede it to Kerala after a local vote 0.35 · India keeps it as a Union enclave pending talks 0.50 · joint administration 0.15. Mahé's own movement is pro-Kerala, as its people are Malayalis, so its local vote, if held, leans to Kerala. (b) France hands Mahé to Kerala directly in a parallel agreement. (c) Mahé becomes an Indian enclave inside Kerala, with no menu | **(a)**. It follows from canon (tied to India), and the "Union enclave" branch is the flashpoint with India your direction 4 asks for |
| E2 | **The Colombo Powers conference** (28 April – 2 May; five prime ministers) | (a) **Kerala is not invited**; it welcomes the conference and its Indochina line; (b) Kerala asks to attend | **(a)** |
| E3 | **Panchsheel, US arms for Pakistan, SEATO** | (a) **a statement welcoming Panchsheel and Geneva and regretting arms in the region; no part in SEATO** (armed neutrality); (b) silence | **(a)** |
| E4 | **Kerala's nationals in Ceylon**, after the Nehru–Kotelawala pact (18 January) | (a) **a menu**: Ceylon agrees to talks on the registration of Kerala nationals 0.30 · it defers 0.70 (April); (b) no menu | **(a)**. Malayalis in Ceylon are many in our history, and the pact covers only India's people |
| E5 | **Rice in the glut** | (a) **menus**: Burma's contract at about £50 a ton (the price Ceylon paid in 1954) renewed 0.70 · reduced 0.30 (March); Siam renewed 0.75 · spot only 0.25 (June) | **(a)** |
| E6 | **The Plan's foreign loans** (B3) | (a) **menus**: the World Bank on Neriamangalam and the transmission line: approved 0.25 · study first 0.55 · declined 0.20 (November); a sterling loan in London: raised 0.50 · smaller 0.35 · not raised 0.15 (September); Canada's Colombo Plan aid for the transmission line at the Ottawa meeting (4–8 October): granted 0.40 · deferred 0.60; the plantation credit line (from London banks or the Commonwealth Development Finance Company): arranged 0.45 · partly 0.35 · not 0.20 (December) | **(a)**. The weights are mine (weak, A-NG). The foreign engine scales them |

---

### F. Sport, culture and honours

| # | Question | Options | Recommended |
|---|---|---|---|
| F1 | **The 2nd Asian Games, Manila** (1–9 May) | (a) **a Kerala team** (football, athletics, swimming), with results drawn by the sport engine. India went out in the football group stage, beating Japan 3–2 and losing 0–4 to Indonesia (R; corrected at the fact-check 2026-11-03, which found the draft's "4th, beaten by Burma" was Indonesia's result); (b) no team | **(a)** |
| F2 | **The Commonwealth Games, Vancouver** (30 July – 7 August), after the CGF admitted Kerala in 1953 | (a) **a small team** (athletics, boxing, weightlifting), with results drawn; (b) none until 1958 | **(a)** |
| F3 | **FIDE and the Chess Olympiad, Amsterdam** (4–25 September). India did not take part (R) | (a) **join FIDE in 1954; the first Olympiad team in 1956**; (b) join and send a team to Amsterdam; (c) not yet | **(a)** |
| F4 | **Honours and academies.** India created the Bharat Ratna and Padma awards (2 January) and the Sahitya Akademi (12 March). The real Kerala Sahitya Akademi dates from 1956 | (a) **a Kerala Sahitya Akademi in 1954**, prompted by India's; the Maharaja's honours stay as they are; (b) the Akademi on its real date (1956); (c) also a new state order of merit | **(a)** |
| F5 | ***Neelakuyil*** (P. Bhaskaran and Ramu Kariat, written by Uroob; released 22 October), which won a national award in our history | (a) **a Kerala production (premise F1, 1953), not eligible for India's awards**. It is shown in India and praised there; Kerala has no film award yet; (b) a Kerala film prize begins with it | **(a)** |

---

### G. Engine faults found while preparing this (method, not canon)
- **There is no irrigation in the development kit.** Its project kinds are hydro, fertiliser, minerals, chemicals,
  shipyard, colleges, health centres and schools. The Plan's W-2 has nothing to run on. B1 is the build.
- **Cardamom and pepper are not modelled** in the plantations engine; it has rubber, tea and coffee only. W-1E records their
  acres, but their output stays in the econ engine's other-crops sector (weak).
- **The growth trend** (A-EC-G2) is still open: 1.6% in 1954 (B5).
- **The ensembles are nearly deterministic** (carried from gate C). Seat bands come from the political draws only.
- **The real-world file's sourcing.** 40 of 62 URLs were not in the worker's fetch log. The fact-checker will open them
  in phase 3.

### H. Scheduled 1954 events that need no decision
- **World**, through prices and diplomacy:
  - Castle Bravo (1 March);
  - Dien Bien Phu (7 May);
  - the Geneva conference (26 April – 21 July);
  - *Brown* (17 May);
  - the Guatemala coup (June);
  - Nasser and the Suez agreement (19 October);
  - the Algerian war (1 November);
  - the Paris agreements (23 October).
- **India**, a neighbour:
  - Trombay (3 January) and the Department of Atomic Energy (3 August);
  - Kamaraj in Madras (13 April);
  - Dadra and Nagar Haveli (July–August) and the Goa satyagraha (15 August);
  - Kidwai's death (24 October).
- **Pakistan:**
  - the United Front's East Bengal landslide (March) and its dismissal (30 May);
  - the US defence agreement (19 May);
  - SEATO (8 September);
  - the Constituent Assembly dissolved (24 October).
- **Ceylon:** the tea boom, the China rubber-rice pact's second year, and the first World Bank loan (July).
- **Kerala:**
  - the Delimitation and Representation of the People Act 1954 (14 reserved seats, approved 1953);
    *Note (2026-11-03, at approval): not enacted in 1954; the steering file did not carry it, so it was never introduced. Carried to 1955, before the December 1955 cutoff for the 1956 election.*
  - the ME 1130 budget (July);
  - Onam;
  - the Plan's first full year;
  - Sengulam's units commissioned.

### I. After approval
1. **Record the decisions:**
   - the steer `sim/steer/1954.yaml`: menus E, pins D1 and D2, the hidden D3 and D4 as hidden shocks, and the decisions;
   - `params/negotiations/1954.yaml`;
   - `state/decisions.md`.
2. **Builds** (Sonnet in a worktree, or here):
   - the irrigation and flood-control kind and the B1 projects;
   - W-1E: land sales and the planting push, the Plantation Finance Corporation, the commodity boards, the Export
     Promotion Board;
   - the debt-service check;
   - the high-range settlement (D3: settlers into the Devikulam and Peermade cells, demography moves, the exposure
     hazard);
   - the minority-gap term (D4, A-RG14);
   - Mahé's menu;
   - the Liberation Day schedule.

   Separately: merge D13 after its shadow check (B4), and the growth research and refit (B5).
3. **Fact-check** `research/real/1954.md`, starting with every item this page uses.
4. **The month run**, then the review.

## The 1954 month batch (approved)
Drafted and approved 2026-11-03 (user: "Approve as recommended"). Pages [[January 1954]] to [[December 1954]] (`timeline/1954/01`–`12`, status draft). Run
`world-1954-01_1954-12-steer-s1954` (seed 1954, from the approved end-1953 World), the third run of the year (earlier runs archived as
`_archive_world-1954-steer-s1954-r1` and `-r2`; every draw is the same in all three). The Games: `games-1954-s1954`. The run had no
halts, and no member of the Assembly died, so there are no by-elections. Wiki pages: [[Thottappally Spillway]], [[Plantation Finance
Corporation]], [[Commodity boards of Kerala]], [[High Range Colonisation Scheme]], [[Kerala Sahitya Akademi]], [[Mahé]], and updates to
[[Kerala Export Promotion Board]] and [[First Five-Year Plan (Kerala)]].

**What changed after the proposal (user, 2026-11-03; `state/decisions.md`):**
- proposal part 1 approved as recommended (B1–F5, with the hidden D3, D3x and D4), and the household model (D13) native from January;
- the hidden settlement's exposure hazard held flat at 5% a year (A-HX1d);
- population growth (2.75% a year against the real 2.2%) left as it is (A-DM-G1; the birth rate checks against the real 43.9).

**Method fixes found by the builds and the run (Claude):**
- the 1954 builds (T-0087): irrigation and flood control, the export-crops programme, the foreign-loan menus and debt check, the hidden
  high-range items, the Liberation Day draw, the SRC news; the growth refit (A-EC-G3: real growth 2.6% instead of 1.6%);
- a monthly language correction that undid the high-range settlement (fixed in the build);
- finance answers worded as refusals when they were deferrals (A-DV-F1);
- **a double count in the budget**: the 1953 recapitalisation of the Development Fund's industries (Rs 100 lakh) was carried into
  ME 1130 and counted again, so the deficit read Rs 208 lakh instead of **Rs 108 lakh** (A-GV31); the budget speech now names the heads
  its total is built from (A-GV32);
- routine-bill numbering, which gave two Acts the same title and left an Ordinance unreplaced (A-LG-B4), and Ordinance dates out of
  number order (A-LG-O4);
- the Games: a small discrete run for Manila and Vancouver, which the World's sport engine does not cover (A-SPG1–6);
- two canon clashes settled as small details of the approved Plan: the Plan's Export Promotion Board is the existing board of 1952,
  and its coir board the Coir Export Board of 1946 (Claude's judgement, logged).

### The year in brief
- **Politics.** Pattom's government holds all year with 97 of 160 seats:
  - approval falls slowly from 33.8% to 33.2%; vote intention KSC 31.0–31.3%, CPK 22.5–23.2%;
  - no-confidence notices in each session (p about 0.15), none drawn;
  - three sessions (February–March, the budget session, November–December); the Malabar evictions lead the opposition's business,
    with walkouts and five days of disorder in the House ([[February 1954|February]], [[March 1954|March]],
    [[November 1954|November]], [[December 1954|December]]);
  - **36 Acts** and ten Ordinances, almost all routine: among them the [[Kerala Agriculturists' Debt Relief Act 1954]] and the
    [[Kerala Buildings (Lease and Rent Control) Act 1954]] (August), both replacing June Ordinances.
- **Budget ME 1130 (July):** revenue Rs 2,815 lakh, expenditure Rs 2,923 lakh, a **deficit of Rs 108 lakh**, down from Rs 600 lakh
  as world rice fell; the ration subsidy is Rs 39 lakh (Rs 271 lakh a year earlier), and a Rs 100 lakh recapitalisation of the
  Development Fund's industries is the largest new head.
- **The First Plan's first full year.** Work begins on the Thottappally Spillway, Malampuzha, the five Travancore-Cochin
  irrigation projects and the Sengulam–Alwaye–Trivandrum transmission line (January); Sengulam opens (October); the polytechnics at
  Quilon and Calicut (May) and Trivandrum Medical College (November) open; the [[Thottappally Spillway]] opens on 5 December.
- **Export crops.** From August Kerala sells 100,000 acres of Government land over five years (half to smallholders), with the
  [[Plantation Finance Corporation]], four new commodity boards and the export board's wider programme; the London loan is raised
  (September) and the plantation credit line arranged (December). The [[High Range Colonisation Scheme]] makes its first allotments
  in October (2 colonies, 452 families).
- **Economy.** Real growth 2.6% (with the refit), real income per head flat (−0.1%); income per head Rs 274, **1.17 times India's**,
  because India's prices fell in 1954–55. CPI falls from 372 to 360 with the rice glut; the ration needs no subsidy from August;
  rice imports about 295,000 t; unemployment 4.7–7.0%; reserve cover 7.6–8.1 months; strikes in coir (April, 168,400 workers) and
  cashew (October, 47,000); a Rs 95 lakh run on the banks, met by the Reserve Bank (December).
  *Note (2026-11-04, A-LB-12): the monthly unemployment figures of 1954 came from a counting method that let the labour force grow each month against a yearly employment figure, so the rate climbed through the year and fell back each February. The year's rate from the economic accounts is 5.1%. The month pages are left as approved.*
- **Language and the border.** The TTNC takes its case to the States Reorganisation Commission in Madras (May); Kerala protests and
  does not appear. The TTNC's **Liberation Day** (11 August) passes without force. The Tamil-taluk movement's support stays small
  (about 3%).
- **Foreign.** The World Bank lends for the Cochin dry dock (January); Burma and Siam renew their rice contracts; Ceylon defers talks
  on Kerala's nationals; Canada defers the transmission-line aid; the World Bank asks for a study before Neriamangalam; Kerala
  welcomes Panchsheel and Geneva and stays out of SEATO; **Mahé passes to India as a Union enclave** (1 November).
- **Society and culture.** Hindu-Muslim clashes at Kozhikode (August) and Kasaragod (October), without deaths; campaigns by the
  Syro-Malabar hierarchy (March) and the NSS (December), each with a disturbance; the cholera outbreak ends (February); *Neelakuyil*
  (October); the [[Kerala Sahitya Akademi]] is founded.
- **Sport.** The Kerala Defence Force XI win the league; Malabar the inter-division championship; at Manila a swimming bronze and a
  group exit in football; at Vancouver no medal; Kerala joins FIDE.

### Decisions for the user (all approved as recommended, 2026-11-03)
1. **Approve the batch as drafted**, including the draws below. *Recommended: approve.*
2. **The Government's answer to the TTNC after Liberation Day** (pol-liberation_day-1954-4): (a) an inquiry into the day;
   (b) **talks on language rights** with the TTNC, in line with the offer of minority talks under the Treaty of Friendship;
   (c) none. *Recommended: (b).* The day passed without force, so an inquiry has little to find, and talks give the movement a lawful
   channel before the 1956 election. *Approved: (b); written into [[August 1954]].*
3. **The menu outcomes** of the canon seed, as listed under Foreign and Export crops (the Cochin dock loan, Burma, Ceylon, Siam, the
   London loan, Canada, the World Bank, the plantation credit). *Recommended: accept.*
4. **Mahé as an Indian Union enclave pending talks.** The pages have Kerala regret that it was not consulted and ask for talks on
   Mahé's future, trade, roads and water. *Recommended: accept, and carry the talks as a 1955 menu.* *Approved; the Mahé talks go into the 1955 proposal.*
5. **The Games results** (`games-1954-s1954`): a swimming bronze at Manila, a group exit in football, no medal at Vancouver.
   *Recommended: accept.* The medallist's name and event are left open; I can propose a ◆ swimmer at approval.
6. **The export board and the coir board** (Claude's judgement above). *Recommended: accept.*
7. **Open details** left out of the pages rather than invented: the names of the two colonies, the Sahitya Akademi's founding month
   and first president, the subjects of the Syro-Malabar and NSS campaigns, and whether the replacement bills for Ordinances 6 and 7
   (September) passed. *Recommended: leave them open; fill them when a later year needs them.*
8. **A small engine fault to fix before 1955:** private members' bills can repeat a title (a Kudikidappukar "(No. 2)" bill is
   introduced three times in 1954). *Recommended: fix it before the 1955 run, from 1955 only.* *Approved; queued for the 1955 kickoff.*


## Months
- [[January 1954]]: timeline/1954/01.md
- [[February 1954]]: timeline/1954/02.md
- [[March 1954]]: timeline/1954/03.md
- [[April 1954]]: timeline/1954/04.md
- [[May 1954]]: timeline/1954/05.md
- [[June 1954]]: timeline/1954/06.md
- [[July 1954]]: timeline/1954/07.md
- [[August 1954]]: timeline/1954/08.md
- [[September 1954]]: timeline/1954/09.md
- [[October 1954]]: timeline/1954/10.md
- [[November 1954]]: timeline/1954/11.md
- [[December 1954]]: timeline/1954/12.md

## Annual engines
From 1952 the annual engines run inside the World and close their year in December; figures from
`world-1954-01_1954-12-steer-s1954` (S, r3), against 1953 from `world-1953-01_1953-12-steer-s1953`.

| Engine | 1953 | 1954 | Note |
|---|---:|---:|---|
| Population, December (M) | 18.95 | **19.47** | +2.75%; mean for the year 19.23 M |
| Birth rate / death rate, per 1,000 | 43.4 / 16.2 | **43.4 / 15.5** | population engine (births 823,676, deaths 294,757); the cholera outbreak ended in February |
| Adult literacy | 62.6% | **62.9%** | Travancore 66.1%, Cochin 64.5%, Malabar 60.1%, Canara 54.0% |
| Urban share | 13.1% | **13.3%** | |
| GDP, current prices (Rs crore) | 505.7 | **527.1** | +4.2%; the econ engine's price level is unchanged (0.979) |
| Real growth (total, chained) | 1.42% | **2.62%** | with the growth refit from 1954 (A-EC-G3, approved B5) |
| Real income per head | −1.2% | **−0.1%** | real growth less population growth (2.75%) |
| Income per head, current prices | Rs 270 | **Rs 274** | GDP over mean population |
| Poverty headcount | 44.1% | **42.9%** | econ engine; the household cells (D13, native from 1954) give 40.6% in December |
| Workers (thousand) | 6,170 | **6,338** | |
| Tax / GDP | 5.17% | **5.21%** | |
| Overall budget balance / GDP | −1.04% | **−1.14%** | the general government with the Development Fund's works; debt 2.4% of GDP. The ME 1130 budget's own deficit is Rs 108 lakh ([[July 1954]]) |
| Exports / imports, % of GDP | 12.6 / 14.5 | **13.0 / 14.9** | current account −0.44% of GDP |
| Plantations, % of GDP | 19.7 | **20.2** | tea at 1.61 times its trailing price, rubber 1.02, pepper 0.38 (December) |
| Rice harvest (t) | 1,119,934 | **1,113,051** | −0.6%: virippu 479,035, mundakan 478,628, puncha 155,388; the irrigation works are not yet finished |
| Rubber / tea / coffee output (t, December) | 1,514 / 2,177 / 345 | **1,623 / 2,251 / 357** | the land sales' first plantings bear from the 1960s |
| Teachers / hospital beds / road miles | 27,331 / 7,000 / 7,503 | **27,357 / 7,008 / 7,724** | Plan pipeline: 1,177 teachers, 592 beds, 8 dispensaries, 956 road miles |
| Development projects open / jobs | 7 / 953 | **12 / 1,532** | Sengulam, two polytechnics, Trivandrum Medical College and the Thottappally Spillway opened; the Fund's external debt Rs 166 lakh |

*Revised estimate (published in 1956; note 2026-11-11, A-EC-G8): the revised national accounts put 1954's real growth at **2.86%** (preliminary 2.62%) and real income per head at **+0.1%** (preliminary −0.1%); national income Rs 527.0 crore (527.1), poverty 43.0% (42.9%). The preliminary figures in the table are those known during the year and stay as approved.*

*Why the growth gap narrows (Claude, 2026-11-03):* real growth rises from 1.4% to 2.6%, mostly from the growth refit (A-EC-G3: productivity
+1 point a year from 1954, fitted to Kerala's real state income, about 2.3% a year 1950–51 to 1960–61, T-0088). It still falls just short of the
population's 2.75%, so real income per head is flat (−0.1%). The population engine's growth is above real Kerala's 1951–61 rate (about 2.2% a
year): births at 43.4 per 1,000 are the main reason. Checked against K. C. Zachariah (1998, *Demography India*, Table 2): Kerala's real birth rate in 1951–61 was about 43.9, so the
birth rate is right; the gap is a death rate below the real decade average (19.7) and no net emigration (real −0.2% a year). Kept as an
alternate outcome of Kerala's health spending (user, 2026-11-03; A-DM-G1).

**Sport:** the Kerala Defence Force XI won the 1953–54 Kerala Football League ([[April 1954]]); Malabar won the inter-division championship at
Thrissur, 1–0 over Cochin ([[May 1954]]); Mangalore Sporting lead the 1954–55 league in December. At Manila Kerala won a swimming bronze
and went out of the football in the group; at Vancouver its four entrants won no medal (run `games-1954-s1954`).

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head, 1954 (current Rs) | 274 (1954; GDP over mean population) | 233.8 (1954–55, NNP at factor cost per head) | about 566 (1954, national income per head; Ceylon rupee) | S; Economic Survey 1999–2000, App. Table 1.1 (old series, base 1980–81); Central Bank of Ceylon, Annual Report 1954, Part IV, Table 2 |
| Kerala / India, income per head (current prices) | 1950 **1.23**, 1951 **1.23**, 1952 **1.18**, 1953 **1.06**, 1954 **1.17** | 238.8, 247.5, 238.8, 255.8, 233.8 (1950–51 to 1954–55) | — | S; same table; Kerala calendar years against India's April–March years |
| Real income per head, 1954 | −0.1% | +2.1% (1954–55; constant prices 1,195.1 to 1,220.5) | +2.4% nominal (553 to 566) | S; same tables |
| Literacy | 62.9% (adults) | 18.3% (all ages, 1951 census, prior knowledge) | men 80.7% (1953 census; one secondary source, unchecked) | S; definitions differ |
| Death rate, per 1,000 | 15.5 | about 23 (1951–61 census estimate, prior knowledge) | not found | S |
| Infant mortality | not modelled yet | — | not found | — |

*Why Kerala's ratio to India rises again:* not from Kerala's growth but from India's prices. India's wholesale prices fell 6.8% in 1954–55
after the record harvests (104.6 to 97.5, base 1952–53), and its income per head at current prices fell from Rs 255.8 to 233.8, while its
real income per head rose 2.1%. Kerala's nominal income per head rose (Rs 270 to 274) because its price level held: the rice glut lowered
its consumer index about 3% over the year, but tea's boom kept export prices up. On real income per head India still gains about 2 points a
year on Kerala.

## Schedule
**Every month:** The world this month: world, India, neighbours, with Kerala's reactions; Government approval and polls; Money: the peg, reserves, interest rates, banks; Prices: CPI, rice and tapioca; Monthly rainfall against normal; floods and landslides; Births and deaths of notable people.

**Hazards drawn every month:** government; disaster; epidemic; founding; order; party; strike; bank; crown.

**January**
- [L] Storyline: the change to German-style MMP
- [L] Storyline: relations with India: friendship with sovereignty, a minor military (user 2026-10-20)
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [L] Storyline: armed neutrality: force size and cost
- [A] Mundakan (winter) rice harvest
- [L] Storyline: the Kerala rupee's peg (1966 Indian devaluation; a float)
- [L] Storyline: outward policy: limited engagement through trade, not isolation (user 2026-10-20)
- [L] Storyline: reservation and affirmative action (India's from 1950; Kerala's decision later, user 2026-10-20)
- [A] Fix this year's moving festivals (Ramadan and the Eids, Easter, Onam, Pooram) into their months
- [A] Sabarimala season (Mandalam to Makaravilakku)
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
- [S] Asian Games | 2nd Asian Games, Manila: 1 May – 9 May 1954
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
- [S] FIFA World Cup finals (qualifiers in the 1-2 years before: research dates per edition) | FIFA World Cup, Switzerland: 16 Jun – 4 Jul 1954
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**July**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] The budget and the economic survey
- [S] FIFA World Cup finals (qualifiers in the 1-2 years before: research dates per edition) | FIFA World Cup, Switzerland: 16 Jun – 4 Jul 1954
- [S] Commonwealth Games | British Empire and Commonwealth Games, Vancouver: 30 Jul – 7 Aug 1954
- [A] South-west monsoon (onset about 1 June)
- [M] Legislature business: bills, motions, acts passed

**August**
- [A] Independence Day, 15 August
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | Tamil agitation in south Travancore-Cochin; Marthandam firing, Travancore-Cochin: 11 Aug 1954 | prior knowledge; transplant candidate for the Tamil taluks
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Virippu (autumn) rice harvest
- [A] Onam (Thiruvonam in Chingam)
- [A] The August snake-boat race on Punnamada lake | transplant
- [S] Commonwealth Games | British Empire and Commonwealth Games, Vancouver: 30 Jul – 7 Aug 1954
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
- [S] Chess Olympiad | 11th Chess Olympiad, Amsterdam: Sep 1954 (month only) | needs decision: fide (undecided) | month only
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

