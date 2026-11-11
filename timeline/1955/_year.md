---
period: 1955
status: proposed          # skeleton -> proposed (year proposal for the user) -> approved
summary: ""
sim_runs: [kickoff-1955-s1955, _p1955_preview]
months: [1955/01, 1955/02, 1955/03, 1955/04, 1955/05, 1955/06, 1955/07, 1955/08, 1955/09, 1955/10, 1955/11, 1955/12]
---

# 1955

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1955, part 1 (for the user)
*Written 2026-11-03 by Claude. **Approved as recommended by the user on 2026-11-03** ("Approve as recommended"): every item takes the recommended option (B3 (b), D2 (a) after G4, all others (a)), with the story slate S1–S8. Settings go to `sim/steer/1955.yaml`; builds to `collab/tasks/`. Real-world
facts are from `research/real/1955.md` and `research/R-1955-ideas.md` (researched, **pending the fact-check**).*

**The shape of the year.** 1955 is the last year before the February 1956 general election, and it ends with the December
cutoff for the election law.
- **At home:**
  - the rice glut goes on, prices are flat, and the ration earns a margin;
  - the Plan's works are under way;
  - the delimitation Act left over from 1954 must pass;
  - the opposition has a year to campaign.
- **Next door:** the States Reorganisation Commission reports (October) and redraws India by language around Kerala's
  border. In our history it was also the year the Travancore-Cochin ministry fell (February).
- **Outside:** Bandung (April), the Geneva summit, the Warsaw Pact, and Khrushchev and Bulganin in India
  (November–December).
- **Your five new ideas come in this year** (sections B2, B3, C1, C2 and S). Each is mostly **authored steering**, with
  engine work only where a number has to stay consistent from year to year (your direction, 2026-11-03).

**Where the evidence comes from.**
- **Two 30-seed ensembles** from the approved end-1954 World (`world-1954-01_1954-12-steer-s1954/world_approved`), run
  under the draft steer `sim/steer/1955.yaml` (the status quo: no menus, pins or shocks; the multi-year 1954 builds keep
  running).
  - `sim/runs/kickoff-1955-s1955`: the 1955 bands.
  - `sim/runs/_p1955_preview`: the run to the February 1956 election.
- **Real world:** `research/real/1955.md`, and `research/R-1955-ideas.md` for the baselines of the new ideas. That
  second file is thin on quantities: it has the election numbers, but no union or membership series and no yearly
  factory series.

---

### A. What the ensembles show (not canon)
These are medians across 30 seeds. The runs are again nearly deterministic: only the political draws vary.

**Politics**
- **Approval** is 33.2% in December 1955 (32.9–33.3).
- **Vote intention:** Congress 31.1%, CPK 23.1% (22.9–23.9).
  - **The CPK's line has been flat for three years:** 22.5–23.9% in every month since January 1952.
  - It has not moved through two commodity busts, two big strikes, the Malabar evictions or 6–7% unemployment (B2).
- **The 1956 election (FPTP, not canon).** The Congress governs in 29 of 30 seeds: alone in 13, with the community lists in
  15, with the lists and the TTNC in 1. In 1 seed the lists and the TTNC govern without it.
  - Mean seats: Congress 77 (17–116), CPK 43 (22–67), community lists 26 (4–73), TTNC 10 (6–11), League 4.
  - **The CPK governs in no seed.**
- **Acts:** about 28 (21–34), mostly routine; up to 1 no-confidence motion.
- **Forks before 1956:**
  - concessional grain on the PL 480 model (73% of the seeds that reach it);
  - universal ration cards (27%);
  - state control in an Education Act (7%).

**Money and food**
- **Prices are flat:** consumer index 362 in December (+0.5%).
- **Rice:** imports about 0.31 Mt; stocks 2.4 months. The ration earns about Rs 449 lakh into the equalisation account.
- **The budget runs a surplus of about Rs 283 lakh,** financed by market loans for the Plan.
- **Reserves:** cover 7.5 months.
- **Unemployment:** 6.6%.
- **Growth:** national income Rs 541 crore. Total real growth is 1.6%, and income per head falls 1.2% (population +2.8%).
- **Private industry:** about **0 new private firms in the year** (0–1). The firms engine has had no private entry in
  large manufacturing since 1952 (C1).

---

### B. Politics and the 1956 election

| # | Question | Options | Recommended |
|---|---|---|---|
| B1 | **The Delimitation and Representation of the People Act** (approved for 1954, never introduced; 14 SC reserved seats) | (a) **pin its introduction in March 1955 and its passage by July**, so that the February 1956 election runs on the new map. Retitle it "Act 1955", and add a dated note to the 1954 pages that it was carried over. (b) Leave it to the agent (it may miss the December cutoff) | **(a)**. It is approved canon, and the election needs it |
| B2 | **Communist growth (your idea 1)**: how to model it | see B2 below | **(a)** |
| B3 | **A nationalist current (your idea 3)** | see B3 below | **(b)** |
| B4 | **The Senate's March 1956 half** (25 seats) | (a) **drawn by the engine as in 1953**, under the same conventions | **(a)** |

#### B2. Communist growth (idea 1)
**Why the CPK is flat (a method fault, G1):**
1. **Party identification only updates at an election.** Between elections, voters' loyalties hardly move, so three
   years of grievance reach the vote only through the incumbent's approval. That approval is 33%, and it sends voters
   to the community lists as much as to the CPK; the lists' seat band, 4 to 73, shows this.
2. **The CPK has two growth channels, both from 1948:** the land campaign and the coir and cashew campaign. Their
   organisation is 0.18–0.19, and the government "conceded" both, which co-opts them.
3. **The things that built the real party have no channel at all:**
   - educated unemployment among young literates;
   - agricultural labourers' unions in Kuttanad and Palakkad;
   - the cultural front: the reading-room movement, and KPAC's plays (*Ningalenne Communistakki*, 1952);
   - students;
   - the Ezhava shift away from the Congress.

**The real yardstick (pending the fact-check):**
- In Travancore-Cochin in 1954 the CPI took 23 of 117 seats on about 17%. With the PSP and RSP, in the United Front of
  Leftists, it took 51 seats.
- In 1957 the CPI won 35.3% and 60 of 126 seats.
- In Andhra in February 1955 the CPI won 31.1% of the vote but only 15 seats, which shows how FPTP can punish a third of the vote.
- Our CPK is the whole left, at 23% and flat. The real left was about a third of the vote by 1954 and kept rising.

**Options:**
- **(a) Recommended: two small engine channels, plus authored steering.**
  - *Engine (quantified, logged):*
    - **A-PO-C1:** a "jobs" grievance in the young literate cells. It is fed by the labour engine's unemployment times
      the yearly number of school-leavers, so it grows by itself as literacy outruns jobs.
    - **A-PO-C2:** a slow drift in party identification between elections (a share of each year's movement in approval
      and in grievances), instead of waiting for the vote.
  - *Steering (authored, with stated effect sizes):*
    - an **agricultural labourers' union movement** (Kuttanad, Palakkad, Ernad), spawned in 1955 and endorsed by the CPK;
    - a **cultural front**: KPAC touring with *Ningalenne Communistakki*, and the reading-room movement. It is written as
      a salience shift towards the economic axis among young literates;
    - a **students' federation**.
  - *Calibration:*
    - The effect sizes are set so that, under real-like conditions (high unemployment, no land ceiling), the CPK can reach
      the real left's band (about 30–35%) by 1957.
    - In seeds where conditions are kinder to the government, it stays lower. The outcome stays drawn, not pinned.
    - The sizes go in `sim/ENGINES.md` as assumptions.
- (b) **Authored only:** the same movements and events as steering shocks, with no engine change. This is cheaper, but the
  flat line returns as soon as the shocks end.
- (c) Leave it: the CPK stays at 23%.

**Also for you:**
- **B2x. The CPK's India position:** (a) **move its india axis from 0.0 to −0.2**, "soft anti-Indian" as you put it. The
  reason readers can follow: Nehru's government jailed Indian communists in 1948–51, and the CPK suspects New Delhi's
  hand in the TTNC; (b) leave it at 0.0.
- **B2y. The Soviet turn to Nehru (Nov–Dec 1955):** the visit embarrassed the CPI in our history. Here it is a story beat
  (S3) that splits the CPK between Gopalan's mass line and Namboodiripad's parliamentary line. That split is drawn, with
  the engine's split hazard raised for six months.

#### B3. A nationalist current (idea 3)
You asked for an anti-Indian, fully Western-aligned populist party, active later as migrant labour grows. By your later
direction, the immigration engine waits for the Gulf era. The current needs a cause that exists in 1955, and it has
three:
- India has taken Mahé (November 1954);
- the TTNC is pressing Madras's claim to the Tamil taluks and the high ranges;
- the SRC's report (October 1955) will draw India's lines along Kerala's border.

The current sits at the far end of the axes: india −0.8, bloc +0.8, crown +0.5, economy +0.3. Against it stand the
Congress (soft-Western, pro-Indian) and the CPK (pro-Soviet, soft anti-Indian).

**Options:**
- (a) **A party founded before the 1956 election.** It would take votes from the Loyalists and the community lists. It
  needs a founder and a split, and is likely to win 0–2 seats.
- **(b) Recommended: a movement first (October 1955), a party later.**
  - It is spawned after the SRC report as the ◆ **Kerala Raksha Samithi** ("Kerala Defence League"; the name is yours to
    change), with an issue of india and a seed of 0.5–1%.
  - Its founders are ◆ fictional people from the Loyalist and lawyers' circles in Trivandrum (no real person is given
    views they did not hold).
  - The engine's founding hazard can turn it into a party after the election, and that founding comes to you.
  - Its later growth comes from the immigration channel, which is built when Gulf migration begins.
- (c) Nothing until the Gulf era.

---

### C. Economy: private industry and the exchanges

| # | Question | Options | Recommended |
|---|---|---|---|
| C1 | **Private light manufacturing (your idea 2)**, without much government involvement | see C1 below | **(a)** |
| C2 | **A stock exchange and a commodity exchange (your idea 5)** | see C2 below | **(a)** |
| C3 | **The Plan in 1955** | (a) **no new schemes**: the 1954 works run on, and the mid-term review is in 1956. (b) Add the West Coast Canal (it needs a transport build) | **(a)** |

#### C1. Private light manufacturing (idea 2)
**The gap.**
- The firms engine knows only four sectors of large firms: modern manufacturing (10 firms), plantations, cashew and
  coir. Modern manufacturing has had no private entry since 1952.
- The small private workshops that were most of real Kerala's industry are missing: tiles (Feroke, Quilon, Trichur),
  plywood (Kallai), matches, soap, beedi, sawmills, oil mills, rubber goods, hosiery and aluminium ware.
- Canon gives them a base: 469 business groups in 1947, and KIRI, the state holding company, with 53.5% of modern capital.

**The real yardstick (weak):**
- Travancore had about 600–665 registered factories in 1948–49, with about 76,000 workers, mostly cashew, coir and tea.
- Kerala had 2,273 factories in 1959, 1,968 of them with under 100 workers.

**Options:**
- **(a) Recommended: a "light manufacturing" sector of many small firms in the firms engine.**
  - *Starting stock:* about 1,100 small units, set from the 1948–49 and 1959 counts with the cashew, coir and tea units
    taken out. This is an assumption, logged.
  - *Entry:* Poisson, against a hurdle built from credit, power, strikes and the size of the market. Rising income per
    head widens the market.
  - *Competition:* free trade with India brings Indian competition (Sivakasi matches, for example), and Kerala's own
    tariff cannot be used against India under the Treaty.
  - *Credit:* the private banks and the chit funds (kuries).
  - *Government:* no programme. Its only levers are the ones it already has: the power tariff, the credit rate, labour
    law and the strike climate.
  - *Output:* jobs and wages reach the labour and household engines.
  - *Unions:* where unions are strong, militancy raises the hurdle. That is the real tension the CPK's growth (B2) feeds,
    and it is the most interesting interaction in the year.
  - *Story:* a few ◆ firms are named as story beats (S), each with an entry the engine drew.
- (b) **Authored only:** a list of private start-ups each year in the steering file.
- (c) Wait for the Second Plan.

#### C2. A stock exchange and a commodity exchange (idea 5)
**The real yardstick:**
- The Cochin Stock Exchange dates from 1978. Pepper futures at Cochin (IPSTA) date from 1957 or 1959 (sources differ).
- Colombo had share trading from 1896, nearly dead from 1956.
- No earlier Cochin share trading was found.

**Why here it can be earlier:**
- a sovereign state with its own central bank (the RBK, 1948);
- 469 business groups and a run of bank failures;
- KIRI's listed holdings;
- Cochin as the pepper and rubber port of a country that sets its own commodity rules.

**Options:**
- **(a) Recommended: both, in 1955–56, as private associations under a Securities and Forward Contracts Act.**
  - **The Cochin Commodity Exchange** (◆): pepper and rubber futures first, then coconut oil and coir yarn. It is founded
    by the pepper and rubber traders, with the Act and the RBK only licensing it.
  - **The Cochin Stock Exchange** (◆): the brokers' association formalised, with KIRI's minority stakes and the large
    business groups' companies as its first listings.
  - *Engine:* a small exchange kit (a build):
    - the number of listings and the market capitalisation;
    - a share index driven by firms' profits and the RBK's rate;
    - new issues that lower the hurdle for listed firms (linked to C1);
    - futures that dampen growers' price shocks (linked to the commodities engine and the Stabilisation Fund);
    - a hazard of a speculative crash, which is also a story hook.
- (b) **The commodity exchange only** (the stronger precedent); the stock exchange with the Second Plan.
- (c) **Retro canon:** a share brokers' association in Cochin since the 1930s, with a dated note to earlier pages, and the
  Act in 1955 formalising it.
- (d) Defer.

---

### D. Food and money

| # | Question | Options | Recommended |
|---|---|---|---|
| D1 | **The ration's margin** (about Rs 449 lakh a year) | (a) **left to the agent**. The CPK uses it in the campaign as a "hidden tax on rice" (this needs B2's channels to count). (b) Pin a cut in the issue price in the ME 1131 budget (July) | **(a)** |
| D2 | **PL 480 grain** (chosen in 73% of the seeds that reach the fork) | (a) **left to the agent, but check the fork first (G4)**: Kerala is in a rice glut and PL 480 is wheat, so the fork's preconditions may be wrong. (b) Forbid it under armed neutrality | **(a) after G4** |

---

### E. Language and the border

| # | Question | Options | Recommended |
|---|---|---|---|
| E1 | **The talks on language rights with the TTNC** (offered in 1954, approved) | (a) **talks from March 1955, outcome drawn**: (i) a Tamil-medium schools and courts order (support falls); (ii) talks stall (support rises toward the election); (iii) the TTNC walks out after the SRC report. (b) Pin (i) | **(a)** |
| E2 | **The SRC report** (October 1955; it has no authority over Kerala) | (a) **news, plus an Assembly resolution**: "Kerala's frontiers are not for an Indian commission". Pattom's speech is S5. The report raises the TTNC's grievance, and it is the cause of B3. (b) News only | **(a)** |

---

### F. Foreign relations and sport

| # | Question | Options | Recommended |
|---|---|---|---|
| F1 | **Bandung** (18–24 April 1955) | (a) **Kerala invited and attends**: an independent Asian state, and in our history the invitations went well beyond the Colombo Powers' own five. Pattom speaks for armed neutrality (S1). (b) Not invited; welcomes it | **(a)**, pending the fact-check of the invitation list |
| F2 | **Mahé** (an Indian enclave since November 1954) | (a) **a menu of talks with India**: (i) India agrees to talks on a future vote; (ii) India declines (Mahé stays Indian, with a protest); (iii) a customs and transit agreement only. (b) Accept it as Indian | **(a)** |
| F3 | **Khrushchev and Bulganin in India** (18–30 Nov and 7–14 Dec 1955). In our history they reached Ooty and Vadamadurai near Coimbatore, close to the border, but made no Kerala stop (pending the fact-check) | (a) **a menu**: (i) a day in Trivandrum, a short trip from the Coimbatore leg (a Soviet trade offer, and S3); (ii) no visit, a message only | **(a)** |
| F4 | **Ceylon's Kerala nationals** (talks deferred in 1954) | (a) **the menu redrawn** | **(a)** |
| F5 | **Sport** | (a) **the football league, inter-division and the Santosh-style games against neighbours drawn as usual**; Kerala plans its first Olympic team for Melbourne 1956 | **(a)** |

---

### S. Story events (your idea 4): a new standing layer
**The method (for every year from now):**
- Each proposal carries a short **story slate** of ◆ events: scandals, speeches, agitations, visits and quarrels.
- Each entry has:
  - a date or window;
  - its actors: real people from the World roster, checked alive and in office, or ◆ fictional people, named as such;
  - a probability if it is a branch, drawn with its own seed;
  - its **effect as a politics event or scandal shock** (grievances, approval, salience, the groups it targets), so the
    engines carry the consequences and nothing is invented twice.
- The slate lives in the steering file (`shocks`, `kind: story`) and in a registry, `state/registries/stories.yaml`.
- The month writers get each story's text as a fixed point in their brief.
- Most entries need no engine. That follows your direction that non-deterministic steering need not be engine-driven.

**The 1955 slate (approve, change or strike each):**

| # | When | Story | Draw | Effect (into the engines) |
|---|---|---|---|---|
| S1 | Apr | **Pattom at Bandung**: a speech for armed neutrality and against blocs; Nehru and Zhou Enlai both court the small kingdom (with F1 (a)) | certain if F1 (a) | Congress approval +0.5 for 3 months; salience of the bloc axis up |
| S2 | Feb–Jun | **The Cochin dock contract affair**: a contract under the World Bank loan steered to a business group tied to a minister (drawn from the cabinet roster). The CPK raises it in the House | 35% | if drawn: corruption grievance +; Congress approval −1.5; a resignation drawn at 40% |
| S3 | Nov–Dec | **The Soviet visit and the CPK's quarrel**: Soviet praise of non-alignment, and the CPK split between Gopalan's mass line and Namboodiripad's parliamentary line (with F3) | certain; the split is drawn by the engine | the CPK's split hazard ×2 for 6 months |
| S4 | Jun–Aug | **The agricultural labourers' strike in Kuttanad** at harvest, the first test of the new union (B2) | 50% | wages and land grievances +; strike days through labour |
| S5 | Oct | **"Not one inch": Pattom's speech** in the Assembly answering the SRC report, and the start of the nationalist current (B3) | certain | india salience up across Malayalam cells; Congress approval +1 for 2 months |
| S6 | Jul–Sep | **A students' fee strike** in Trivandrum and Ernakulam, led by the new students' federation (B2) | 40% | jobs grievance + among young literates; police response drawn |
| S7 | Any | **A private industry story**: the first plywood or tile company issue on the new exchange, or a well-known business family's match factory closed by Sivakasi competition (needs C1 and C2) | from the engine draws | none beyond C1 and C2 |
| S8 | Dec | **The CPK's election manifesto**: land to the tiller, a ceiling, the ration margin back to the people | certain | the CPK's land position; salience of land up |

**Recommended:** the method as written, and S1–S8 as listed. S2, S4 and S6 are draws, so some of them will not happen.

---

### G. Engine faults found while preparing this (method, not canon)
- **G1. Vote intention is frozen between elections** (B2): fixed by A-PO-C1 and A-PO-C2 if B2 (a) is approved.
- **G2. No private entry in manufacturing since 1952** (C1).
- **G3. Repeated private members' bill titles** (fix approved at the 1954 batch): to be done before the 1955 run.
- **G4. The PL 480 fork fires in a rice glut** (D2): check its preconditions before the run.
- **G5. No international migration in the World:** deferred to the Gulf era (your direction).
- **G6. Labels:** `econ_growth_per_head` is total growth (A-EC-G1, known). The prose uses "income per head" from
  `politics_growth_per_head`.

---

### H. Scheduled 1955 events that need no decision
- **Real-world news** from `research/real/1955.md`: the Avadi session's "socialistic pattern" (January), Andhra's election
  (February–March), the Warsaw Pact (May), the Geneva summit (July), the Goa satyagraha (August), Ceylon at the UN
  (December).
- **The monsoon, the July budget (ME 1131), the coir and cashew wage rounds, the football league.**
- **Void here:** the fall of the Travancore-Cochin ministry (10 February 1955). In our history Pattom's PSP ministry lost the Congress's support, and Panampilly formed a Congress ministry after 12 TTNC members crossed over (the details are weak). Here Pattom leads a Congress majority of 97 of 160 and has no partner to lose. The real crossing of the TTNC to a ruling party is the precedent for E1 (i).

### I. After approval
1. Record the decisions in `state/decisions.md` and `sim/steer/1955.yaml` (status approved); menus F2–F4 in
   `sim/params/negotiations/1955.yaml`; the story slate in `state/registries/stories.yaml`.
2. Fact-check `research/real/1955.md` and the ideas file (`fact-checker`).
3. **Builds** (one task, Sonnet):
   - A-PO-C1 and A-PO-C2;
   - the light-manufacturing sector;
   - the exchange kit;
   - the story-shock kind;
   - G3 and G4.
   Then the full tests and a short ensemble, to show the CPK's path and private entry before the run.
4. The steering run, its review, the month pages, the annual figures, the wiki pages (the exchanges, the CPK's new fronts,
   the movement in B3), and the batch.

**Approve as recommended?** Or answer by letter and option (for example "B3 (a), C2 (c), strike S2").

### Scheduled big events
- Jan: Year kickoff: demography, macro, firms, education annual runs
- Apr: Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) (Bandung Conference, Bandung: 18 Apr – 24 Apr 1955)
- Jun–Sep: South-west monsoon (onset about 1 June)
- Jul: The budget and the economic survey
- Sep–Oct: India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) (States Reorganisation Commission reports, India: 30 Sep – 10 Oct 1955)
- Nov–Dec: Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) (Khrushchev and Bulganin tour India, India: Nov 1955 (month only))

## The 1955 month batch (approved)
Drafted and approved 2026-11-04 (user: "Approve as recommended"). Pages [[January 1955]] to [[December 1955]] (`timeline/1955/01`–`12`, status draft). Run
`world-1955-01_1955-12-steer-s1955` (seed 1955, from the approved end-1954 World), the second run of the year (r1 archived as
`_archive_world-1955-steer-s1955-r1`; every draw is the same in both). Discrete runs: `elec-1955-byelections-s1955` (Kochi) and
`events-1955-s1955` (the dock-contract minister). Builds: T-0089 A (politics) and B (economy), merged before the run. Wiki pages:
[[Delimitation and Representation of the People Act 1955]], [[Securities and Forward Contracts Act 1955]], [[Cochin Commodity Exchange]],
[[Agricultural labourers' unions (Kerala)]], [[Kerala Students' Federation]], [[Kerala Raksha Samithi]], [[1955 Kerala by-elections]], and
a 1955 section on the [[High Range Colonisation Scheme]].

**What changed after the proposal:**
- **The High Range exposure (mid-year decision, user, 2026-11-04).** The run drew the exposure in February (p 0.0042 a month). The
  Government defends the scheme as open to all and grants a committee of the House, which has not reported by December. Settlement
  continues at the approved pace. In the model, the committee eases the Tamil cells' language grievance a little for six months (A-HX2).
- **The fact-check** (`research/real/1955.md`, 2026-11-04) changed no decision. Bandung, the Soviet leaders' route and the SRC's dates
  were confirmed; Avadi, the Untouchability Act and the SBI date were corrected. Still open: the SRC report's publication day, and
  Panampilly's swearing-in (void here anyway).
- **Small details inside approved items (Claude):**
  - the Securities and Forward Contracts Act passes the legislature as Act 9 (assent 18 July) and comes into force on 1 August, so that
    the approved "Act, July 1955" has an Act number (A-LG-P2);
  - the Assembly does not sit in October, so S5 ("Not one inch") is a public speech in Trivandrum, and the frontiers resolution (E2) is
    adopted in the November session;
  - the dock-contract minister is drawn only from the simulated (◆) ministers able to let a port contract, so that no real person is
    cast in an invented scandal. That leaves E. Kesavan (Public Works).

**Method fixes found by the run review (Claude):**
- **Unemployment no longer climbs within a year and falls back each February** (A-LB-12). Since 1952 the labour force grew month by
  month against a yearly employment figure, so the monthly rate rose about 0.2 points a month (4.7% to 7.0%) and reset in February.
  From February 1955 the force is counted when the year's employment arrives, and the rate holds at about 4.7%. Decision 5 below.
- **By-elections follow Article 50.** Kochi (vacant in February) is filled in June. Kalpetta (November) and Kollam North (December) are
  not filled, because the Assembly's term ends with the February 1956 election.
- The T-0089 builds: the steering-shock bridge, the CPK's channels (A-PO-C1–C5), the pinned delimitation Act, unique bill titles (G3),
  light manufacturing, the exchanges, and the PL 480 check (G4: no PL 480 grain in a glut).
- Logged open: approval barely moves (A-PO-S1; Decision 6).

### The year in brief
- **Politics.** Pattom's government holds all year:
  - **seats** 97 of 160 in January, 96 from February (S. Mani Joseph, Kochi), 95 in November and 94 in December (two more KSC members
    die), still a majority;
  - the January no-confidence motion lost 60–94 ([[January 1955]]);
  - **approval** flat at 33.0–33.3%;
  - **vote intention** KSC 31.0% to 29.2%, **CPK 22.9% to 26.5%**;
  - **the Kochi by-election** (June) is a Community lists gain, won by P. C. Balakrishnan Warrier ([[June 1955]]);
  - Public Works Minister E. Kesavan resigns in May over the Cochin dock contract ([[April 1955|April]], [[May 1955|May]]);
  - **31 Acts** and 7 Ordinances, among them the **[[Delimitation and Representation of the People Act 1955]]** (Act 8, 13 July: 14
    reserved Scheduled Caste seats for the 1956 election), the [[Securities and Forward Contracts Act 1955]] (Act 9) and the
    [[Kerala Agriculturists' Debt Relief Act 1955]] (Act 18, September).
- **The CPK's year.** A sharper line towards New Delhi (January); the agricultural labourers' unions of Kuttanad, Palakkad and Ernad
  (March); the [[Kerala Students' Federation]] (June) and its peaceful fee strike (August); no harvest strike in Kuttanad; the Soviet
  leaders' praise of non-alignment sharpens the Gopalan–Namboodiripad quarrel, without a split; the election manifesto (December).
- **Language and the border.** The High Range allotments' bias is exposed (February); the Government defends the scheme and grants a
  committee of the House. The talks on language rights with the TTNC open in March and fail when the **TTNC walks out after the SRC
  report** (October). Pattom answers the report ("Not one inch", October), and the House resolves that Kerala's frontiers are not for an
  Indian commission (November). The **[[Kerala Raksha Samithi]]** is founded (October). Tamil-taluk movement support stays about 2.5%.
- **Budget ME 1131 (July):** revenue Rs 2,957 lakh, expenditure Rs 2,674 lakh, **a surplus of Rs 283 lakh**, the first since the
  Plan began. The ration makes a margin of about Rs 449 lakh in the world rice glut, which the CPK calls a hidden tax on rice; the
  issue price is cut by Rs 1 a maund (from September).
- **Economy.** Real growth 1.6%; real income per head −1.2% (population +2.8%); income per head Rs 274, **1.18 times India's**. The rice
  harvest is up 6.9%, to 1.19 Mt; imports 312,000 t, almost all in January–April; stocks are down to 1.5 months in November. CPI 363 to
  362. Unemployment 4.7% on the new returns. Private light manufacturing grows from 1,107 to 1,221 units. The
  [[Cochin Commodity Exchange]] opens (1 October). Reserve cover is 7.4–7.5 months. Three small banks fail, with runs met by the Reserve
  Bank (March, October, November). There are no strikes in coir or cashew. Minimum wages are raised (coir, plantations, cashew), the
  provident fund is extended, and the Government decides to draft an Agricultural Workers Bill (June).
- **The Plan.** Neriamangalam begins (January); Malampuzha (August), the FACT expansion (September) and the Kerala Titanium expansion
  (October) open; the third and fourth batches of rural health centres open (January, November). The [[High Range Colonisation Scheme]]
  reaches 14 colonies and 2,264 families.
- **Foreign.** Kerala attends **Bandung** (April), where Pattom speaks for armed neutrality. India declines talks on **Mahé** (May).
  Ceylon agrees to talks on Kerala's nationals (June). **Khrushchev and Bulganin spend a day in Trivandrum** (end of November), with a
  Soviet trade offer. Kerala welcomes Ceylon into the UN (December).
- **Society.** Hindu-Muslim clash at Mangalore (February, no deaths); NSS campaigns with disturbances (May, August); cholera in
  Travancore (August, 205 deaths) and Canara (November, 176); floods in ten taluks (September, about 70 dead) and a landslide at
  Sulthanbathery (17 dead).
- **Sport.** Alappuzha Coir Mills SC win the 1954–55 league; Malabar the inter-division title (2–1 against Canara); the first Olympic
  team is planned for Melbourne 1956.

### Decisions for the user (all approved as recommended, 2026-11-04)
1. **Approve the batch as drafted**, including the draws below. *Recommended: approve.*
2. **Who takes Public Works after E. Kesavan resigns** (May; `events-1955-s1955`, resignation drawn at 40%, draw 0.368):
   (a) **the Prime Minister holds it until the February 1956 election**; (b) another sitting minister adds it; (c) a new minister from
   the KSC benches. *Recommended: (a).* It is nine months to the election, and a new appointment would reopen the affair. *Approved: (a); written into [[May 1955]] and the later months.*
3. **The draws of the year**:
   - three KSC members die;
   - the Kochi by-election is a Community lists gain (p_win 0.20, an upset);
   - S2 is exposed (35%), and Kesavan resigns (40%);
   - the TTNC walks out after the SRC report (25%);
   - India declines on Mahé (45%);
   - Ceylon agrees to talks (35%);
   - the fee strike is dispersed peacefully (25%), and there is no Kuttanad strike (50%);
   - the Soviet day in Trivandrum (40%).
   *Recommended: accept.* *Approved.*
4. **The Agricultural Workers Bill.** In June the Government decides to draft it (job preference, an eight-hour day, a provident fund,
   tribunals). It mirrors the real Kerala Act of 1974, about nineteen years early, and comes before the House no earlier than December
   1956. (a) **Accept** it as the Government's answer to the new agricultural labourers' unions, as a 1957 item. (b) Strike it, and gate
   the mirror to a later year. *Recommended: (a).* The unions and the CPK's rise give a Congress government a reason to move early. *Approved: a 1957 item.*
5. **The unemployment series of 1952–54.** The approved month pages of those years quote a monthly rate that climbs and resets each
   February (A-LB-12). (a) **Add a dated note to each of the 1952–54 year pages**, saying the monthly figures came from a counting method
   and that the annual rate was about 5.1%, and leave the month pages as they are. (b) Leave them. *Recommended: (a).* *Approved; the notes were added to the 1952, 1953 and 1954 year pages on 2026-11-04.*
6. **Approval barely moves** (A-PO-S1): 33–34% since 1952, through a scandal, a resignation and a by-election loss. (a) **Before the 1956
   election run, let news act on approval directly** (a jump that decays) and test it against the 1952–55 events. (b) Leave it.
   *Recommended: (a).* It decides how the February 1956 result reads. *Approved: a build before the 1956 election run (collab/BOARD.md).*
7. **The CPK's plateau** (builder A's review point). The CPK ends 1955 at 26.5% and, in the 30-seed ensemble, stays at about 25.7%
   through 1956 (49 of 160 seats in February 1956). It does not climb towards the real left's 30–35% of 1957. A-LB-12's lower
   unemployment also weakens the educated-unemployment channel (A-PO-C1). (a) **Accept the plateau for the 1956 election**, and revisit
   the CPK's growth in the 1956 proposal. (b) Strengthen a logged channel now and rerun. *Recommended: (a).* The 1956 election should
   come from the engines as they stand. *Approved; the CPK's growth is a 1956 proposal item.*
8. **Open details** left out of the pages rather than invented: the committee's chairman and members; the days of Pattom's speech, the
   frontiers resolution and the Soviet visit; the content of the trade offer; the Raksha Samithi's founders; the SRC report's
   publication day; the Olympic committee's president. *Recommended: leave them open.*


## Months
- [[January 1955]]: timeline/1955/01.md
- [[February 1955]]: timeline/1955/02.md
- [[March 1955]]: timeline/1955/03.md
- [[April 1955]]: timeline/1955/04.md
- [[May 1955]]: timeline/1955/05.md
- [[June 1955]]: timeline/1955/06.md
- [[July 1955]]: timeline/1955/07.md
- [[August 1955]]: timeline/1955/08.md
- [[September 1955]]: timeline/1955/09.md
- [[October 1955]]: timeline/1955/10.md
- [[November 1955]]: timeline/1955/11.md
- [[December 1955]]: timeline/1955/12.md

## Annual engines
Source: `world-1955-01_1955-12-steer-s1955` against `world-1954-01_1954-12-steer-s1954`

| Engine | 1954 | 1955 | Note |
|---|---:|---:|---|
| Population, December (M) | 19.47 | **20.02** | mean for the year 19.77 M |
| Birth rate / death rate, per 1,000 | 43.4 / 15.5 | **43.4 / 15.3** | births 846,677, deaths 298,903 |
| Adult literacy | 62.9% | **63.1%** | Canara 54.2%, Cochin 64.8%, Malabar 60.3%, Travancore 66.4% |
| Urban share | 13.3% | **13.6%** | |
| GDP, current prices (Rs crore) | 527.1 | **540.9** | econ price level 0.979 to 0.982 |
| Real growth (total, chained) | 2.62% | **1.60%** | |
| Real income per head | −0.1% | **-1.2%** | population growth 2.80% |
| Income per head, current prices (Rs) | 274 | **274** | GDP over mean population |
| Poverty headcount | 42.9% | **43.2%** | |
| Workers (thousand) | 6,338 | **6,502** | |
| Tax / GDP | 5.21% | **5.34%** | |
| Overall budget balance / GDP | -1.14% | **-0.49%** | the general government with the Development Fund's works; debt 1.8% of GDP. The ME 1131 budget's own account shows a surplus of Rs 283 lakh ([[July 1955]]) |
| Exports / imports, % of GDP | 13.0 / 14.9 | **13.2 / 15.2** | current account -0.39% |
| Plantations, % of GDP | 20.2 | **20.5** | |
| Rice harvest (t) | 1,113,051 | **1,190,177** | virippu 465,640, mundakan 548,100, puncha 176,437 |
| Rubber / tea / coffee output (t, December) | 1,623 / 2,251 / 357 | **1,803 / 2,224 / 356** | |
| Teachers / hospital beds / road miles | 27,357 / 7,008 / 7,724 | **27,438 / 7,016 / 8,008** | pipeline: teachers 1,236, beds 622, dispensaries 8, roads 840 |
| Development projects open / jobs | 12 / 1,532 | **17 / 2,507** | |

*Revised estimate (published in 1956; note 2026-11-11, A-EC-G8): the revised national accounts put 1955's real growth at **1.70%** (preliminary 1.60%) and real income per head at **−1.1%** (preliminary −1.2%); national income Rs 540.8 crore (540.9), poverty 43.2% (43.2%). The preliminary figures in the table are those known during the year and stay as approved.*

Sport (state at December): inter-division final Malabar 2–1 Canara at Thrissur; league 1955–56 led by FACT SC (Alwaye).

*Reading the table:* real growth is total real GDP growth (chained); real income per head is that less population growth (A-EC-G1). Growth slows from 2.6% to 1.6% while population grows 2.8%, so real income per head falls 1.2%, after −1.2% in 1953 and −0.1% in 1954. The rice harvest is up 6.9% (1.11 to 1.19 Mt), unemployment is 4.7% on the new returns (A-LB-12), and private light manufacturing adds about 110 units. The growth trend below the population's is the open model question A-EC-G2, with the population growth above the real 2.2% (A-DM-G1, left as is by the user).

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head, 1955 (current Rs) | 274 (1955; GDP over mean population) | 233.1 (1955–56, NNP at factor cost per head) | per head not found; GNP about Rs 5,100 million (1955), +6.8% on 1954 | S; Economic Survey 1999–2000, App. Table 1.1 (old series, base 1980–81); Central Bank of Ceylon, Annual Report 1955 |
| Kerala / India, income per head (current prices) | 1950 **1.23**, 1951 **1.23**, 1952 **1.18**, 1953 **1.06**, 1954 **1.17**, 1955 **1.18** | 238.8, 247.5, 238.8, 255.8, 233.8, 233.1 (1950–51 to 1955–56) | — | S; same table; Kerala calendar years against India's April–March years |
| Real income per head, 1955 | −1.2% | +0.7% (1955–56; constant prices 1,220.5 to 1,228.7) | not found | S; same table |
| Literacy | 63.1% (adults) | 18.3% (all ages, 1951 census; no 1955 figure) | not found for 1955 | S; definitions differ |
| Death rate, per 1,000 | 15.3 | not found for 1955 (27.4 in 1951) | not found for 1955 | S; research/real/1955.md |
| Infant mortality | not modelled yet | not found for 1955 (146 in 1951) | not found | — |

*Why the ratio barely moves:* India's income per head at current prices was flat (Rs 233.8 to 233.1) as its wholesale prices fell again
after the good harvests (97.5 to 92.4, base 1952–53; one RBI table seen only in a search snippet, unchecked), while its real income per head
rose 0.7%. Kerala's nominal income per head held at Rs 274: its price level rose a little (econ 0.979 to 0.982) and real income per head
fell 1.2%. On real income per head India gains about 2 points on Kerala again, as in 1953 and 1954. The cause is the model's growth trend,
not a 1955 event (A-EC-G2, open).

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
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Bandung Conference, Bandung: 18 Apr – 24 Apr 1955 | prior knowledge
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
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | States Reorganisation Commission reports, India: 30 Sep – 10 Oct 1955 | prior knowledge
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
- [S] India's linguistic-states struggle: effect on Kerala's minority taluks and the border (user 2026-10-20) | States Reorganisation Commission reports, India: 30 Sep – 10 Oct 1955 | prior knowledge
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Domestic football: league and cup
- [A] Nobel prizes announced (world; any Kerala nominee or laureate)
- [A] North-east monsoon

**November**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Khrushchev and Bulganin tour India, India: Nov 1955 (month only) | month only; prior knowledge
- [A] Honours list on the sovereign's birthday
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] Sabarimala season (Mandalam to Makaravilakku)
- [A] Domestic football: league and cup
- [A] Domestic first-class cricket season
- [A] North-east monsoon
- [M] Legislature business: bills, motions, acts passed

**December**
- [S] Cold War event: its effect on the Communist Party of Kerala (user 2026-10-20) | Khrushchev and Bulganin tour India, India: Nov 1955 (month only) | month only; prior knowledge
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

