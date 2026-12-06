---
period: 1963
status: proposed          # proposal approved 2026-12-06; skeleton -> proposed (year proposal for the user) -> approved
approved: ""
summary: ""
sim_runs: [v3-kickoff-1963-s1963, v3-propose-1963-s1963, v3-propose-1963-run, v3-lookahead-1963-to-12]
months: []   # no month pages from 1960 (user, 2026-11-21): the Chronology
---

# 1963

## Year proposal 1963, part 1 (for the user)
*Written by Claude (Opus 5.5), 2026-12-06, on the halt method (skill simulate). The second year on Core v3 with the Rust engine as the
single economic owner, and the first on the engines rebuilt by the 1963 builds. Nothing here is canon until approved.
Approval: **approved by the user, 2026-12-06** ("approve as recommended, we may need to check the poverty figure calculation data").*

Answer by letter and option ("C1 (a)"), or **"approve as recommended"** for the whole page.

### The shape of the year
- **At home:** the third year of the KSC-League coalition under Pattom (88 of 160), with no general election before 1966. The year holds:
  - the CPK's post-war standing (the CPK is united in its solidarity with China);
  - the hutment question, promised a clause in the Land Reforms Act's first amendment (1962 halt 1);
  - the Senate's seats after the 1961 census, needed before the March 1965 renewal (C2).
- **Money and the Plan:** the Second Plan ends on 31 July. The **Third Plan** (from 1 August) is adopted at the June halt on your
  package (a), the Malaysia-like mixed export-led road: a Plan of about 8% of GDP, tax rising toward 9.5% of GDP, a Provident Fund, Western
  credit and a competitive exchange rate. On the engines' own path the year before the Plan is flat (A), so the halt starts from that.
- **Abroad:**
  - India's war budget (28 Feb: Rs 305.9 crore of new taxes; rubber import duty doubled) and its Gold Control Rules (9 Jan);
  - the formation of **Malaysia** (16 Sep) and Indonesia's Konfrontasi;
  - the Partial Test Ban Treaty (5 Aug);
  - Pope Paul VI (21 Jun);
  - **Kennedy's assassination** (22 Nov);
  - the Hazratbal unrest in Kashmir and Bengal (27 Dec).
- **Weather:** the real monsoon was weak: 2,651 mm in the year against 3,376 in 1962, and 1,849 mm in June-September. The steering run
  uses the real 1963 rain (shocks off), now weighted by season (builds A8), so the poor season is in the figures below.

### Where the evidence comes from
- **Engines:** Core v3 from the approved 1962 (`runs/v3-approved/1962-12`), with the Rust engine owning every economic flow. The 1963
  builds are in (`collab/BUILDS-BEFORE-1963.md`):
  - the structural package (FX priority waterfall, the Plan project ledger, the 1960s export path, bounded productivity, D46-D49);
  - the devaluation pass-through and the season-weighted rain;
  - credit under one ceiling and the residual tax heads;
  - the Food Security Corporation as a special-purpose company.
- **Runs** (all after the fixes V3-384 to V3-387, G1 and G4):
  - the kickoff ensemble `v3-kickoff-1963-s1963` (20 seeds, shocks on);
  - the proposal ensemble `v3-propose-1963-s1963`, with the draft steer;
  - the plain run `v3-lookahead-1963-to-12` (seed 1963, shocks off, real rain: the basis of the steering run).
- **Reading them:** the economy comes from the plain run. The seeds barely differ in the economy (C3), so politics comes from the bands.
  The Rust figure wins where engines disagree (user, 2026-12-05).
- **Real world:** `research/real/1963.md` (researched, not fact-checked). Items it marks [?] are flagged below. The real Kerala
  1963-64 budget was not reachable.

### A. What the runs show (not canon)
| Figure | Dec 1962 | Jun | Dec 1963 | Ensemble band, Dec (p10-p90) |
|---|---|---|---|---|
| Government approval | 39.6% | 35.1% | 36.1% | 35.5-36.3% |
| Vote intention KSC / CPK | 41.8 / 30.6 | 40.0 / 32.4 | 40.3 / 32.5 | |
| Unemployment (Rust measure) | 7.8% | 8.1% | 8.5% | 8.4-8.5% |
| Poverty | 39.8% | 47.0% (lean season) | 39.2% | 39.1-39.7% |
| Consumer prices (1939=100) | 415.7 | 427.0 | 432.3 (+4.0%) | 432.3-441.5 |
| Reserve cover | 4.3 months | 3.6 | 3.3 | 3.25-3.47 |

- **Output stalls before the Plan:**
  - GDP is Rs 753 crore at current prices (Rs 759 in 1962). On a like basis (April-December) it is up 2.2% in money and about level
    in real terms, as prices rose 3.5% on the year's average.
  - A weak monsoon and a year with no new Plan money explain most of it. Growth in this world starts with the Third Plan, not before it.
- **Trade:**
  - exports rise 28% to Rs 16,551 lakh (the 1962 devaluation, and the export book from January);
  - imports rise 29% to Rs 22,298 lakh, continuing 1962's climb (Rs 1,069 lakh a month in January 1962, about 1,850 through 1963);
  - the gap is about 7.6% of GDP, and cover falls from 4.3 to 3.3 months, close to the outline's floor of three months.

  This is the June halt's main constraint.
- **Treasury** (Rust, calendar):
  - revenue Rs 6,544 lakh, flat on 1962;
  - deficit Rs 3,230 lakh (about 4.3% of GDP; Rs 2,627 lakh in 1962).

  Revenue is held down by the **sales-tax cut drawn in March (C1)**: without it, about Rs 370 lakh more.
- **Banks:** loans rise 35% (Rs 6,788 to 9,158 lakh), above the ceiling's intended +27% (G3).
- **The Food Security Corporation:** ration sales Rs 3,645 lakh at cost. Its cash falls from Rs 481 to 175 lakh, losing about
  Rs 25 lakh a month on handling (6% of rice issued, the new company's own cost). At this pace it borrows from mid-1964 (June halt, B3).
- **Society:**
  - population 23.77 M in December (+2.1% in the year); literacy 64.9%;
  - the death rate is **11.9** and infant mortality **84** (life expectancy 55.3 men, 53.7 women). From 1963 mortality is on the real
    Kerala path (G4): the 1962 figures (16.7 and 90) are on the old 1950s schedule and are restated on the page as a change of basis;
  - against the peers in 1963 (UN WPP 2024; death rate / infant mortality): Sri Lanka 9.5 / 63, Malaysia 9.5 / 59, Korea 12.0 / 68,
    Thailand 13.9 / 88, Taiwan 6.3 / 27, India 18.7 / 149.
- **The House** (plain run): 36 Acts, with no fall, no split and no by-election drawn. Of note:
  - the agent's **General Sales Tax Act** (1 March, C1);
  - the Appropriation and Finance Acts (August, at the rates in force);
  - routine amendments.

  The CPK's Kudikidappukar Bill stays in select committee.
- **What the Third Plan can do** (look-ahead, `collab/core-v3/THIRD-PLAN-LOOKAHEAD-1963-72.md` 6D, from the approved 1962, not canon):
  - package (a) gives about 5.2% real growth a year to 1972 (engine real output index; build close-out, rechecked 2026-12-06), with real income per head up 31%, unemployment 7.6% and consumer prices +15% (December 1962 to December 1972; rerun with this
    session's fixes);
  - the fast road (package (a) with the D49 levers) gives about 7.1%, and the Second Plan's level about 3.9%;
  - under package (a) cover rises to 12 months: reserves pile up (an open fault, 1964 builds).

### Links and levers in force at 1 January 1963
- **On from 1963-01 (the builds):**
  - the FX priority waterfall (`fx.priority_waterfall_on`);
  - the Plan ledger (`plan.ledger_on`, at the Second Plan's 5.1% of GDP: neutral until June);
  - the export book (`trade.eo_book_on`) and the four-class imports (`import.struct_on`);
  - bounded productivity;
  - the devaluation pass-through 0.30;
  - season-weighted rain;
  - `credit.cap_all`, `tax.resid_on` (now levying, G1) and `fsc.spv_on`;
  - project finance (D-240) and the work-sharing fade (D-246).
- **Off until a June choice:** the fast-road levers (D49, D-234 to D-239), women's entry (D-247), Kerala's own export lines
  (`export.book_kerala`), the FTZ (package: 1966), the Provident Fund, the IMF stand-by and the consortium (`bop.imf_standby.*`,
  `bop.consortium.*`).
- **Levers the decisions start from:**
  - the peg at Rs 1.15 to the Indian rupee (devaluation of September 1962);
  - ration at cost;
  - agricultural income tax at the full schedule;
  - the sales tax (C1);
  - Plan pace 1.0, with `plan.next.*` as placeholders (start 1963-08, size 1.0).

### B. The halts, the Plan and money
**B1. The halts.**
- **Planned:** June: the budget (ME 1139), the Second Plan's close and the **Third Plan's adoption**, with the July session's order
  paper.
- **Unplanned:** each major draw (a fall, a split, a constitutional vote, the Corporation's debt ceiling, the cover rule, a hazard with
  over 300 deaths, a bank loss, and the reserve-surplus card at 7.5 months).
- **Your role:** Leader of the House.
- (a) **As listed**, non-autonomous; no other planned stop.
- (b) Add a September stop (Malaysia's formation and the monsoon's outcome).

**Recommended: (a).** Malaysia can be settled now (D2), and the monsoon's effect is already in the June figures.

**B2. The Third Plan at the June halt** (your package (a), 2026-12-06).
- (a) **Adopt it at the June halt from a card with three look-aheads:**
  - package (a) as designed;
  - (a) with the fast-road levers (D49);
  - a smaller (a) if cover is below 3 months in June.

  You settle on the card: the size (rupees or share of GDP), the financing (tax path, Provident Fund rate, Western credit, the IMF and the
  consortium), the exchange rate (crawl and PPP weight), the pillars' levers and the commencement dates.
- (b) Fix the size and financing now at the package's preset, leaving only the details for June.

**Recommended: (a).** June's own cover and prices bear on the size, and the fast road is a new choice since you picked (a).

**B3. The Food Security Corporation's handling loss** (about Rs 25 lakh a month; cash out by mid-1964).
- (a) **Decide at the June halt.** The options will be:
  - a ration price that covers handling (about +6% on rice);
  - a Treasury grant;
  - borrowing.
- (b) Raise the issue price now to cover handling, from April.

**Recommended: (a).** The cost is small this year, and the choice belongs with the budget.

### C. Taxes, land and the Senate
**C1. The sales tax** (a fault and a choice; G2). The canon general rate is 4% since September 1960 (v3 carries it as an effective 5%).
- **Fault:** the lever table holds two rises nobody decided: 6% from December 1962, and 7.5% from April 1963 (origin being traced).
- **The draw:** in March the engine's government agent passes the catalogue's **General Sales Tax Act** (the real Kerala Act 15 of 1963,
  which raised Kerala's rate from 2% to 3%). Here it **cuts** the rate to 3%, and sales-tax revenue halves from April.
- (a) **Hold the rate where canon has it** (effective 5%) from January: forbid the agent's General Sales Tax Bill. Tax changes are made
  at the June halt with the Plan's financing.
- (b) **Pass the General Sales Tax Act as a reform at the canon rate:**
  - a multi-point tax with a single-point schedule of 5-12% on selected goods (motor cars, cigarettes, jewellery), in force 1 April;
  - the general rate unchanged at 4%.

  The bill is pinned with the effective 5%. The single-point schedule is text only (the engines have no goods-level rate).
- (c) Let the run stand (6% to March, then 3%).

**Recommended: (b).** It keeps revenue at the canon rate, and it gives the Kingdom a modern sales-tax code before the Plan's tax rise, as
real Kerala made in 1963. (a) is the simpler choice if you want no Act.

**C2. The Senate's seats after the 1961 census** (builds A16). Article 51 elects the 35 senators "in proportion to population" and leaves the
distribution to the Senate Act. The 1961 census gives Travancore 16, Cochin 4, Malabar 12 and Canara 3, against 16, 4, 11 and 4 now. Canara
loses a seat and Malabar gains one.
- (a) **A Senate (Amendment) Bill in the July session, by simple majority** (an ordinary law; no Article 200 two-thirds), with the new
  split in force at the March 1965 half renewal. The Delimitation Commission (already due to redraw the House for 1966) certifies the
  figures.
- (b) Leave it to the 1966 delimitation (in force from the 1968 renewal).
- (c) Decide at the June halt.

**Recommended: (a).** The Constitution requires proportion, and the 1965 renewal is the first chance. Canara's loss will cost the TMK and
the Kannada parties some goodwill, which is left to the engine.

**C3. The hutment clause** (promised 1962: a clause in the Land Reforms Act's first amendment; the CPK's Kudikidappukar Bill in
committee). Real Kerala passed a Tenants and Kudikidappukars Protection Act (Act 7 of 1963) against eviction. The v3 land core does not
read the hutment levers (`land.hutment.*`), so any purchase right is paper this year.
- (a) **A Land Reforms (Amendment) Bill in the July session**, with its contents settled at the June card:
  - protection from eviction for hutment dwellers;
  - a right to buy the homestead (about 10 cents) at a share of market value, from a date in 1964.

  Its effects reach the engines after a 1964 build (the land core reading `land.hutment.*`).
- (b) A short Kudikidappukar Protection Act now (eviction stay only), the purchase right later.
- (c) Not this year.

**Recommended: (a).** It keeps the 1962 promise and the select committee's place. The purchase right needs a build, so its date is 1964.

### D. Abroad
**D1. India's war budget and Gold Control** (28 February; 9 January [?: the research gives the Rules' date from a summary]). The Kingdom is
a separate customs area.
- (a) **News only.** The Kingdom keeps its own customs and gold rules. India's measures reach Kerala's trade through the engines' India
  prices: the rubber duty doubled helps Kerala rubber in India, and the higher kerosene excise and the surcharges raise Indian goods'
  prices.
- (b) The Kingdom copies a gold rule (a 14-carat limit), to keep India's goodwill on smuggling.

**Recommended: (a).** There is no cause in the Kingdom's own law. A smuggling dispute with India is a later hook, if the engines' India
relations draw one.

**D2. Malaysia** (formed 16 September; Konfrontasi from January).
- (a) **Recognise Malaysia on 16 September** and stay neutral and Non-Aligned on Konfrontasi, with an appeal
  for talks. Malayalis in Malaya and the rubber trade are the ties.
- (b) Delay recognition until the UN mission reports.

**Recommended: (a).** Malaysia is the economy the Third Plan measures itself against, and recognition costs nothing with Indonesia
beyond a protest.

**D3. The Partial Test Ban Treaty** (open for signature 8 August).
- (a) **The Kingdom signs in August**, in line with Belgrade (1961).
- (b) Not now.

**Recommended: (a).**

**D4. Messages:** condolence on Kennedy's death (22 Nov) and Rajendra Prasad's (28 Feb); greetings to Paul VI (21 Jun; the Kingdom's
bishops at the Council's second session); recognition of Kenya and Zanzibar (December). **Recommended: as listed (news).**

### P. Premises and open points carried forward
- The CPK stays united, in solidarity with China (1962 halt 2). A drawn CPK split would be declined at its halt, unless you say
  otherwise there.
- Thumba: no Indian range in the Kingdom (1962 D4). India's real first launch at Thumba (21 November 1963) is void here; India's range is
  on its own soil, site not named.
- Rice on the pages: Rust paddy × 0.67 (builds A6), with the 12% gap to v3's 1961 series as an open question.
- Unemployment is the engines' measure, about 8%.
- Devikulam inquiry: still to report.

### G. Engine faults and gaps found while preparing this (method, not canon)
- **G1. The residual tax heads were levying nothing** (bug, fixed, V3-384). The bridge never sent `tax.resid_rate` to Rust, so A7 cut the
  company tax and collected nothing: 1963 revenue was 11% low. It is fixed with a test, and the ensembles were rerun.
- **G2. Sales tax:**
  - two undecided rises sit in the lever table (6% from 1962-12, 7.5% from 1963-04); they are in the approved 1962 pickle, not in any
    parameter file or Act;
  - the catalogue's General Sales Tax Act is a transplant written for a 2% base, so in a Kingdom at 4% it cuts the tax.

  C1 settles the year. Both go to the 1964 builds: trace the origin, and make transplant tax Acts relative to the law in force. The
  December 1962 month at 6% stands in the approved year (one month, immaterial).
- **G3. Bank loans +35%** against the ceiling's intended +27% (A14). To check in the run review.
- **G4. Mortality** (three fixes, user 2026-12-06: "yes fix it now"):
  - **V3-385 (fault):** under the Rust engine the nutrition index read the food-crops sector's output as rice and the plantations' as
    other food, so the weak monsoon lifted infant mortality 90 to 97. It now reads what households eat (staple and other food spending,
    real); imports and the ration kept that level in 1963. The index restarts on the new series, so 1963's nutrition term is neutral.
  - **V3-386 (calibration):** the base schedule was the 1951-60 life table, so the death rate sat at 16-17 against real Kerala's
    about 12 in 1963. A level reset (infants 0.96, ages 1 and over 0.72) and a 1.5% yearly fall for ages 1 and over put the plain path at
    11.9, 10.3 and 8.8 in 1963, 1966 and 1971 (real about 12.1, 10.4 and 9.0 [S SRS 1971]), and infant mortality at 84, 74 and 61 (real
    about 84, 74 and 58). The sources conflict on the 1961-70 decade (`research/real-mortality-peers-1955-1971.md`): the true 1963 figure
    may be nearer 13. Life expectancy stays about 5 years low and women's below men's: 1964 builds.
  - **V3-387 (bug):** the bridge read the reset as less sickness (3% more work capacity, unemployment 8% to 10%); it now divides the reset
    level out.
  - Effect on the year: population growth 2.1% (1.7% before), unemployment +0.05 points.
  - Effect to 1972 (look-ahead, not canon): total real growth unchanged (engine real output index: size 1 3.9% a year, package (a) 5.2%); population 1.8% a year
    against 1.45%, so real income per head by 1972 is 3 points lower (package (a) 131 against 134, 1963 = 100), unemployment 0.7-1.5
    points higher and poverty 2-4 points higher.
- **G5. One test fails before this session:** `test_r4_unemployment_band_1962_71` (the lever-direction check on the old licence rule's path
  in 1969). It fails with or without this session's fixes, from the builds close-out. Queued for the 1964 builds. The suite: 927 passed,
  1 failed.
- **G6. Reserves pile up under package (a)** (12 months by 1968; 1964 builds A2). The June card shows the cover path with the reserve-surplus
  card in view.

### H. Scheduled 1963 events that need no decision
- **January:** the electoral roll revision (11.08 M electors).
- **Spring session:** the Appropriation Act (March); C1's bill.
- **June:** the monsoon (real 1963 rain); the budget and Plan halt.
- **31 July:** the Second Plan ends. **1 August:** the Third Plan starts.
- **July-August:** the budget session (Appropriation and Finance Acts; C2 and C3 bills).
- **Winter session:** the Government's own programme (no halt).

### I. After approval
1. The steering file `sim/steer/1963.yaml` goes to `status: approved`, non-autonomous, with:
   - `parliament.halt_sessions: [budget]` and the role Leader of the House;
   - C1 as a `forbid` or a `pinned_bill`, and a `set_param` on `tax.sales.rate`;
   - C2 and C3 as session bills settled at the June card.

   Entries also go in `state/decisions.md`.
2. The steering run: `python -m kerala_sim.core_v3.year run 1963`, seed 1963. It halts at June and at any major draw, then runs to
   December with `resume --stop-at 1963-12`.
