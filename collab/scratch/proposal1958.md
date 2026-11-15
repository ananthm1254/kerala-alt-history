## Year proposal 1958, part 1 (for the user)
*Written by Claude (Sonnet 5.5, pilot method, `collab/pilot/1958-pilot-log.md`), 2026-11-15. Nothing here is canon until approved.*
*Approval line: (open).*

> **Order of work.** The 1 January 1958 state listed two builds before the 1958 kickoff: **one owner per number** (RBK reserves,
> current account, price level, budget balance) and **real death dates**. Neither is built, so the kickoff and preview ran without
> them. Both come first in section I, before the steering run. **The reserves and current-account bands in section A may move
> when one-owner-per-number lands** (the ledger shows RBK reserves of Rs 6,740 lakh against econ's Rs 3,116 lakh).

**The shape of the year.** At home, Pattom's Congress ministry (81 of 159 sitting members; Vaikom vacant since A. J. John's death on
1 October 1957, its by-election due in February) starts with approval at 31% and the Education portfolio held by the Prime
Minister. The Left Front (CPK and the Kerala Socialist Party) is the opposition, and its land campaign has already cost a life at
Walluvanad (26 Dec 1957). The 1957 industrial turn is under construction (Kayamkulam, Aluva tyres, the export mill, the Kottayam
estate, the Vizhinjam harbour and port study). Growth is about 2% against population growth near 2.3%, so income per head is about flat
to falling again. The year's big home dates are the Vaikom by-election, the July budget (a deficit near Rs 595 lakh), the
preparation of the Second Plan from August, and the Vizhinjam study's report in December. Outside: the UAR and the Iraqi revolution,
Ceylon's riots (22-29 May) and its Tamil Language Act (3 Sep), Pakistan's martial law (Oct), India's budget after the Mundhra
scandal, the Asian Games (Tokyo, 24 May-1 Jun) and the World Cup (Sweden, 8-29 Jun).

**Where the evidence comes from.**
- Kickoff ensemble `kickoff-1958-s1958` (30 seeds, status quo, 0 halts). Preview `_p1958_preview` to 1961-03, and `_p1958_preview_e`
  to 1961-06 with a draft steer entry for the February 1961 election (**preview only**: a constitution-scheduled election is not built).
- Steering draft `sim/steer/1958.yaml` (autonomous, no pins).
- `research/real/1958.md`: **researched, pending fact-check** (gaps listed in its front matter).
- 1 January 1958 state (`state/world-state.md`).

### A. What the ensembles show (not canon)
Status quo, 30 seeds, December 1958 (10th / 50th / 90th percentile). The bands are narrow because the economy is nearly
deterministic and only the political draws vary (as in the 1957 proposal).

| | 10th | 50th | 90th |
|---|---:|---:|---:|
| GDP at current prices, Rs crore (Dec 1957: 602) | 626 | 628 | 629 |
| Real growth, total (`econ_growth_per_head`, A-EC-G1: total, not per head) | 1.7% | 2.0% | 2.2% |
| Population, m (Dec 1957: 20.97) | 21.45 | 21.45 | 21.45 |
| Consumer prices, year (Dec) | 3.2% | 3.2% | 3.3% |
| Unemployment | 5.0% | 5.1% | 5.2% |
| Poverty (12-month mean; 1957: 50.1%) | 52.0% | 52.1% | 52.3% |
| RBK cover, months (Dec 1957: 7.3) | 6.8 | 6.9 | 7.1 |
| Government approval | 30.6% | 31.8% | 32.5% |
| Intention KSC / CPK | 36% / 28% | 37% / 30% | 38% / 30% |
| Acts passed | 18 | 25.5 | 31 |
| No-confidence motions | 0 | 1 | 2 |
| Power supply, MW | 86.5 | 86.5 | 86.5 |
| Rice stock, months; rice imports, t | 2.82; 395,575 in every seed | | |
| Budget deficit, Rs lakh (1957: 519; 1959: 350; 1960: 460) | 595 in every seed | | |

**Risks in the year (30 seeds).**
- **A government fall drawn in 4 seeds** (about 13%, p about 0.02 a month; a stop for the user if it happens).
- **A split of the CPK in 3 seeds** (April); **a Tamil-taluk demand escalating to regional autonomy in 2 seeds** (November).
- **A Soviet credit offer for Kayamkulam in 1 seed** (June, 2.5% over 12 years, repayable in tea, rubber and cashew).
- **Deaths of sitting members:** a by-election drawn in 14 of 30 seeds, besides Vaikom.
- **The Vizhinjam port study reports in December** in every seed: *feasible* in 9, *feasible at high cost* in 11, *not now* in 10.
- **Disorder and firings.** Real 1958 had police firings at Chandanathope (26 Jul, two cashew workers) and Munnar (20 Oct, two
  plantation workers) and a poisoning at Sasthamkotta (29 Apr, 108 dead in Kerala). Here they are **draws of the unrest and
  disaster engines, not replays** (the Left Front opposes, and cashew and plantation labour exist); `leg_disorder` runs 1-5 a year.
- **The general election of February 1961** (`_p1958_preview_e`, status quo to 1961, the 1951-census map): a Congress-led government is
  re-formed in **25 of 30 seeds**, a CPK-led one in about 5; a majority government in 23, a coalition in 7. Congress seats average
  86 (range 42-120), CPK 51 (16-89), the League 12.5, the Tamil party 9; in seeds with a Congress split the breakaway takes about 28.
  A band, not a forecast: the draft steer's election entry is there for this preview only.

### B. The Education portfolio and aided schools
**Question.** The Education portfolio has been with the Prime Minister since A. J. John's death. The appointment rule fills it in January
(A-NE-C1: a draw among government members; its top five are logged). The question the real 1958 turned on (Education Bill, Supreme
Court opinion on 17 May, passed again in November) is open here as a choice: `education.education_act_state_control` is chosen in
about 17% of seeds without a steer. In real Kerala the NSS and the Church allied against it in December 1958; here a front has a cause
only if the KSC government legislates.
- **(a) The engines.** The rule appoints a minister; state control comes by draw (about 1 seed in 6). Schools stay with the managers.
- **(b) Grant-in-aid kept, a teachers' service code.** The ministry keeps aided-school management and grants and brings in a code on teachers' pay
  and dismissal appeals, introduced in the July-August session. ◆ Cause: the new minister inherits the question and the Left Front
  presses it. Engine: a pinned bill; a negotiations menu with the managers.
- **(c) State control** (direct salary payment, regulation of aided schools). Engine: a pinned bill. **Risk: an NSS-Church front** against the
  government from December (a movement draw); the Muslim managements split.
- **Recommended: (b).** It answers the Left Front without giving a front its cause.

### C. Land
**Question.** Land salience is the second-highest issue (0.39 of 1.0 in 1958, after governance 0.49); the CPK's land campaign led to
Walluvanad; the storyline's next step is "a ceiling and ownership" (the CPK's demand). The Kingdom already has the 1948 Malabar and Canara Tenancy Act.
- **(a) The engines.** Land bills come by draw; no pin.
- **(b) A Land Reforms Commission** appointed in the spring session, to report in 1959 on a ceiling, tenants' purchase rights and the
  Malabar jenmi question; no bill in 1958.
- **(c) A tenancy and ceiling bill** introduced in 1958. **Risk: the same NSS-Church front** (landlord and church-land interests) and a split
  in the KSC's own landed members.
- **Recommended: (b).** It takes the issue before the CPK's campaign grows, and costs nothing until 1959.

### D. The Foreign Investment Act (carried from 1957)
The 1957 decision B1 (a) approved foreign equity to 49%, repatriation and a five-year tax holiday. The Bill was introduced on 12 November 1957 and
**is in select committee**; without a steer the preview chooses it in only 30% of seeds. (a) **Pin its passage in the spring session** (the approved
policy carried through). (b) Leave it to the draws. **Recommended: (a).**

### E. The Kerala Panchayats Act amendment (D19-3, approved)
The 1958-59 amendment of the Kerala Panchayats Act 1953 (five-year terms, first Kingdom-wide local elections in 1960, on the Assembly roll)
needs a month. (a) **Introduced in the winter session (November 1958), in force by March 1959.** (b) Introduced in the spring session 1959.
**Recommended: (a)**, so the 1960 elections have a year of preparation. Engine: a pinned bill (the local-bodies layer, T-0127, acts from 1959).

### F. The Delimitation Commission on the 1951 census
The 1957 decision D19-1 put the commission's appointment, chair and report in the 1958-60 proposals. (a) **Appointed in March 1958, a retired High
Court judge as chair, report by December 1959** (fourteen months before the election). (b) Appointed in 1959. **Recommended: (a).** The chair's name
is chosen at the pages stage.

### G. The budget and the Second Plan
- **G1. The July 1958 budget.** The deficit is Rs 595 lakh in every seed, up from Rs 519 lakh; `tax.general_sales_tax_act_1963` (a general
  sales tax, the catalogue entry) is chosen in 63-83% of seeds, mostly in 1959. (a) **Leave the engine's choice** (the budget working
  session shapes it once built). (b) Pin a general sales tax in the July budget. (c) Hold taxes and borrow more (a bigger Kerala Development Loan).
  **Recommended: (a)** until the budget session exists.
- **G2. The Second Plan, prepared from August 1958.** U7 (a coastal urban-industrial centre) and the open items (Kayamkulam unit 2, Vizhinjam)
  are for the **Planning Board working session in August**, where you sit as a member; they are not decided here. What is set here is the
  frame: **First Plan Rs 7,751 lakh, lagging schemes re-phased to 1958; the Second Plan sized in the session**. The session needs the build in
  section I (budget and plan pins and the halt), which skill `simulate` says to do in the 1958 cycle.

### H. Vizhinjam, Ceylon, stops
- **H1. The Vizhinjam port study.** It reports in December, **after** the Second Plan's preparation starts in August. (a) **Take the draw** (the study reports
  what it finds; the August session is told it is pending). (b) Pin "feasible at high cost". **Recommended: (a).**
- **H2. Ceylon's riots (22-29 May).** (a) **A gift of about Rs 2 lakh through the Red Cross to the riots' relief**, and an offer to talk on Kerala nationals.
  (b) News only. The Tamil-taluk movement's support is about 2.3% and may rise. **Recommended: (a)**, as for the December 1957 floods.
- **H3. Stops.** (a) **Not autonomous**: stops at a government fall, a defeat asking resignation, a split, a covert exposure and any Soviet offer.
  (b) Autonomous. **Recommended: (a).**

### P. Premises and open points carried forward
- **Done in the World by the 1957 approval:** Vaikom's by-election queued (`byel`: Vaikom, vacated 1957-10); the Foreign Investment Bill in select committee;
  the Kerala Family Planning Board (about 20 clinics, camps from 1958); the Kerala Industrial Development Corporation; the training institutes.
- **Checked at the run review** (not visible in the kickoff output): the Vaikom by-election in February; the January Education appointment.
- The Act of 1958-59 amends the Panchayats Act 1953 and the Municipalities Act; the SC reservations lapse on 25 Sep 1961 unless renewed;
  the census is in March 1961.
- Void here (no Indian state of Kerala): the 1958 Devikulam by-election (Rosamma Punnoose), the Supreme Court's opinion on the Education Bill, the
  EMS ministry. **News only:** India's Union budget (28 Feb), Mundhra, the Armed Forces (Special Powers) Act, Pakistan's coup, the Gulf.
- **Real deaths:** Vallathol Narayana Menon (13 Mar 1958) is not a member. How the World learns real death dates is the build in section I, not a canon decision.

### Engine faults found while preparing this (method, not canon)
- **F1. Kickoff text counts the dead.** A draw's text says "majority 82/160"; the canon count is 81 of 159. Check whether only the text or the draw's seat count
  uses the old figure (run review).
- **F2. `propose` prints blanks** for `cdr` and `adult_literacy`; the preview's `summary.json` labels the 1961 election `election_1956` and names the old party id `ttnc`.
- **F3. A constitution-scheduled election** is not built (the draft steer needs an `elections` entry); skill `simulate` already lists it as a build before 1961.
- **F4. The one-owner and real-death-date builds are untasked** (section I).
- **F5. The budget, plan and election working-session halts are not built** (`autonomy.stop_at` is recorded but not acted on).

### Scheduled 1958 events that need no decision
The Vaikom by-election (February, in the World); India's budget (28 Feb); Ceylon's riots and Language Act (above); the Asian Games (24 May-1 Jun) and the World Cup
(8-29 Jun); the Commonwealth Games, Cardiff (18-26 Jul); the budget (July); the South-west monsoon (onset about 1 June); the Chess Olympiad, Munich (September).
*(Dates pending fact-check.)*

### I. After approval
1. **Builds, in order** (one worker, inline in the pilot; tasks in `collab/tasks/`; proposed ids): **T-0128 one owner per number** (RBK reserves, current
   account, price level, budget balance; D15 phase 0); **T-0129 real death dates** (the World learns real people's real death dates from the registry; check
   whether non-members such as Vallathol are in it); **T-0130 the budget and plan pins and the halt at the stop month** (before the budget in June and the
   Plan in August). Each with its tests; an advisor call before any that changes engine logic.
2. The steering file approved (`status: approved`, autonomy false, the pins from B-H); `state/decisions.md`; menus in `sim/params/negotiations/1958.yaml`.
3. Fact-check `research/real/1958.md` (`fact-checker`, once).
4. A short ensemble to see the effect of the builds, the full tests, then the steering run, with the June and August working sessions as stops.

**Answer by letter, or "approve as recommended".**

