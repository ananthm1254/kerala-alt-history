---
period: 1958
status: approved          # skeleton -> proposed (year proposal for the user) -> approved
summary: ""
sim_runs: [kickoff-1958-s1958, _p1958_preview, _p1958_preview_e]
months: [1958/01, 1958/02, 1958/03, 1958/04, 1958/05, 1958/06, 1958/07, 1958/08, 1958/09, 1958/10, 1958/11, 1958/12]
---

# 1958

<!-- The year file: written as the year proposal at kickoff (sim/MONTHLY.md §2), completed as the year overview at
the close. The month files hold the detail; this page summarises and links them. -->

## Year proposal 1958, part 1 (for the user)
*Written by Claude (Sonnet 5.5, pilot method, `collab/pilot/1958-pilot-log.md`), 2026-11-15. Nothing here is canon until approved.*
*Approved as recommended by the user, 2026-11-15 ("Approve as recommended"). Builds T-0128, T-0129, T-0130.*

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

## The 1958 month batch (approved)
*Written by Claude (Sonnet 5.5, pilot method), 2026-11-15, on branch `pilot/1958-builds` (not yet on main). The twelve pages are `status: draft`; nothing here is canon until approved.*

**Run:** `world-1958-01_1958-12-steer-s1958` (rerun r5). Archives r1–r4.

### What changed after the proposal
- **June budget (G1):** the stop was accepted as recommended. The ME 1134 budget (2 July) has revenue Rs 3,497 lakh, expenditure Rs 4,093 lakh and a deficit of Rs 596 lakh.
- **Second Plan (G2):** decided with you in the Planning Board session: the big push, Rs 19,200 lakh (core 15,700, reserve 3,500), with four coastal urban centres (Cochin, Calicut, Trivandrum, Mangalore). See [[Second Five-Year Plan (Kerala)]]. This became build T-0132.
- **February defeats (F3)** and **the price hump (F4):** you chose "carry on" and "accept". Logged in `state/decisions.md`.
- Nothing else in the proposal moved: every kickoff band held.

### Method fixes this year
- **T-0128, one owner per number:** reserves, current account, price level and the budget balance each have one owner (the RBK sheet and the accounts); the old replay of 1952–57 is bit for bit unchanged.
- **T-0129:** real death dates for real people.
- **T-0130:** stops and pins: the steering run halts at the budget and Planning Board stops; pins on bills, commissions and budget heads.
- **A-LG-P3:** a pinned bill is now reached even when the session's drawn sittings end before the pinned month. Before it, the Foreign Investment Act passed in July and the Panchayats Bill was still pending in December (run r3, archived).
- **A-J3j / T-0132:** the Second Plan in the engine (steer `plans`).
- **Open for the 1959 cycle:** the split of the budget-balance gap (econ −1.14% of GDP against −1.8% in the ledger) and in-year inflation using the previous December's rate (F7); the `world check` office-dead rule that cannot run (F5); the Plan's project list, the reserve's release conditions and pins on budget heads.

### The year in brief
- **Politics.**
  - **February:** [[N. Radhakrishnan Kartha]] (KSC) wins the [[1958 Vaikom by-election]] (45.0%, turnout 75.6%); the Government holds **82 of 160**. The Assembly sits from 4 February; the ministry loses two bills (64–70, and 76–76 on the Speaker's casting vote) and carries on.
  - **July and November:** [[A. K. Gopalan]]'s no-confidence motions are lost **67–79** and **74–78**. The Appropriation (No. 3) Bill passes only **66–64** (25 November).
  - **August:** three ordinances lapse on the 13th and come back as Acts. The year has **29 Acts**.
  - Approval ends at **31.7%**.
- **Law.** The [[Foreign Investment Act 1958]] (Act 1, 18 February); the [[Kerala Teachers (Service Code) Act 1958]] (Act 13, 12 August, passed 79–9 under the guillotine); the [[Kerala Panchayats (Amendment) Act 1958]] (Act 14, 17 November); a [[Delimitation Commission (1958)]] and a Land Reforms Commission (February, to report in 1959).
- **Economy.** Real growth **1.97%**; Rs 629 crore at current prices; income per head Rs 296; consumer prices 394.9 in January, a hump to 419.6 in September (India's wholesale prices) and 406.2 in December; reserve cover 6.9 months. Rice 1.108 Mt; coir strike (April, nine days, 4.9% settlement); bank failures in February and August.
- **Planning.** The First Plan ends on 31 July; the Second Plan is drafted from August and its Plan Frame goes to the cabinet in December. Vizhinjam: the fishing harbour finishes; the port study reports *feasible at high cost* (1 December).
- **Society.** Population **21.45 million** (2.30% growth), birth rate 38.7 and death rate 16.2; adult literacy 63.8%; poverty 48.3% on the household headcount (46.0% in 1957). The Ernad land clash (14 September) leaves 52 injured. The High Range scheme reaches 48 colonies.
- **Sport.** FACT SC win the league (April); Travancore beat Canara 1–0 in the inter-division final (May).
- **Abroad.** Ceylon's riots (22–29 May): a gift of about Rs 2 lakh through the Red Cross, accepted by Colombo with talks agreed.
- **Against India.** Income per head falls to **0.99** of India's (1.06 in 1957), because India recovers 5.3% in real terms and Kerala falls 0.3% (see "Progress against neighbours").
- **Deaths:** the poet [[Vallathol Narayana Menon]] (13 March).

### Wiki pages written with the batch
[[Second Five-Year Plan (Kerala)]], [[Foreign Investment Act 1958]], [[Kerala Teachers (Service Code) Act 1958]], [[Kerala Panchayats (Amendment) Act 1958]], [[1958 Vaikom by-election]], [[Delimitation Commission (1958)]].
**Not yet written (open, not a decision):** the 1957 institutions the pages link to, [[Kerala Industrial Development Corporation]] and [[Kerala Family Planning Board]]; a page for the Land Reforms Commission (its chair and members are not yet named); the other 1958 Acts, which stay on the month pages.

### Carried into 1959
The July 1959 budget stop inherits a tension: the deficit runs at about Rs 600 lakh a year, while the Plan's core allows deficit financing of at most Rs 500 lakh at the Reserve Bank's six-month cover floor (cover ends 1958 at 6.9 months), and the general sales tax is due to start in 1959. This is a note for the 1959 proposal, not a decision now.

### Decisions for the user (all approved as recommended, 2026-11-15)
Answer by number, or "approve as recommended".
1. **The twelve month pages.** (a) Approve all twelve as drafted. (b) Approve with changes, by month. **Recommended: (a).**
2. **Growth below population growth for a third year.** Real growth is 2.0% against population growth of 2.3%, so real income per head falls again (−0.9% in 1957, −0.3% in 1958), poverty rises (46.0% to 48.3%) and Kerala slips behind India (1.06 to 0.99). The Second Plan assumes 3.5% a year. (a) **Review the growth model before the 1959 run** (A-EC-G2: why the trend sits below population growth; real capital, productivity and the plan's effect), and report what it shows before any change. (b) Leave it: the slow growth is the history to tell. **Recommended: (a)**, since the Plan's target cannot be met unless the engine can deliver it, and a model fault would otherwise be told as history.
3. **Vizhinjam: does "feasible at high cost" release the Rs 50 lakh?** The Plan provides Rs 50 lakh for detailed engineering "if the December report is favourable". The report says *feasible at high cost*, and the port is not in the core Plan. (a) **Release it:** the port stays a live proposal for the 1961 mid-term review. (b) Hold it until the 1959 budget. (c) Drop the port. **Recommended: (a)**; it is a small sum and keeps the option.

F3, F4, G1 and G2 are already decided and logged.

## The year in brief
See "The 1958 month batch" above (the year in brief, by domain).

## Months
- [[January 1958]]: timeline/1958/01.md
- [[February 1958]]: timeline/1958/02.md
- [[March 1958]]: timeline/1958/03.md
- [[April 1958]]: timeline/1958/04.md
- [[May 1958]]: timeline/1958/05.md
- [[June 1958]]: timeline/1958/06.md
- [[July 1958]]: timeline/1958/07.md
- [[August 1958]]: timeline/1958/08.md
- [[September 1958]]: timeline/1958/09.md
- [[October 1958]]: timeline/1958/10.md
- [[November 1958]]: timeline/1958/11.md
- [[December 1958]]: timeline/1958/12.md

## Annual engines
Source: run `world-1958-01_1958-12-steer-s1958` (rerun r5) against `world-1957-01_1957-12-steer-s1957` (`python tools/year_annual.py 1958`).

| Engine | 1957 | 1958 | Note |
|---|---:|---:|---|
| Population, December (M) | 20.97 | **21.45** | mean for the year 21.23 M |
| Birth rate / death rate, per 1,000 | 38.7 / 16.3 | **38.7 / 16.2** | births 759,149, deaths 317,200 |
| Adult literacy | 63.6% | **63.8%** | Canara 54.7%, Cochin 65.4%, Malabar 60.9%, Travancore 67.1% |
| Urban share | 14.1% | **14.6%** | |
| GDP, current prices (Rs crore) | 602.4 | **629.3** | econ price level 1.078 to 1.119 |
| Real growth (total, chained) | 1.18% | **1.97%** | |
| Real income per head | −0.9% | **−0.3%** | population growth 2.30% |
| Income per head, current prices (Rs) | 290 | **296** | GDP over mean population |
| Poverty headcount | 46.0% | **48.3%** | |
| Workers (thousand) | 6,810 | **6,952** | |
| Tax / GDP | 5.32% | **5.41%** | |
| Overall budget balance / GDP | −0.97% | **−1.14%** | debt 7.0% of GDP |
| Exports / imports, % of GDP | 18.8 / 20.3 | **18.5 / 19.7** | current account 0.34% |
| Plantations, % of GDP | 20.3 | **19.6** | |
| Rice harvest (t) | 1,107,889 | **1,108,151** | virippu 481,391, mundakan 460,644, puncha 166,115 |
| Rubber / tea / coffee output (t, December) | 1,774 / 2,209 / 362 | **1,826 / 2,204 / 364** | |
| Teachers / hospital beds / road miles | 27,706 / 7,075 / 8,383 | **27,880 / 7,109 / 8,880** | pipeline: teachers 1,308, beds 672, dispensaries 9, roads 1,874 |
| Development projects open / jobs | 22 / 3,043 | **24 / 3,307** | |

**Sport (state at December):** the inter-division final Travancore 1–0 Canara at Thrissur; the 1958–59 league led by Alappuzha Coir Mills SC.

**National accounts** (Rs lakh; the World's `accounts.year`):

| Account | 1957 | 1958 | Note |
|---|---:|---:|---|
| Exports | 11,475 | **11,610** | 18.4% of GDP |
| Imports | 11,851 | **12,541** | 19.9% of GDP |
| Trade balance | −376 | **−931** | |
| Remittances | 1,169 | **1,188** | |
| Current account | 747 | **209** | owner: accounts; econ's planned figure 0.34% of GDP; realised 0.3% |
| Capital account | 263 | **−15** | |
| Change in reserves | 1,010 | **195** | |
| Government revenue | 8,228 | **8,837** | 14.0% of GDP |
| Government spending | 9,640 | **9,946** | 15.8% of GDP |
| Government net lending | −1,411 | **−1,109** | owner: accounts; econ's planned overall balance −1.14%; realised −1.8% |
| Household balance (receipts less payments posted) | 507 | **429** | consumption is not posted (D15 phase 1) |
| RBK reserves, December | 6,740 | **6,934** | owner: ledger; econ's own (synced each January from 1958): 7,213 |
| Public debt, domestic | 3,664 | **4,571** | |
| Public debt, external | 142 | **127** | total 7.5% of GDP; econ: 7.0% |
| Bank deposits / loans | 9,125 | **9,839** | loans 2,473 |
| Poverty, cells (12-month mean, %) | 50.1 | **52.0** | December 45.2; series break from 1955; econ: 48.3 |
| Gini, cells (December) | 0.351 | **0.351** | econ: 0.301 |
| Unemployment, labour engine (year mean, %) | 4.6 | **5.1** | econ: 7.7 |

*Which figure the text uses.* The sentences in this file use econ's figures for growth, income and poverty (the published series) and the ledger's for reserves. The two budget balances differ (econ −1.14% of GDP, ledger −1.8%; the gap is the open item F7/T-0128), and the poverty and unemployment figures differ by definition (econ's headcount against the cells and the labour engine); the household balance is not saving.

## Progress against neighbours
| Indicator | Kerala (sim) | India | Ceylon / Sri Lanka | Source |
|---|---|---|---|---|
| Income per head, 1958 (current Rs) | 296 (GDP over mean population) | 298.1 (1958–59, NNP at factor cost per head) | Rs 574 (1958, per capita gross output at current factor cost; 1957: 557) | S; Economic Survey 1999–2000, App. Table 1.1 (old series, base 1980–81); Central Bank of Ceylon, Annual Report 1958, Part II |
| Kerala / India, income per head (current prices) | 1950 **1.23**, 1951 **1.23**, 1952 **1.18**, 1953 **1.06**, 1954 **1.17**, 1955 **1.18**, 1956 **1.01**, 1957 **1.06**, 1958 **0.99** | 238.8, 247.5, 238.8, 255.8, 233.8, 233.1, 273.6, 273.3, 298.1 (1950–51 to 1958–59) | — | S; same table; Kerala calendar years against India's April–March years |
| Real income per head, 1958 | −0.3% | +5.3% (1958–59; constant prices 1,223.7 to 1,288.7) | about +0.8% (per capita real output; real output +3.2%) | S; same tables |
| Literacy | 63.8% (adults) | about 24% (all ages, interpolated between the 1951 and 1961 censuses, *unchecked*) | 65.4% (1953 census, *unchecked*) | S; definitions differ |
| Death rate, per 1,000 | 16.2 | 22.8 for the decade 1951–60 (*unchecked*) | about 10.1–10.5 (the 1957 file's estimate; the 1958 figure was not read) | S; Economic Survey 1996–97, Table 10.2; research/real/1957.md |
| Infant mortality | not modelled yet | 146 for the decade 1951–60 (*unchecked*) | about 67–71 (*unchecked*; 1957 file) | as above |

*Why the ratio falls from 1.06 to 0.99:* India's harvest, and prices.
- **India:** income per head at current prices rises **9.1%** (Rs 273.3 to 298.1) and at constant prices **5.3%**, after the 1957–58 fall of 3.7%: a recovery year.
- **Kerala:** income per head at current prices rises **2.1%** (Rs 290 to 296). Econ's price level rises 3.8% (1.078 to 1.119) and real growth is 2.0% against population growth of 2.3%, so real income per head falls **0.3%** (A-EC-G1). Consumer prices rise from 394.9 in January to 406.2 in December, with a hump to 419.6 in September that follows India's wholesale prices (F4, accepted by the user).
- **Position:** Kerala loses about 5.6 points on India in real income per head. The cause is volumes and population, not prices: the rice harvest is flat (1.108 Mt) and the population grows 2.3%. Kerala's growth trend is still below its population growth (A-EC-G2), an open model question.
- **Ceylon:** per capita gross output is about Rs 574, roughly twice Kerala's in rupees, and grew faster in real terms (+0.8%) than Kerala's income per head. The Ceylon figure is a different concept (gross output) and the 1957 page's "about Rs 560" is corrected by the Central Bank's later Rs 557.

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
- [S] Asian Games | 3rd Asian Games, Tokyo: 24 May – 1 Jun 1958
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
- [S] Asian Games | 3rd Asian Games, Tokyo: 24 May – 1 Jun 1958
- [S] FIFA World Cup finals (qualifiers in the 1-2 years before: research dates per edition) | FIFA World Cup, Sweden: 8 Jun – 29 Jun 1958
- [A] South-west monsoon (onset about 1 June)
- [L] Storyline: a written constitution and the Constituent Assembly (user 2026-10-20)

**July**
- [L] Storyline: international recognition and memberships (UN, Commonwealth, IOC, FIFA...)
- [A] The budget and the economic survey
- [S] Commonwealth Games | British Empire and Commonwealth Games, Cardiff: 18 Jul – 26 Jul 1958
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
- [S] Chess Olympiad | 13th Chess Olympiad, Munich: Sep 1958 (month only) | month only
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

